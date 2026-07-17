"""Bidirectional Dijkstra on real New York streets — 9:16 short.

Video 3 of the pathfinding series (pathfinding 3/4). Same map, same
route as parts 1-2. Structure: recap part 1's single blind wave and its
cost (6,829 corners, from lib.pathfind at import), state the one new
idea (a second wave from the goal), then the MECHANISM beat — a search
wave is a disc, its cost is its area, area grows like radius², so two
half-radius waves cost ¼ + ¼ = ½ — shown with actual circles on a
ghosted map before the street-level run. Payoff: the measured corner
counts side by side (4,189 vs 6,829, ~39% less work on this
water-bounded map; the ideal 50% needs open margin all around).

Forward wave is blue (the mover), backward wave is red (it grows out of
the target), the meeting corner is the one yellow accent.

Render:  tools/render.sh bidirectional_dijkstra
Check:   uv run python tools/frames.py bidirectional_dijkstra
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import numpy as np
from manim import (
    DOWN,
    UP,
    Circle,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    Flash,
    GrowFromCenter,
    Line,
    ReplacementTransform,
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
from lib.pathfind import bidirectional_dijkstra, cost_bands, dijkstra

use_portrait()   # MUST run at import time, before the class body

N_WAVES = 18          # equal-distance bands for the bidirectional run
WAVE_TIME = 0.32      # cruise speed; the first two bands run slower
RECAP_BANDS = 10      # part-1 flood replay, fast
RECAP_TIME = 0.24
BACK_OPACITY = 0.6    # backward web lighter, so the red route still pops
GHOST_OPACITY = 0.25  # map opacity during the geometry beat

G = load_graph()
POS = scene_positions(G)
SEGS = undirected_segments(G)
START, GOAL = endpoints(G)
RESULT, MEET = bidirectional_dijkstra(G, START, GOAL)
DIJ = dijkstra(G, START, GOAL)

CAPTION_Y = 3.55   # lowered caption band: clears the 3-line readout above
                   # and the map's top edge (y = 2.5) below

# Geometry-beat schematic: dots glide here, half circles touch mid-line.
GEO_A = np.array([-1.15, -1.1, 0.0])   # start's schematic seat
GEO_B = np.array([1.15, -1.1, 0.0])    # goal's schematic seat
GEO_R = float(np.linalg.norm(GEO_B - GEO_A))   # 2.3 — big circle radius

# BEATS (cumulative; draft-verified against frames):
#   0.0  title card "two waves, half the work?"
#   4.5  setup: map, start/goal dots + labels, readout=6,829 last time
#   8.4  recap part 1: blind flood replay, cost lands, "can we do better?"
#  14.4  new idea: red ripple out of the goal
#  17.1  geometry: dots glide out, radius r, big circle work≈r²
#  24.3  split: two half circles, ¼ r² each, note ¼+¼ = half
#  29.0  back to streets: waves run (first bands slow, then cruise)
#  36.9  meet: yellow flash near the river
#  39.1  payoff: route + corner-count comparison + 39% note
#  45.3  end card; ends ~52.5
class BidirectionalDijkstraScene(BrandShortScene):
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
        self.title_card("two waves,\nhalf the work?",
                        "pathfinding 3/4: dijkstra from both ends",
                        hold=1.4)
        self.add_watermark()

        # ---- 2. SETUP — same map, same trip as parts 1 and 2 ---------------
        city = network_lines(SEGS, POS, LINE, stroke_width=1.0)
        self.play(Create(city, lag_ratio=0), run_time=1.4)

        start_dot = Dot(POS[START], radius=0.10, color=BLUE)
        goal_dot = Dot(POS[GOAL], radius=0.10, color=RED)
        s_lbl = annotation("start", font_size=22, color=INK)
        s_lbl.next_to(start_dot, DOWN, buff=0.15)
        g_lbl = annotation("goal", font_size=22, color=INK)
        g_lbl.next_to(goal_dot, UP, buff=0.15)

        stage, limit = self.stage_label("bidirectional", "meet in the middle")
        self.rd = self.readout(f"last time alone:\n{DIJ.expanded:,} corners")
        self.cap = self.caption("same map, same trip\nas parts one and two")
        self.play(FadeIn(start_dot, scale=0.5), FadeIn(goal_dot, scale=0.5),
                  FadeIn(s_lbl, shift=UP * 0.15), FadeIn(g_lbl, shift=DOWN * 0.15),
                  FadeIn(stage), FadeIn(limit), FadeIn(self.rd),
                  FadeIn(self.cap, shift=UP * 0.15), run_time=0.9)
        self.wait(1.2)

        # ---- 3. RECAP part 1 — one blind wave, and what it cost ------------
        self.play(*self.recap("part one: one blind\nwave from the start"),
                  FadeOut(s_lbl, shift=DOWN * 0.2),
                  FadeOut(g_lbl, shift=UP * 0.2), run_time=0.7)
        self.wait(0.4)

        flood = VGroup()
        for band in cost_bands(DIJ.settled, RECAP_BANDS):
            edges = [(p, n) for n, p, _, _ in band if p is not None]
            if not edges:
                continue
            wave = network_lines(edges, POS, BLUE, stroke_width=1.6,
                                 opacity=0.55)
            flood.add(wave)
            self.play(FadeIn(wave), run_time=RECAP_TIME)
        self.add(start_dot, goal_dot)
        self.wait(0.6)

        self.play(*self.recap(f"{DIJ.expanded:,} corners checked.\n"
                              "can we do better?"), run_time=0.7)
        self.wait(1.8)

        # ---- 4. THE NEW IDEA — a second wave, out of the goal --------------
        ripple = Circle(radius=0.18, color=RED, stroke_width=3)
        ripple.move_to(POS[GOAL]).set_fill(opacity=0).set_stroke(opacity=0.9)
        self.play(*self.recap("new idea: run a second\nwave from the goal"),
                  FadeOut(flood), run_time=0.9)
        self.play(ripple.animate.scale(5.0).set_stroke(opacity=0.0),
                  run_time=1.1, rate_func=rate_functions.ease_out_cubic)
        self.remove(ripple)
        self.wait(1.0)

        # ---- 5. MECHANISM — a wave is a disc; cost is area ~ radius² -------
        self.play(*self.recap("why is that faster?\na little geometry"),
                  city.animate.set_stroke(opacity=GHOST_OPACITY),
                  start_dot.animate.move_to(GEO_A),
                  goal_dot.animate.move_to(GEO_B),
                  run_time=1.1)

        rline = Line(GEO_A, GEO_B, color=INK, stroke_width=2.5)
        rlabel = annotation("r", font_size=26, color=INK)
        rlabel.next_to(rline, UP, buff=0.18)
        self.play(Create(rline), FadeIn(rlabel, shift=UP * 0.15),
                  run_time=0.7)
        self.wait(0.4)

        self.play(*self.recap("one wave must grow\nthe whole distance r"),
                  run_time=0.7)
        big = Circle(radius=GEO_R, color=BLUE, stroke_width=3,
                     fill_color=BLUE, fill_opacity=0.18).move_to(GEO_A)
        big_lbl = annotation("work ≈ r²", font_size=24, color=BLUE)
        big_lbl.next_to(big, DOWN, buff=0.3)
        self.play(GrowFromCenter(big),
                  rate_func=rate_functions.ease_out_cubic, run_time=1.2)
        self.play(FadeIn(big_lbl, shift=UP * 0.15), run_time=0.6)
        self.wait(1.9)

        self.play(*self.recap("two waves each grow\nonly half as far"),
                  run_time=0.7)
        half_s = Circle(radius=GEO_R / 2, color=BLUE, stroke_width=3,
                        fill_color=BLUE, fill_opacity=0.18).move_to(GEO_A)
        half_g = Circle(radius=GEO_R / 2, color=RED, stroke_width=3,
                        fill_color=RED, fill_opacity=0.14).move_to(GEO_B)
        l_s = annotation("¼ r²", font_size=24, color=BLUE)
        l_s.next_to(half_s, DOWN, buff=0.3)
        l_g = annotation("¼ r²", font_size=24, color=RED)
        l_g.next_to(half_g, DOWN, buff=0.3)
        self.play(ReplacementTransform(big, half_s),
                  GrowFromCenter(half_g),
                  FadeOut(rlabel),   # its spot becomes the touch point
                  rate_func=rate_functions.ease_out_cubic, run_time=1.2)
        self.play(FadeOut(big_lbl), FadeIn(l_s, shift=UP * 0.15),
                  FadeIn(l_g, shift=UP * 0.15), run_time=0.6)
        self.wait(1.2)

        note = self.note("¼ + ¼ = half the work", self.cap)
        self.play(FadeIn(note, shift=UP * 0.15), run_time=0.6)
        self.wait(2.4)

        # Return: schematic retires, dots glide home, map comes back.
        self.play(*self.recap("same idea on the\nreal streets. go."),
                  FadeOut(VGroup(half_s, half_g, l_s, l_g, rline, note)),
                  city.animate.set_stroke(opacity=1.0),
                  start_dot.animate.move_to(POS[START]),
                  goal_dot.animate.move_to(POS[GOAL]),
                  run_time=1.1)
        self.wait(0.8)

        # ---- 6. THE RUN — two waves, same speed, one from each end ---------
        explored = 0
        for i, band in enumerate(cost_bands(RESULT.settled, N_WAVES)):
            fwd = [(p, n) for n, p, d, _ in band if p is not None and d == "f"]
            bwd = [(p, n) for n, p, d, _ in band if p is not None and d == "b"]
            explored += len(band)
            anims = []
            if fwd:
                anims.append(FadeIn(network_lines(fwd, POS, BLUE,
                                                  stroke_width=1.8)))
            if bwd:
                anims.append(FadeIn(network_lines(
                    bwd, POS, RED, stroke_width=1.8, opacity=BACK_OPACITY)))
            if not anims:
                continue
            if i % 4 == 0 or i == N_WAVES - 1:
                anims.extend(self.rereadout(
                    f"explored: {explored:,}\nalone: {DIJ.expanded:,}"))
            rt = 0.7 if i == 0 else 0.5 if i == 1 else WAVE_TIME
            self.play(*anims, run_time=rt)
        self.add(start_dot, goal_dot)

        # ---- 7. MEET — the one yellow accent of the video ------------------
        meet_dot = Dot(POS[MEET], radius=0.11, color=YELLOW)
        self.play(FadeIn(meet_dot),
                  Flash(meet_dot, color=YELLOW, flash_radius=0.4),
                  *self.recap("the waves meet here,\nnear the river"),
                  run_time=1.0)
        self.wait(1.5)

        # ---- 8. PAYOFF — the measured corner counts, side by side ----------
        route = path_line(RESULT.path, POS, RED, stroke_width=6)
        self.play(Create(route), run_time=1.8)
        self.add(start_dot, goal_dot, meet_dot)
        self.play(*self.recap(f"{RESULT.expanded:,} corners,\n"
                              f"not {DIJ.expanded:,}"),
                  *self.rereadout(
                      f"both ends: {RESULT.expanded:,}\n"
                      f"alone: {DIJ.expanded:,}\n"
                      f"route: {RESULT.cost / 1000:.1f} km"),
                  run_time=0.9)
        note2 = self.note(
            f"{1 - RESULT.expanded / DIJ.expanded:.0%} less work", self.cap)
        self.play(FadeIn(note2, shift=UP * 0.15), run_time=0.6)
        self.wait(3.2)

        self.end_card("two small waves\nbeat one big one.",
                      kicker="next: both tricks at once", hold=4.5)
