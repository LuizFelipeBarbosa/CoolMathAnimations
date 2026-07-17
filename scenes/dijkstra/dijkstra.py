"""Dijkstra's algorithm on real New York streets — 9:16 short.

Video 1 of the pathfinding series (dijkstra -> a* -> bidirectional
dijkstra -> bidirectional a*), all four on the SAME map and route (West
Village -> Crown Heights, diagonally across the East River) so the
explored-node counts are comparable: 6829 / 1471 / 4189 / 1332.

Rework (step-by-step standard): before the wave is released, the scene
zooms ~34x into the start corner and performs ONE settle step slowly —
measure the three outgoing streets, visit the nearest corner, note ITS
neighbors' totals-from-start — then repeats it twice fast, zooms back
out, and releases the full wave. All meter labels and the corner counts
come live from lib.osm / lib.pathfind (RESULT.settled), never hardcoded.

Dijkstra settles nodes in order of distance from the start, so its
frontier is a wave spreading at constant speed in every direction — it
has no idea where the goal is. The wave is replayed in equal-distance
bands (lib.pathfind.cost_bands), which is exactly what the algorithm's
priority queue does. First touch of the goal = provably fastest route.

Render:  tools/render.sh dijkstra
Check:   uv run python tools/frames.py dijkstra
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import numpy as np
from manim import (
    DOWN,
    UP,
    AnimationGroup,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    Flash,
    GrowFromCenter,
    LaggedStart,
    Line,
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
from lib.pathfind import cost_bands, dijkstra

use_portrait()   # MUST run at import time, before the class body

N_WAVES = 22          # equal-distance frontier bands
WAVE_TIME = 0.32      # seconds per band -> ~7 s of spreading
READOUT_EVERY = 4     # refresh the explored-counter every k bands

G = load_graph()
POS = scene_positions(G)
SEGS = undirected_segments(G)
START, GOAL = endpoints(G)
RESULT = dijkstra(G, START, GOAL)
N_NODES = len(G.nodes)

# The mechanism beat's cast, straight from the settle log (no hardcoding):
# the corners whose best route is a single street from the start, and the
# corners first reached THROUGH the nearest of them. settled is ordered by
# distance, so both lists come out sorted nearest-first.
FIRST = RESULT.settled[1][0]                                     # nearest corner
START_NB = [(n, d) for n, p, _, d in RESULT.settled if p == START]
SECOND_NB = [(n, d) for n, p, _, d in RESULT.settled if p == FIRST]

ZOOM = 34.0                        # zoom factor for the one-corner close-up
ZC = np.array([0.2, -0.3, 0.0])    # where the start corner sits while zoomed

CAPTION_Y = 3.55   # lowered caption band: clears the 3-line readout above
                   # and the map's top edge (y = 2.5) below

# BEATS (cumulative; verified against draft frames, 50.6s total):
#   0.0  title card (hook question)
#   4.6  setup: city drawn, labeled
#   7.5  start + goal dots land
#  10.1  zoom into the start corner
#  12.9  step 1a: measure the three streets out
#  16.4  step 1b: visit the nearest corner (32 m)
#  19.0  step 1c: note ITS neighbors, totals from start
#  22.4  steps 2-3: same move, fast
#  24.6  zoom back out
#  27.1  wave released (blind, spreads by travel time)
#  34.2  goal touched -> flash, "provably fastest" beat
#  37.9  payoff: red route traced over the blue flood
#  43.5  end card; ends 50.5


class DijkstraScene(BrandShortScene):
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
        sp = POS[START]

        def z(p):
            """Map coordinate -> its position in the zoomed close-up."""
            return (p - sp) * ZOOM + ZC

        # 1. HOOK
        self.title_card("what's the\nfastest route\nacross nyc?",
                        "pathfinding 1/4 · dijkstra", hold=1.5)
        self.add_watermark()

        # 2. SETUP — the city as a ghost, then the two endpoints.
        city = network_lines(SEGS, POS, LINE, stroke_width=1.0)
        stage, limit = self.stage_label("dijkstra", "the fastest route")
        self.rd = self.readout(f"new york city\ncorners: {N_NODES:,}")
        self.cap = self.caption("this is new york.\nevery line is a street.")
        self.play(Create(city, lag_ratio=0),
                  FadeIn(stage), FadeIn(limit), FadeIn(self.rd),
                  FadeIn(self.cap), run_time=1.8)
        self.wait(1.0)

        start_dot = Dot(sp, radius=0.10, color=BLUE)
        goal_dot = Dot(POS[GOAL], radius=0.10, color=YELLOW)
        s_lbl = annotation("start", font_size=22, color=INK)
        s_lbl.next_to(start_dot, DOWN, buff=0.15)
        g_lbl = annotation("goal", font_size=22, color=INK)
        g_lbl.next_to(goal_dot, UP, buff=0.15)
        self.play(*self.recap("from the west village\nto crown heights"),
                  LaggedStart(GrowFromCenter(start_dot),
                              FadeIn(s_lbl, shift=UP * 0.2),
                              GrowFromCenter(goal_dot),
                              FadeIn(g_lbl, shift=DOWN * 0.2),
                              lag_ratio=0.35,
                              rate_func=rate_functions.ease_out_cubic),
                  run_time=1.6)
        self.wait(1.0)

        # 3. MECHANISM — zoom into the start corner and do ONE step of the
        # algorithm slowly, with the real distances from the settle log.
        self.play(*self.recap("watch its one move,\nup close"),
                  *self.rereadout(f"explored: 1\nof {N_NODES:,} corners"),
                  city.animate.scale(ZOOM, about_point=sp).shift(ZC - sp),
                  start_dot.animate.move_to(ZC),
                  s_lbl.animate.move_to(ZC + UP * 0.38),
                  FadeOut(goal_dot), FadeOut(g_lbl),
                  run_time=1.8)
        self.wait(1.0)

        # 3a. Measure the streets leading out of this corner.
        cand = {}   # node -> (edge line, corner dot, meter label)
        for n, d in START_NB:
            out = (POS[n] - sp) / np.linalg.norm(POS[n] - sp)
            if n == FIRST:
                # This corner grows onward edges in beat 3c — park its
                # label on the perpendicular side so they never cross it.
                out = np.array([-out[1], out[0], 0.0])
                if out[1] < 0:
                    out = -out
            edge = Line(z(sp), z(POS[n]), color=INK, stroke_width=2.5)
            dot = Dot(z(POS[n]), radius=0.07, color=INK)
            lbl = annotation(f"{d:.0f} m", font_size=20, color=INK)
            lbl.next_to(dot, out, buff=0.18)
            cand[n] = (edge, dot, lbl)
        self.play(*self.recap("three streets lead out.\nmeasure each one."),
                  LaggedStart(*[AnimationGroup(Create(e), FadeIn(dt),
                                               FadeIn(lb, shift=UP * 0.15))
                                for e, dt, lb in cand.values()],
                              lag_ratio=0.4,
                              rate_func=rate_functions.ease_out_cubic),
                  run_time=2.2)
        self.wait(1.3)

        # 3b. The rule: visit the nearest unvisited corner.
        n1, d1 = START_NB[0]
        settle1 = Line(z(sp), z(POS[n1]), color=BLUE, stroke_width=4)
        self.play(*self.recap(f"visit the nearest\ncorner first — {d1:.0f} m"),
                  *self.rereadout(f"explored: 2\nof {N_NODES:,} corners"),
                  Create(settle1),
                  cand[n1][1].animate.set_color(BLUE).scale(1.3),
                  run_time=1.3)
        self.wait(1.3)

        # 3c. ...and note ITS neighbors — labeled with TOTALS from start.
        second = {}
        for n, d in SECOND_NB:
            out = (POS[n] - POS[FIRST]) / np.linalg.norm(POS[n] - POS[FIRST])
            edge = Line(z(POS[FIRST]), z(POS[n]), color=INK, stroke_width=2.5)
            dot = Dot(z(POS[n]), radius=0.07, color=INK)
            lbl = annotation(f"{d:.0f} m", font_size=20, color=INK)
            lbl.next_to(dot, out, buff=0.18)
            second[n] = (edge, dot, lbl)
        self.play(*self.recap("then note its neighbors —\ntotals from the start"),
                  LaggedStart(*[AnimationGroup(Create(e), FadeIn(dt),
                                               FadeIn(lb, shift=UP * 0.15))
                                for e, dt, lb in second.values()],
                              lag_ratio=0.4,
                              rate_func=rate_functions.ease_out_cubic),
                  run_time=1.9)
        self.wait(1.5)

        # 3d. Same move, twice more, fast: 46 m corner, then 103 m corner.
        n2, _ = START_NB[1]
        n3, _ = SECOND_NB[0]
        settle2 = Line(z(sp), z(POS[n2]), color=BLUE, stroke_width=4)
        settle3 = Line(z(POS[FIRST]), z(POS[n3]), color=BLUE, stroke_width=4)
        self.play(*self.recap("same move,\nagain and again"),
                  *self.rereadout(f"explored: 3\nof {N_NODES:,} corners"),
                  Create(settle2),
                  cand[n2][1].animate.set_color(BLUE).scale(1.3),
                  run_time=0.8)
        self.play(*self.rereadout(f"explored: 4\nof {N_NODES:,} corners"),
                  Create(settle3),
                  second[n3][1].animate.set_color(BLUE).scale(1.3),
                  run_time=0.6)
        self.wait(0.8)

        # 3e. Zoom back out; the settled blue streets shrink into place as
        # the seed of the wave. Ink candidates + labels retire.
        minis = [m for grp in (cand, second) for m in grp.values()]
        zoom_back = VGroup(city, settle1, settle2, settle3)
        self.play(*self.recap("that's the whole\nalgorithm. release it."),
                  zoom_back.animate.scale(1 / ZOOM, about_point=ZC)
                                   .shift(sp - ZC),
                  start_dot.animate.move_to(sp),
                  FadeIn(goal_dot), FadeIn(g_lbl),
                  FadeOut(s_lbl),
                  *[FadeOut(m) for e, dt, lb in minis for m in (dt, lb)],
                  *[FadeOut(e) for e, dt, lb in minis],
                  run_time=1.8)
        self.wait(0.6)

        # 4. MOVE — the frontier spreads, nearest corner first, blind to
        # the goal. One play per distance band = constant wave speed.
        explored = 0
        for i, band in enumerate(cost_bands(RESULT.settled, N_WAVES)):
            edges = [(p, n) for n, p, _, _ in band if p is not None]
            explored += len(band)
            if not edges:
                continue
            wave = network_lines(edges, POS, BLUE, stroke_width=1.8)
            anims = [FadeIn(wave)]
            if i == 4:
                anims.extend(self.recap("the wave spreads\nby travel time"))
            if i == 13:
                anims.extend(self.recap("no idea where\nthe goal is"))
            if i % READOUT_EVERY == 0 or i == N_WAVES - 1:
                anims.extend(self.rereadout(
                    f"explored: {explored:,}\nof {N_NODES:,} corners"))
            self.play(*anims, run_time=WAVE_TIME)
        self.add(start_dot, goal_dot)   # keep the dots on top of the wave

        # Goal reached — the one yellow emphasis of the video.
        self.play(Flash(goal_dot, color=YELLOW, flash_radius=0.35),
                  run_time=0.9)
        self.play(*self.recap("the first touch is\nprovably the fastest"),
                  run_time=0.8)
        note = self.note("no shorter route exists", self.cap)
        self.play(FadeIn(note, shift=UP * 0.15), run_time=0.6)
        self.wait(1.4)

        # 5. PAYOFF — the answer in red, on top of the sea of blue.
        route = path_line(RESULT.path, POS, RED, stroke_width=6)
        self.play(*self.recap("trace it back:\nthe fastest route"),
                  FadeOut(note),
                  Create(route),
                  run_time=2.2)
        self.add(start_dot, goal_dot)
        note2 = self.note(f"{RESULT.expanded:,} corners checked", self.cap)
        self.play(FadeIn(note2, shift=UP * 0.15),
                  *self.rereadout(
                      f"explored: {RESULT.expanded:,}\n"
                      f"of {N_NODES:,} corners\n"
                      f"route: {RESULT.cost / 1000:.1f} km"),
                  run_time=0.8)
        self.wait(2.6)

        self.end_card("perfect route.\nbut it explored\nwith its eyes shut.",
                      kicker="next: give it a compass", hold=3.0)
