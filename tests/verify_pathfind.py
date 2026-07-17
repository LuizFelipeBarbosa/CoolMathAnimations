#!/usr/bin/env -S uv run python
"""Verify lib/pathfind.py: all four searches must return the exact
shortest-path cost networkx computes, on the series route and on random
origin-destination pairs. Also prints the explored-node counts the videos
will quote — run this again if the route or map ever changes."""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import networkx as nx

from lib import osm, pathfind

G = osm.load_graph()
start, goal = osm.endpoints(G)
print(f"graph: {len(G.nodes)} nodes, {len(G.edges)} edges")

rng = random.Random(7)
nodes = list(G.nodes)
pairs = [(start, goal)] + [
    (rng.choice(nodes), rng.choice(nodes)) for _ in range(6)]

for s, t in pairs:
    try:
        ref = nx.shortest_path_length(G, s, t, weight="length")
    except nx.NetworkXNoPath:
        print(f"{s}->{t}: unreachable, skipped")
        continue
    d = pathfind.dijkstra(G, s, t)
    a = pathfind.astar(G, s, t)
    bd, _ = pathfind.bidirectional_dijkstra(G, s, t)
    ba, _ = pathfind.bidirectional_astar(G, s, t)
    for name, r in [("dijkstra", d), ("astar", a),
                    ("bidi-dijkstra", bd), ("bidi-astar", ba)]:
        assert abs(r.cost - ref) < 1e-6, \
            f"{name} {s}->{t}: {r.cost} != {ref}"
    tag = "SERIES ROUTE" if (s, t) == (start, goal) else f"{s}->{t}"
    print(f"OK {tag}: {ref / 1000:.2f} km | expanded: "
          f"dijkstra {d.expanded}, a* {a.expanded}, "
          f"bidi-dijkstra {bd.expanded}, bidi-a* {ba.expanded}")

print("all searches exact ✓")
