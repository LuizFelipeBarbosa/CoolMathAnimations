"""Instrumented shortest-path searches for the pathfinding series.

Four searches over an OSMnx MultiDiGraph (weight = edge length in meters),
each recording the order in which nodes are settled so a scene can replay
the exploration:

    dijkstra(G, s, t)
    astar(G, s, t)                    straight-line heuristic
    bidirectional_dijkstra(G, s, t)
    bidirectional_astar(G, s, t)      balanced (Ikeda) potentials

All four return a SearchResult and all four are EXACT — same path cost as
Dijkstra. The bidirectional variants run two searches (forward from s,
backward from t over reversed edges), always advancing the side with the
smaller top key, and stop with the sound rule top_f + top_b >= mu (keys
include the potentials, so the same rule covers both variants).

Verified against networkx.shortest_path_length by tools/verify_pathfind.py.
"""

import heapq
from dataclasses import dataclass
from math import asin, cos, hypot, radians, sin, sqrt

EARTH_RADIUS = 6_371_009.0   # meters — osmnx's great-circle radius


@dataclass
class SearchResult:
    settled: list      # (node, parent, 'f'|'b', dist_m) in settle order
    path: list         # node ids, start -> goal
    cost: float        # meters
    expanded: int      # len(settled)


def cost_bands(settled, k):
    """Split a settle sequence into k waves of equal DISTANCE width (not
    equal count), so replaying one band per beat moves the frontier at a
    constant meters-per-second — the ripple look. Bands can be empty."""
    top = max(d for _, _, _, d in settled)
    bands = [[] for _ in range(k)]
    for entry in settled:
        i = min(int(entry[3] / top * k), k - 1) if top > 0 else 0
        bands[i].append(entry)
    return bands


def index_chunks(settled, k):
    """Split a settle sequence into k contiguous equal-count chunks —
    constant nodes-per-second, for searches that don't settle in
    distance order (A*)."""
    n = len(settled)
    return [settled[i * n // k:(i + 1) * n // k] for i in range(k)]


def _adjacency(G):
    """Forward and backward adjacency with min length over parallel edges."""
    fwd = {n: {} for n in G.nodes}
    bwd = {n: {} for n in G.nodes}
    for u, v, d in G.edges(data=True):
        w = float(d["length"])
        if u == v:
            continue
        if v not in fwd[u] or w < fwd[u][v]:
            fwd[u][v] = w
        if u not in bwd[v] or w < bwd[v][u]:
            bwd[v][u] = w
    return fwd, bwd


def _straight(G):
    """Straight-line distance in the SAME metric as the edge 'length'
    attribute. OSM lengths are spherical great-circle meters, so the
    heuristic must be too — Euclidean distance on a projected graph can
    exceed the great-circle length by ~1e-4 (UTM scale distortion),
    which is enough to break A*'s admissibility and return a route a
    meter off optimal. Falls back to projected Euclidean only when
    lon/lat attributes are absent."""
    if all(k in d for _, d in G.nodes(data=True) for k in ("lat", "lon")):
        ll = {n: (radians(d["lat"]), radians(d["lon"]))
              for n, d in G.nodes(data=True)}

        def h(a, b):
            (la, oa), (lb, ob) = ll[a], ll[b]
            s = sqrt(sin((lb - la) / 2) ** 2 +
                     cos(la) * cos(lb) * sin((ob - oa) / 2) ** 2)
            return 2 * EARTH_RADIUS * asin(min(1.0, s))

        return h

    xy = {n: (d["x"], d["y"]) for n, d in G.nodes(data=True)}

    def h(a, b):
        (ax, ay), (bx, by) = xy[a], xy[b]
        return hypot(ax - bx, ay - by)

    return h


def _unidirectional(G, s, t, potential):
    """Dijkstra with an admissible potential (0 -> plain Dijkstra)."""
    fwd, _ = _adjacency(G)
    dist = {s: 0.0}
    parent = {s: None}
    done = set()
    settled = []
    heap = [(potential(s), s)]
    while heap:
        _, u = heapq.heappop(heap)
        if u in done:
            continue
        done.add(u)
        settled.append((u, parent[u], "f", dist[u]))
        if u == t:
            break
        du = dist[u]
        for v, w in fwd[u].items():
            nd = du + w
            if v not in dist or nd < dist[v]:
                dist[v] = nd
                parent[v] = u
                heapq.heappush(heap, (nd + potential(v), v))
    if t not in done:
        raise ValueError("goal unreachable")
    path = _walk(parent, t)
    return SearchResult(settled, path, dist[t], len(settled))


def _walk(parent, t):
    path = [t]
    while parent[path[-1]] is not None:
        path.append(parent[path[-1]])
    return path[::-1]


def _bidirectional(G, s, t, pf, alternate="top"):
    """Bidirectional Dijkstra with a balanced potential pair (pf, -pf).

    pf = 0 gives plain bidirectional Dijkstra. With keys carrying the
    potentials, top_f + top_b >= mu is a sound stopping rule for both
    (the potential constants cancel; see Ikeda et al. 1994), and it is
    sound under ANY side-selection policy:

    alternate="top"     advance the side with the smaller top key —
                        radius-balanced waves (classic bidi Dijkstra).
    alternate="strict"  take turns. With A* potentials the two top keys
                        stay nearly equal the whole way, so "top" lets
                        float noise starve one side; taking turns keeps
                        the darts symmetric.
    """
    if s == t:
        return SearchResult([(s, None, "f", 0.0)], [s], 0.0, 1), s
    fwd, bwd = _adjacency(G)
    adj = {"f": fwd, "b": bwd}
    other = {"f": "b", "b": "f"}
    pot = {"f": pf, "b": lambda v: -pf(v)}
    dist = {"f": {s: 0.0}, "b": {t: 0.0}}
    parent = {"f": {s: None}, "b": {t: None}}
    done = {"f": set(), "b": set()}
    heap = {"f": [(pf(s), s)], "b": [(-pf(t), t)]}
    settled = []
    mu, meet = float("inf"), None

    def top(d):
        while heap[d] and heap[d][0][1] in done[d]:
            heapq.heappop(heap[d])
        return heap[d][0][0] if heap[d] else float("inf")

    last = "b"
    while True:
        kf, kb = top("f"), top("b")
        if kf + kb >= mu:
            break
        if alternate == "strict":
            d = other[last] if heap[other[last]] else last
        else:
            d = "f" if kf <= kb else "b"
        last = d
        _, u = heapq.heappop(heap[d])
        if u in done[d]:
            continue
        done[d].add(u)
        settled.append((u, parent[d][u], d, dist[d][u]))
        du = dist[d][u]
        for v, w in adj[d][u].items():
            nd = du + w
            if v not in dist[d] or nd < dist[d][v]:
                dist[d][v] = nd
                parent[d][v] = u
                heapq.heappush(heap[d], (nd + pot[d](v), v))
            if v in dist[other[d]]:
                cand = nd + dist[other[d]][v]
                if cand < mu:
                    mu, meet = cand, v

    if meet is None:
        raise ValueError("goal unreachable")
    fwd_half = _walk(parent["f"], meet)
    bwd_half = _walk(parent["b"], meet)
    path = fwd_half + bwd_half[::-1][1:]
    return SearchResult(settled, path, mu, len(settled)), meet


def straight_line(G):
    """The admissible straight-line metric astar() uses as its heuristic,
    public so scenes can display real 'beeline left to the goal' numbers.
    Returns h(a, b) -> meters."""
    return _straight(G)


def dijkstra(G, s, t):
    return _unidirectional(G, s, t, lambda v: 0.0)


def astar(G, s, t):
    h = _straight(G)
    return _unidirectional(G, s, t, lambda v: h(v, t))


def bidirectional_dijkstra(G, s, t):
    return _bidirectional(G, s, t, lambda v: 0.0)


def bidirectional_astar(G, s, t):
    h = _straight(G)
    return _bidirectional(G, s, t, lambda v: 0.5 * (h(v, t) - h(v, s)),
                          alternate="strict")
