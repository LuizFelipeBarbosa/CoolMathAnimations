"""Real street networks for the pathfinding series, via OSMnx.

`load_graph()` returns a lower-NYC drive network as a projected NetworkX
MultiDiGraph (edge lengths in meters), downloading once and caching the
graphml under cache/osm/. `scene_positions()` scales the node coordinates
into a portrait-frame art box, and `network_lines()` packs thousands of
street segments into a single VMobject so Manim can draw a whole city
without one mobject per street.

The pathfinding scenes all share ONE map and ONE start/goal pair so the
"explored" counts are comparable across the series. The route (West
Village -> Crown Heights, ~9.3 km, a DIAGONAL across the frame) was
chosen so the search is genuinely HARD: the straight line crosses the
East River at the bridge-less Navy Yard stretch, so A*'s compass slams
into water and has to hunt along the shore for a crossing (the route
takes the Manhattan Bridge). That mid-route water trap is also what
keeps bidirectional A* ahead of plain A* — with an East Village start
the beeline points straight at the Williamsburg Bridge, A* barely
suffers, and the combined algorithm loses its crown. Meeting point
lands at 0.51 of the path. See tests/verify_pathfind.py.
"""

from pathlib import Path

import numpy as np
from manim import VMobject

# Lower New York: Manhattan below ~96th St equivalent, western Brooklyn,
# the East River and the harbor as negative space.
BBOX = (-74.030, 40.660, -73.920, 40.780)   # W, S, E, N
GRAPHML = Path(__file__).resolve().parent.parent / "cache" / "osm" / \
    "nyc_drive.graphml"

START_LATLON = (40.7335, -74.0030)   # West Village, Manhattan
GOAL_LATLON = (40.6770, -73.9440)    # Crown Heights, Brooklyn — down-right

# Series stats (from tests/verify_pathfind.py) — quoted across the videos:
# dijkstra 6829, a* 1471, bidi-dijkstra 4189, bidi-a* 1332 nodes explored.


def load_graph():
    """Lower-NYC drive network, projected (meters). Cached on disk."""
    import osmnx as ox

    ox.settings.use_cache = True
    ox.settings.cache_folder = str(GRAPHML.parent / "http_cache")
    if GRAPHML.exists():
        G = ox.load_graphml(GRAPHML)
    else:
        GRAPHML.parent.mkdir(parents=True, exist_ok=True)
        G = ox.graph_from_bbox(BBOX, network_type="drive")
        ox.save_graphml(G, GRAPHML)
    # Keep lon/lat on every node so endpoints() can snap to a place after
    # x/y become projected meters.
    for _, d in G.nodes(data=True):
        d["lon"], d["lat"] = d["x"], d["y"]
    return ox.project_graph(G)


def endpoints(G):
    """(start, goal) node ids for the series' shared route.

    G is projected, so snap on the original lon/lat attributes that
    project_graph keeps on every node (nearest_nodes would want x/y in
    the projected CRS).
    """
    def nearest(lat, lon):
        return min(G.nodes,
                   key=lambda n: (G.nodes[n]["lat"] - lat) ** 2 +
                                 (G.nodes[n]["lon"] - lon) ** 2)

    return nearest(*START_LATLON), nearest(*GOAL_LATLON)


def scene_positions(G, height=7.7, center=(-0.2, -1.35)):
    """node id -> np.array([x, y, 0]) scene coords, aspect preserved.

    Sized by HEIGHT; the defaults put the map inside the portrait safe
    zone with its top edge at y = 2.5 — clear of the caption band, which
    the pathfinding scenes lower to y = 3.55 so a three-line readout, a
    two-line caption, and a note can stack without anything touching
    the art.
    """
    xs = {n: d["x"] for n, d in G.nodes(data=True)}
    ys = {n: d["y"] for n, d in G.nodes(data=True)}
    x0, x1 = min(xs.values()), max(xs.values())
    y0, y1 = min(ys.values()), max(ys.values())
    s = height / (y1 - y0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return {
        n: np.array([(xs[n] - cx) * s + center[0],
                     (ys[n] - cy) * s + center[1], 0.0])
        for n in G.nodes
    }


def undirected_segments(G):
    """Each physical street once, as (u, v) node pairs (two-way streets
    appear twice in the MultiDiGraph; drawing both just doubles ink)."""
    seen = set()
    segs = []
    for u, v in G.edges(keys=False):
        key = (u, v) if u <= v else (v, u)
        if key not in seen and u != v:
            seen.add(key)
            segs.append((u, v))
    return segs


def network_lines(segments, pos, color, stroke_width=1.0, opacity=1.0):
    """Thousands of street segments as ONE VMobject (one subpath each) —
    the only way to put a whole city on screen without melting Manim."""
    vm = VMobject(stroke_color=color, stroke_width=stroke_width,
                  fill_opacity=0)
    for u, v in segments:
        vm.start_new_path(pos[u])
        vm.add_line_to(pos[v])
    vm.set_stroke(opacity=opacity)
    return vm


def path_line(nodes, pos, color, stroke_width=5.0):
    """A route as a single polyline VMobject."""
    vm = VMobject(stroke_color=color, stroke_width=stroke_width,
                  fill_opacity=0)
    vm.start_new_path(pos[nodes[0]])
    for n in nodes[1:]:
        vm.add_line_to(pos[n])
    return vm
