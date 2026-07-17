"""Bidirectional A* on real New York streets — 9:16 short. Pathfinding 4/4.

The series finale — both tricks at once. Same map, same route as parts
1-3 (West Village -> Crown Heights). Structure: one-beat recap of the
whole series (blind flood -> compass dart -> two waves, each ghosted
with its measured cost), state the combination plainly (two darts, one
from each end, each aimed at the other side), run it, then the
MECHANISM beat — part 2's river trap gets SPLIT between the two
searches: the ghost of A*'s lonely shoreline hunt fades in, then the
two-colored coverage shows each dart only takes its own half. Payoff:
the full four-row series scoreboard, every count computed from lib
code at import (6,829 / 1,471 / 4,189 / 1,332), with the one yellow
emphasis on the winner.

Forward dart is blue (the mover), backward dart is red (it grows out
of the target), meeting corner is the one small yellow shape.

Render:  tools/render.sh bidirectional_astar
Check:   uv run python tools/frames.py bidirectional_astar
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import numpy as np
from manim import (
    DOWN,
    UP,
    Arrow,
    Circumscribe,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    GrowArrow,
    GrowFromCenter,
    LaggedStart,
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
from lib.pathfind import (
    astar,
    bidirectional_astar,
    bidirectional_dijkstra,
    dijkstra,
    index_chunks,
    straight_line,
)

use_portrait()   # MUST run at import time, before the class body

G = load_graph()
POS = scene_positions(G)
SEGS = undirected_segments(G)
START, GOAL = endpoints(G)
RESULT, MEET = bidirectional_astar(G, START, GOAL)
DIJ = dijkstra(G, START, GOAL)
AST = astar(G, START, GOAL)
BID, _ = bidirectional_dijkstra(G, START, GOAL)
N_NODES = len(G.nodes)
RATIO = DIJ.expanded / RESULT.expanded

# ---- Mechanism beat: part 2's lonely shoreline hunt, as a ghost. ------------
# Same derivation as astar.py: the bridge is the longest edge on A*'s
# route; the stall is the closest-to-goal corner settled before the
# bridge's far end; the hunt is everything settled between first
# touching the stall's beeline and crossing the bridge.
H = straight_line(G)
_edge_len = (lambda u, v: min(float(d["length"]) for d in G[u][v].values()))
_ABRIDGE_U, _ABRIDGE_V = max(zip(AST.path, AST.path[1:]),
                             key=lambda e: _edge_len(*e))
_SETTLE_IDX = {n: i for i, (n, _, _, _) in enumerate(AST.settled)}
I_BRIDGE = _SETTLE_IDX[_ABRIDGE_V]
STALL_N = min((n for n, _, _, _ in AST.settled[:I_BRIDGE]),
              key=lambda n: H(n, GOAL))
_run_min, _run = float("inf"), []
for _n, _, _, _ in AST.settled:
    _run_min = min(_run_min, H(_n, GOAL))
    _run.append(_run_min)
I_RIVER = next(i for i, x in enumerate(_run) if x <= H(STALL_N, GOAL) * 1.06)
HUNT_EDGES = [(p, n) for n, p, _, _ in AST.settled[I_RIVER:I_BRIDGE]
              if p is not None]

# ---- Run staging: 14 equal chunks; pause at the river after chunk 7. -------
# (Verified: after 7/14 the forward dart is ~490 m short of the
# Manhattan-side bridge foot, the backward ~1.5 km from the Brooklyn
# foot — both approaching the water, neither across.)
CHUNKS = index_chunks(RESULT.settled, 14)
I_PAUSE = 7
TIMES_A = [0.9, 0.55, 0.5, 0.45, 0.45, 0.4, 0.4]
TIMES_B = [0.5, 0.45, 0.4, 0.35, 0.3, 0.3, 0.3]

CAPTION_Y = 3.55   # lowered caption band: clears the 3-line readout above
                   # and the map's top edge (y = 2.5) below

# BEATS (cumulative; draft-verified against frames, 54.5 s total):
#   0.0  title card "both tricks, at once" (faded by 4.5)
#   4.5  setup: map, start/goal dots + labels (caption lands 7.3)
#   8.6  series recap: dijkstra flood ghost + count (lands 9.6)
#  11.3  ... a* dart ghost + count (lands 12.3)
#  14.0  ... two-waves ghost + count (lands 15.0)
#  16.7  the plan: two darts caption (lands 17.7)
#  18.5  ... each aimed at the other side (arrows grown 19.6)
#  21.2  run phase A: darts race at each other (ends 24.9)
#  24.9  mechanism: river caption (25.9), hunt ghost (28.2),
#        split caption (31.1)
#  32.3  run phase B: both darts converge on the bridge
#  34.9  meet: yellow dot at the manhattan bridge (caption 35.9)
#  37.5  route: same fastest path (drawn 39.4) + readout (39.9)
#  40.9  payoff: scoreboard rows in by 43.0, circumscribe 44.0-45.0
#  47.1  end card (text written ~50); ends 54.5


class BidirectionalAStarScene(BrandShortScene):
    def caption(self, text, y=CAPTION_Y):
        return super().caption(text, y=y)

    # Text is SWAPPED by simultaneous crossfade in ONE play (never
    # Transform-morphed: Transform between two texts scrambles the glyphs
    # mid-flight, and sequential fades flash a blank caption frame).
    def recap(self, text):
        new = self.caption(text)
        anims = [FadeOut(self.cap), FadeIn(new, shift=UP * 0.15)]
        self.cap = new
        return anims

    def rereadout(self, text):
        new = self.readout(text)
        anims = [FadeOut(self.rd), FadeIn(new)]
        self.rd = new
        return anims

    def construct(self):
        # ---- 1. HOOK -------------------------------------------------------
        self.title_card("both tricks,\nat once",
                        "pathfinding 4/4: the finale", hold=1.4)
        self.add_watermark()

        # ---- 2. SETUP — the same board, one last time -----------------------
        city = network_lines(SEGS, POS, LINE, stroke_width=1.0)
        self.play(Create(city, lag_ratio=0), run_time=1.4)

        start_dot = Dot(POS[START], radius=0.10, color=BLUE)
        goal_dot = Dot(POS[GOAL], radius=0.10, color=RED)
        s_lbl = annotation("start", font_size=22, color=INK)
        s_lbl.next_to(start_dot, DOWN, buff=0.15)
        g_lbl = annotation("goal", font_size=22, color=INK)
        g_lbl.next_to(goal_dot, UP, buff=0.15)

        stage, limit = self.stage_label("bidirectional a*",
                                        "the fastest route")
        self.rd = self.readout(f"new york city\ncorners: {N_NODES:,}")
        self.cap = self.caption("same city, same trip —\none last time")
        self.play(FadeIn(start_dot, scale=0.5), FadeIn(goal_dot, scale=0.5),
                  FadeIn(s_lbl, shift=UP * 0.15),
                  FadeIn(g_lbl, shift=DOWN * 0.15),
                  FadeIn(stage), FadeIn(limit), FadeIn(self.rd),
                  FadeIn(self.cap, shift=UP * 0.15), run_time=0.9)
        self.wait(1.3)

        # ---- 3. SERIES RECAP — three ghosts, three costs --------------------
        ghost_dij = network_lines(
            [(p, n) for n, p, _, _ in DIJ.settled if p is not None],
            POS, BLUE, stroke_width=1.6, opacity=0.45)
        ghost_ast = network_lines(
            [(p, n) for n, p, _, _ in AST.settled if p is not None],
            POS, BLUE, stroke_width=1.6, opacity=0.45)
        ghost_bid = VGroup(
            network_lines(
                [(p, n) for n, p, d, _ in BID.settled
                 if p is not None and d == "f"],
                POS, BLUE, stroke_width=1.6, opacity=0.45),
            network_lines(
                [(p, n) for n, p, d, _ in BID.settled
                 if p is not None and d == "b"],
                POS, RED, stroke_width=1.6, opacity=0.35))

        self.play(*self.recap("part one flooded\nthe whole city"),
                  *self.rereadout(f"dijkstra: {DIJ.expanded:,}"),
                  FadeIn(ghost_dij),
                  FadeOut(s_lbl, shift=DOWN * 0.2),
                  FadeOut(g_lbl, shift=UP * 0.2), run_time=1.0)
        self.add(start_dot, goal_dot)
        self.wait(1.7)

        self.play(*self.recap("part two's compass\nfought the river"),
                  *self.rereadout(f"dijkstra: {DIJ.expanded:,}\n"
                                  f"a*: {AST.expanded:,}"),
                  FadeOut(ghost_dij), FadeIn(ghost_ast), run_time=1.0)
        self.add(start_dot, goal_dot)
        self.wait(1.7)

        self.play(*self.recap("part three searched\nfrom both ends"),
                  *self.rereadout(f"dijkstra: {DIJ.expanded:,}\n"
                                  f"a*: {AST.expanded:,}\n"
                                  f"two ends: {BID.expanded:,}"),
                  FadeOut(ghost_ast), FadeIn(ghost_bid), run_time=1.0)
        self.add(start_dot, goal_dot)
        self.wait(1.7)

        # ---- 4. THE PLAN — two darts, one from each end ---------------------
        self.play(*self.recap("the finale: two darts,\none from each end"),
                  FadeOut(ghost_bid), run_time=1.0)
        self.wait(0.8)

        u = POS[GOAL] - POS[START]
        u = u / np.linalg.norm(u)
        arr_f = Arrow(POS[START], POS[START] + u * 1.7, buff=0,
                      color=BLUE, stroke_width=6,
                      max_tip_length_to_length_ratio=0.16)
        arr_b = Arrow(POS[GOAL], POS[GOAL] - u * 1.7, buff=0,
                      color=RED, stroke_width=6,
                      max_tip_length_to_length_ratio=0.16)
        self.play(*self.recap("each one aims\nat the other side"),
                  LaggedStart(GrowArrow(arr_f), GrowArrow(arr_b),
                              lag_ratio=0.3),
                  run_time=1.1, rate_func=rate_functions.ease_out_cubic)
        self.wait(1.6)

        # ---- 5. RUN, phase A — the darts race at each other -----------------
        swept_f, swept_b = VGroup(), VGroup()   # kept so the mechanism beat
        explored = 0                            # can dim them for the ghost
        for i, chunk in enumerate(CHUNKS[:I_PAUSE]):
            fwd = [(p, n) for n, p, d, _ in chunk
                   if p is not None and d == "f"]
            bwd = [(p, n) for n, p, d, _ in chunk
                   if p is not None and d == "b"]
            explored += len(chunk)
            anims = []
            if fwd:
                wave = network_lines(fwd, POS, BLUE, stroke_width=1.8)
                swept_f.add(wave)
                anims.append(FadeIn(wave))
            if bwd:
                wave = network_lines(bwd, POS, RED, stroke_width=1.8,
                                     opacity=0.6)
                swept_b.add(wave)
                anims.append(FadeIn(wave))
            if i == 0:
                anims.extend(self.recap("go — two darts,\nracing at each other"))
                anims.extend([FadeOut(arr_f), FadeOut(arr_b)])
            if i % 2 == 0 or i == I_PAUSE - 1:
                anims.extend(self.rereadout(
                    f"explored: {explored:,}\nof {N_NODES:,} corners"))
            self.play(*anims, run_time=TIMES_A[i])
        self.add(start_dot, goal_dot)

        # ---- 6. MECHANISM — the river trap gets split -----------------------
        self.play(*self.recap("the river — the trap\nthat slowed part two"),
                  run_time=1.0)
        self.wait(1.4)

        # Part 2's lonely shoreline hunt, replayed as a ghost. The live
        # coverage dims so the ghost is the only strong blue on screen.
        hunt_ghost = network_lines(HUNT_EDGES, POS, BLUE,
                                   stroke_width=2.6, opacity=0.65)
        self.play(*self.recap("alone, one dart hunted\nthis whole shoreline"),
                  swept_f.animate.set_stroke(opacity=0.15),
                  swept_b.animate.set_stroke(opacity=0.12),
                  FadeIn(hunt_ghost), run_time=1.0)
        self.add(start_dot, goal_dot)
        self.wait(1.8)

        self.play(*self.recap("now the hunt is split —\neach dart takes half"),
                  swept_f.animate.set_stroke(opacity=1.0),
                  swept_b.animate.set_stroke(opacity=0.6),
                  FadeOut(hunt_ghost), run_time=1.0)
        self.wait(1.2)

        # ---- 7. RUN, phase B — both darts converge on the bridge ------------
        for i, chunk in enumerate(CHUNKS[I_PAUSE:]):
            fwd = [(p, n) for n, p, d, _ in chunk
                   if p is not None and d == "f"]
            bwd = [(p, n) for n, p, d, _ in chunk
                   if p is not None and d == "b"]
            explored += len(chunk)
            anims = []
            if fwd:
                anims.append(FadeIn(network_lines(fwd, POS, BLUE,
                                                  stroke_width=1.8)))
            if bwd:
                anims.append(FadeIn(network_lines(bwd, POS, RED,
                                                  stroke_width=1.8,
                                                  opacity=0.6)))
            if i % 2 == 0 or i == len(TIMES_B) - 1:
                anims.extend(self.rereadout(
                    f"explored: {explored:,}\nof {N_NODES:,} corners"))
            self.play(*anims, run_time=TIMES_B[i])
        self.add(start_dot, goal_dot)

        # ---- 8. MEET — at the manhattan bridge ------------------------------
        meet_dot = Dot(POS[MEET], radius=0.12, color=YELLOW)
        self.play(*self.recap("they meet at the\nmanhattan bridge"),
                  GrowFromCenter(meet_dot),
                  run_time=1.0, rate_func=rate_functions.ease_out_cubic)
        self.wait(1.6)

        # ---- 9. ROUTE — same fastest path, stitched at the meet -------------
        route = path_line(RESULT.path, POS, RED, stroke_width=6)
        self.play(*self.recap("found it — the same\nfastest route again"),
                  Create(route), run_time=1.8)
        self.add(start_dot, goal_dot, meet_dot)
        self.play(*self.rereadout(
            f"explored: {RESULT.expanded:,}\n"
            f"route: {RESULT.cost / 1000:.1f} km"), run_time=0.6)
        self.wait(1.0)

        # ---- 10. PAYOFF — the series scoreboard -----------------------------
        header = annotation("corners explored", font_size=22, color=INK)
        rows = [("dijkstra", DIJ.expanded, INK),
                ("a*", AST.expanded, INK),
                ("two ends", BID.expanded, INK),
                ("both tricks", RESULT.expanded, BLUE)]
        row_mobs = [annotation(f"{name:<12}{v:>6,}", font_size=26, color=c)
                    for name, v, c in rows]
        board = VGroup(header, *row_mobs)
        board.arrange(DOWN, buff=0.22, aligned_edge=np.array([-1.0, 0.0, 0.0]))
        board.move_to([0, 4.15, 0])
        # Retire the readout + caption FIRST (the board takes their zone),
        # then the rows stagger in — no two text blocks mid-crossfade.
        self.play(FadeOut(self.cap, shift=DOWN * 0.2),
                  FadeOut(self.rd, shift=DOWN * 0.2), run_time=0.5)
        self.play(FadeIn(header),
                  LaggedStart(*[FadeIn(r, shift=UP * 0.2) for r in row_mobs],
                              lag_ratio=0.3),
                  run_time=1.6, rate_func=rate_functions.ease_out_cubic)
        self.wait(0.8)
        self.play(Circumscribe(row_mobs[-1], color=YELLOW, stroke_width=3,
                               run_time=1.0))
        self.wait(2.4)

        frac = {4: "a quarter", 5: "a fifth", 6: "a sixth"}[round(RATIO)]
        self.end_card("same fastest route.\n"
                      f"{frac} of the search.",
                      kicker="that's how maps think", hold=3.4)
