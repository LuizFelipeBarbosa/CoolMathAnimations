"""A* on real New York streets — 9:16 short. Pathfinding 2/4.

Same map, same route as dijkstra.py (West Village -> Crown Heights).
A* is Dijkstra plus a compass: it ranks corners by distance-driven-so-far
PLUS the straight-line guess still to go. The video walks that score at
ONE pair of corners (both 2.0 km of driving; the goal-side one wins),
then replays the search in three data-derived phases: the dart at the
goal, the stall where the beeline crosses bridge-less water, and the
shoreline hunt that finds the Manhattan Bridge. Payoff: same route,
1,471 corners instead of 6,829 — every count computed from lib code.

Render:  tools/render.sh astar
Check:   uv run python tools/frames.py astar
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import numpy as np

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circumscribe,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    LaggedStart,
    Succession,
    VGroup,
    rate_functions,
)

from lib.base import BrandShortScene, use_portrait
from lib.brand import BLUE, INK, LINE, RED, YELLOW, annotation
from lib.osm import (
    endpoints,
    load_graph,
    network_lines,
    path_line,
    scene_positions,
    undirected_segments,
)
from lib.pathfind import astar, dijkstra, index_chunks, straight_line

use_portrait()   # MUST run at import time, before the class body

G = load_graph()
POS = scene_positions(G)
SEGS = undirected_segments(G)
START, GOAL = endpoints(G)
RESULT = astar(G, START, GOAL)
DIJ = dijkstra(G, START, GOAL)     # part 1's flood: recap + payoff contrast
N_NODES = len(G.nodes)
H = straight_line(G)               # beeline meters, same metric as astar()
RATIO = DIJ.expanded / RESULT.expanded

# ---- Mechanism beat: two corners, both ~2.0 km of driving from start. ------
# Dijkstra's settle set gives the optimal driven distance to EVERY corner,
# so pick the band that rounds to 2.0 km and take its goal-nearest and
# goal-farthest members. A* scores both as driven + beeline-left.
_PARENT = {n: p for n, p, _, _ in DIJ.settled}


def _driven_path(n):
    path = [n]
    while _PARENT[path[-1]] is not None:
        path.append(_PARENT[path[-1]])
    return path[::-1]


_BAND = [(n, d) for n, p, _, d in DIJ.settled if 1950 <= d <= 2049]
GOOD_N, GOOD_G = min(_BAND, key=lambda e: H(e[0], GOAL))
# The off-course corner is picked by perpendicular offset from the
# start->goal line (not max h) so its beeline reads as a SEPARATE dashed
# line on screen instead of overlapping the goal-side corner's.
_A, _B = POS[START][:2], POS[GOAL][:2]
_U = (_B - _A) / float(np.hypot(*(_B - _A)))


def _perp(n):
    v = POS[n][:2] - _A
    return abs(v[0] * _U[1] - v[1] * _U[0])


BAD_N, BAD_G = max(_BAND, key=lambda e: _perp(e[0]))
GOOD_H, BAD_H = H(GOOD_N, GOAL), H(BAD_N, GOAL)

# ---- Replay staging: dart / shore hunt / sprint, derived from the data. ----
# The bridge is the longest edge on the route; the river stall is the
# closest-to-goal shore corner settled BEFORE the bridge's far end; the
# dart phase ends when the running min beeline first nears that stall.
_edge_len = (lambda u, v: min(float(d["length"]) for d in G[u][v].values()))
_BRIDGE_U, _BRIDGE_V = max(zip(RESULT.path, RESULT.path[1:]),
                           key=lambda e: _edge_len(*e))
_SETTLE_IDX = {n: i for i, (n, _, _, _) in enumerate(RESULT.settled)}
I_BRIDGE = _SETTLE_IDX[_BRIDGE_V]
STALL_N = min((n for n, _, _, _ in RESULT.settled[:I_BRIDGE]),
              key=lambda n: H(n, GOAL))
_run_min, _run = float("inf"), []
for _n, _, _, _ in RESULT.settled:
    _run_min = min(_run_min, H(_n, GOAL))
    _run.append(_run_min)
I_RIVER = next(i for i, x in enumerate(_run) if x <= H(STALL_N, GOAL) * 1.06)

DART_CHUNKS = index_chunks(RESULT.settled[:I_RIVER], 4)
HUNT_CHUNKS = index_chunks(RESULT.settled[I_RIVER:I_BRIDGE], 5)
SPRINT_CHUNKS = index_chunks(RESULT.settled[I_BRIDGE:], 6)
SPRINT_TIMES = [0.38, 0.32, 0.28, 0.26, 0.24, 0.22]

CAPTION_Y = 3.55   # lowered caption band: clears the 3-line readout above
                   # and the map's top edge (y = 2.5) below

# BEATS (draft-verified against frames; 51.5 s total):
#   0.0  title card (faded by 4.4)
#   4.4  setup: same map, start + goal labeled (caption up 6.9)
#   9.3  recap: dijkstra's 6,829-corner flood ghost (out by 11.9)
#  13.0  mechanism a: two corners, 2.0 km driven (labels land 15.4)
#  16.7  mechanism b: + the beeline guess (score labels 19.1)
#  21.7  mechanism c: lowest total goes first (loser fades)
#  24.4  "leans toward the goal" -> dart replay 25.0-27.0
#  28.6  river trap: blocked beeline (stall line up to 31.1)
#  31.2  shore hunt 31.7-34.4
#  35.0  manhattan bridge caption + sprint (ends 36.1)
#  36.5  payoff: route 36.5-38.3, counts 40.0, note+circumscribe 41.6-42.6
#  44.4  end card (text ~46.7); ends 51.5


class AStarScene(BrandShortScene):
    def caption(self, text, y=CAPTION_Y):
        return super().caption(text, y=y)

    # Text is SWAPPED by crossfade, never Transform-morphed: Transform
    # between two different texts scrambles the glyphs mid-flight, which
    # reads as overlapping type on a phone.
    def recap(self, text):
        new = self.caption(text)
        anims = [Succession(FadeOut(self.cap), FadeIn(new))]
        self.cap = new
        return anims

    def rereadout(self, text):
        new = self.readout(text)
        anims = [Succession(FadeOut(self.rd), FadeIn(new))]
        self.rd = new
        return anims

    def construct(self):
        # 1. HOOK ------------------------------------------------------------
        self.title_card("give the search\na compass",
                        "pathfinding 2/4 — same map, same route", hold=1.2)
        self.add_watermark()

        # 2. SETUP — the same board as part 1. -------------------------------
        city = network_lines(SEGS, POS, LINE, stroke_width=1.0)
        self.play(Create(city, lag_ratio=0), run_time=1.6)

        start_dot = Dot(POS[START], radius=0.10, color=BLUE)
        goal_dot = Dot(POS[GOAL], radius=0.10, color=YELLOW)
        s_lbl = annotation("start", font_size=22, color=INK)
        s_lbl.next_to(start_dot, DOWN, buff=0.15)
        g_lbl = annotation("goal", font_size=22, color=INK)
        g_lbl.next_to(goal_dot, UP, buff=0.15)

        stage, limit = self.stage_label("a*", "the fastest route")
        self.rd = self.readout(f"new york city\ncorners: {N_NODES:,}")
        self.cap = self.caption("same city, same job:\nfastest way to the goal")
        self.play(FadeIn(start_dot), FadeIn(goal_dot),
                  FadeIn(s_lbl, shift=UP * 0.2), FadeIn(g_lbl, shift=UP * 0.2),
                  FadeIn(stage), FadeIn(limit), FadeIn(self.rd),
                  FadeIn(self.cap), run_time=0.9)
        self.wait(1.3)

        # 3. RECAP — what part 1's blind flood cost. --------------------------
        ghost_edges = [(p, n) for n, p, _, _ in DIJ.settled if p is not None]
        ghost = network_lines(ghost_edges, POS, BLUE, stroke_width=1.8,
                              opacity=0.4)
        self.play(*self.recap("part one: dijkstra\nflooded the whole map"),
                  *self.rereadout(f"dijkstra: {DIJ.expanded:,}\n"
                                  "corners checked"),
                  FadeIn(ghost), run_time=1.2)
        self.add(start_dot, goal_dot)
        self.wait(1.6)
        self.play(*self.recap("a* scores every corner\nwith two numbers"),
                  FadeOut(ghost), run_time=1.0)
        self.wait(0.9)

        # 4. MECHANISM — the score, at two real corners. ----------------------
        # (a) both corners sit at 2.0 km of driving from the start
        good_dot = Dot(POS[GOOD_N], radius=0.09, color=BLUE)
        bad_dot = Dot(POS[BAD_N], radius=0.09, color=BLUE)
        good_trace = path_line(_driven_path(GOOD_N), POS, BLUE, stroke_width=4)
        bad_trace = path_line(_driven_path(BAD_N), POS, BLUE, stroke_width=4)
        good_lbl = annotation(f"{GOOD_G / 1000:.1f} km", font_size=20,
                              color=INK)
        good_lbl.next_to(good_dot, RIGHT, buff=0.18).shift(UP * 0.12)
        bad_lbl = annotation(f"{BAD_G / 1000:.1f} km", font_size=20,
                             color=INK)
        bad_lbl.next_to(bad_dot, UP, buff=0.18)
        self.play(*self.recap("number one: kilometres\ndriven to get there"),
                  LaggedStart(Create(good_trace), Create(bad_trace),
                              lag_ratio=0.25),
                  run_time=1.8, rate_func=rate_functions.ease_out_cubic)
        self.play(FadeIn(good_dot), FadeIn(bad_dot),
                  FadeIn(good_lbl, shift=UP * 0.2),
                  FadeIn(bad_lbl, shift=UP * 0.2), run_time=0.7)
        self.wait(1.3)

        # (b) add the beeline still left to the goal
        good_guess = DashedLine(POS[GOOD_N], POS[GOAL], color=RED,
                                stroke_width=3, dash_length=0.12)
        bad_guess = DashedLine(POS[BAD_N], POS[GOAL], color=RED,
                               stroke_width=3, dash_length=0.12)
        good_score = annotation(
            f"{GOOD_G / 1000:.1f} + {GOOD_H / 1000:.1f}\n"
            f"= {(GOOD_G + GOOD_H) / 1000:.1f} km",
            font_size=20, color=INK)
        good_score.next_to(good_dot, RIGHT, buff=0.18).shift(UP * 0.12)
        bad_score = annotation(
            f"{BAD_G / 1000:.1f} + {BAD_H / 1000:.1f}\n"
            f"= {(BAD_G + BAD_H) / 1000:.1f} km",
            font_size=20, color=INK)
        bad_score.next_to(bad_dot, UP, buff=0.18)
        self.play(*self.recap("number two: the beeline\nstill left to the goal"),
                  LaggedStart(Create(good_guess), Create(bad_guess),
                              lag_ratio=0.25),
                  run_time=1.6)
        self.play(Succession(FadeOut(good_lbl), FadeIn(good_score)),
                  Succession(FadeOut(bad_lbl), FadeIn(bad_score)),
                  run_time=0.8)
        self.wait(1.6)

        # (c) lower total goes first — the goal-side corner wins
        loser = VGroup(bad_dot, bad_trace, bad_guess, bad_score)
        self.play(*self.recap("lowest total goes first:\nthe goal-side corner"),
                  loser.animate.set_opacity(0.2), run_time=1.0)
        self.play(good_dot.animate.scale(1.4), run_time=0.4,
                  rate_func=rate_functions.there_and_back)
        self.wait(1.3)

        mech = VGroup(good_dot, good_trace, good_guess, good_score, loser)
        self.play(*self.recap("so the whole search\nleans toward the goal"),
                  FadeOut(mech, shift=DOWN * 0.2), FadeOut(s_lbl),
                  run_time=1.0)
        self.wait(0.6)

        # 5. DART — the frontier chases the goal. -----------------------------
        explored = 0
        for i, chunk in enumerate(DART_CHUNKS):
            explored += len(chunk)
            anims = [FadeIn(network_lines(
                [(p, n) for n, p, _, _ in chunk if p is not None],
                POS, BLUE, stroke_width=1.8))]
            if i % 2 == 0:
                anims.extend(self.rereadout(
                    f"explored: {explored:,}\nof {N_NODES:,} corners"))
            self.play(*anims, run_time=0.5)
        self.add(start_dot, goal_dot)
        self.wait(0.4)

        # 6. RIVER TRAP — the guess says swim; the shore says no. -------------
        stall_guess = DashedLine(POS[STALL_N], POS[GOAL], color=RED,
                                 stroke_width=3, dash_length=0.12)
        self.play(*self.recap("blocked — the beeline\ncrosses open water"),
                  Create(stall_guess), run_time=1.2)
        self.wait(1.6)
        self.play(*self.recap("stuck corners score worse,\nso it slides down the shore"),
                  FadeOut(stall_guess), run_time=1.0)
        self.wait(0.5)
        for i, chunk in enumerate(HUNT_CHUNKS):
            explored += len(chunk)
            anims = [FadeIn(network_lines(
                [(p, n) for n, p, _, _ in chunk if p is not None],
                POS, BLUE, stroke_width=1.8))]
            if i % 2 == 0:
                anims.extend(self.rereadout(
                    f"explored: {explored:,}\nof {N_NODES:,} corners"))
            self.play(*anims, run_time=0.55)
        self.add(start_dot, goal_dot)

        # 7. BRIDGE FOUND — sprint to the goal. -------------------------------
        for i, chunk in enumerate(SPRINT_CHUNKS):
            explored += len(chunk)
            anims = [FadeIn(network_lines(
                [(p, n) for n, p, _, _ in chunk if p is not None],
                POS, BLUE, stroke_width=1.8))]
            if i == 0:
                anims.extend(self.recap("the manhattan bridge —\na way across"))
            if i % 2 == 0 or i == len(SPRINT_CHUNKS) - 1:
                anims.extend(self.rereadout(
                    f"explored: {explored:,}\nof {N_NODES:,} corners"))
            self.play(*anims, run_time=SPRINT_TIMES[i])
        self.add(start_dot, goal_dot)
        self.wait(0.4)

        # 8. PAYOFF — same route, a fraction of the search. -------------------
        route = path_line(RESULT.path, POS, RED, stroke_width=6)
        self.play(*self.recap("found it — the exact\nsame fastest route"),
                  Create(route), run_time=1.8)
        self.add(start_dot, goal_dot)
        self.play(*self.rereadout(
            f"a*: {RESULT.expanded:,} corners\n"
            f"dijkstra: {DIJ.expanded:,}\n"
            f"route: {RESULT.cost / 1000:.1f} km"), run_time=0.6)
        self.wait(1.0)

        self.play(*self.recap(f"dijkstra searched\n{RATIO:.1f}× as much"),
                  FadeIn(ghost), run_time=1.2)
        self.add(route, start_dot, goal_dot)
        note = self.note(
            f"{DIJ.expanded:,} → {RESULT.expanded:,} corners", self.cap)
        self.play(FadeIn(note, shift=UP * 0.2), run_time=0.5)
        self.play(Circumscribe(note, color=YELLOW, stroke_width=3,
                               run_time=1.0))
        self.wait(1.8)

        # 9. RECAP -------------------------------------------------------------
        frac = {2: "half", 3: "a third", 4: "a quarter",
                5: "a fifth", 6: "a sixth"}[round(RATIO)]
        self.end_card("even against a river, "
                      f"a compass cuts the search to {frac}.",
                      kicker="next: search from both ends", hold=2.6)
