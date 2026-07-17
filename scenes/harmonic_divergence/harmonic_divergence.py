"""harmonic_divergence — why 1 + 1/2 + 1/3 + 1/4 + … diverges even though
its terms shrink to zero.

The concrete anchor is a tower of stacked bars: term 1, term 1/2, then the
classic Oresme grouping — (1/3+1/4), (1/5+...+1/8), (1/9+...+1/16) — each
batch collapsing onto a red block. The mechanism (drawn, with real numbers):
each doubling batch of terms sums to MORE than 1/2, forever, so the running
total never has a ceiling — it just takes an absurd number of terms to show
it (12,367 terms to pass 10, verified below).

Render:  tools/render.sh harmonic_divergence
Check:   uv run python tools/frames.py harmonic_divergence
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from fractions import Fraction

from manim import (DOWN, LEFT, RIGHT, UP, Arrow, DashedLine, DashedVMobject,
                    FadeIn, FadeOut, Flash, GrowFromEdge, LaggedStart, Line,
                    Rectangle, VGroup, Write)

from lib.base import BrandShortScene, use_portrait
from lib.brand import BLUE, INK, PAPER, RED, YELLOW, annotation

use_portrait()   # MUST run at import time, before the class body

# BEATS (cumulative; estimates until draft-verified):
#   0.0  title card
#   4.4  setup: term 1 + term 1/2 stack, labeled, running total shown
#  11.5  step 1 (slow, mechanism): group 1/3+1/4 -> red block, > 1/2 ruler
#  20.0  step 2: group 1/5..1/8 -> red block, still > 1/2 (faster)
#  25.0  step 3: group 1/9..1/16 -> red block, still > 1/2 (fastest)
#  29.0  "...forever" arrow: every batch adds another half
#  33.0  payoff: limit ? -> infinity, passes any line, 12,367 terms to pass 10
#  45.0  recap: infinitely many halves = no ceiling
#  49.5  end card; ends ~55

# ---- Verified math (fractions.Fraction, exact) -----------------------------
V1 = Fraction(1, 1)                                   # term 1
V2 = Fraction(1, 2)                                   # term 1/2
V_G1 = sum(Fraction(1, n) for n in range(3, 5))       # 1/3 + 1/4
V_G2 = sum(Fraction(1, n) for n in range(5, 9))       # 1/5 .. 1/8
V_G3 = sum(Fraction(1, n) for n in range(9, 17))      # 1/9 .. 1/16
assert V_G1 > Fraction(1, 2) and V_G2 > Fraction(1, 2) and V_G3 > Fraction(1, 2)
CUM = [V1, V1 + V2, V1 + V2 + V_G1, V1 + V2 + V_G1 + V_G2,
       V1 + V2 + V_G1 + V_G2 + V_G3]
# H_12367 ~ 10.00004, H_12366 ~ 9.99996 (verified with a throwaway script) --
# so it takes exactly 12,367 terms for the running total to pass 10.
TERMS_TO_PASS_10 = "12,367"

# ---- Layout constants -------------------------------------------------------
SCALE = 1.35        # scene units per unit of value
BASE_Y = -4.3        # baseline of the tower
TOWER_X = -0.9
BAR_W = 1.9

HEIGHTS = [float(v) * SCALE for v in [V1, V2, V_G1, V_G2, V_G3]]
TOPS = []
_y = BASE_Y
for h in HEIGHTS:
    TOPS.append((_y, _y + h))
    _y += h
TOP_AFTER_G3 = _y


def _bar(y_bottom, height, color, label=None, label_font=24):
    r = Rectangle(width=BAR_W, height=height, fill_color=color,
                   fill_opacity=1.0, stroke_color=PAPER, stroke_width=2)
    r.move_to([TOWER_X, y_bottom + height / 2, 0])
    if label is None:
        return r, None
    lab = annotation(label, font_size=label_font, color=PAPER)
    lab.move_to(r.get_center())
    return r, lab


def _bracket(x_left, x_right, y, tick=0.15):
    top = Line([x_left, y, 0], [x_right, y, 0], color=INK, stroke_width=2.5)
    lt = Line([x_left, y, 0], [x_left, y - tick, 0], color=INK,
              stroke_width=2.5)
    rt = Line([x_right, y, 0], [x_right, y - tick, 0], color=INK,
              stroke_width=2.5)
    return VGroup(top, lt, rt)


class HarmonicDivergenceScene(BrandShortScene):
    def construct(self):
        # 1. HOOK
        self.title_card("shrink to zero,\nstill blow up?",
                         "1 + 1/2 + 1/3 + 1/4 + …", hold=1.6)
        self.add_watermark()

        # 2. SETUP — the tower is the anchor: term 1, then term 1/2, stacked.
        stage, lim = self.stage_label("running total", limit="?")
        self.play(FadeIn(stage), FadeIn(lim), run_time=0.6)

        cap = self.caption("each term shrinks\ntoward zero")
        self.play(FadeIn(cap), run_time=0.5)

        b1, l1 = _bar(TOPS[0][0], HEIGHTS[0], BLUE, "1", 28)
        self.play(GrowFromEdge(b1, DOWN), run_time=1.2)
        self.play(FadeIn(l1, shift=UP * 0.15), run_time=0.5)
        read = self.readout("terms   1\nsum     1.000")
        self.play(FadeIn(read), run_time=0.5)
        self.wait(1.0)

        b2, l2 = _bar(TOPS[1][0], HEIGHTS[1], BLUE, "1/2", 22)
        self.play(GrowFromEdge(b2, DOWN), run_time=1.0)
        self.play(FadeIn(l2, shift=UP * 0.15), run_time=0.4)
        new_read = self.readout("terms   2\nsum     1.500")
        self.play(FadeOut(read), FadeIn(new_read), run_time=0.5)
        read = new_read
        self.wait(2.0)

        # 3a. STEP 1 (slow, THE mechanism) — group 1/3 + 1/4.
        cap2 = self.caption("next: group\n1/3 and 1/4")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2

        STAGE_BAR_W = 0.85
        stage_x0, stage_x1 = 1.35, 2.3
        stage_y = -1.2
        h3a, h3b = (1 / 3) * SCALE, (1 / 4) * SCALE
        t3a, tl3a = _bar(stage_y, h3a, BLUE, "1/3", 15)
        t3a.stretch_to_fit_width(STAGE_BAR_W)
        t3a.move_to([stage_x0, stage_y + h3a / 2, 0])
        tl3a.move_to(t3a.get_center())
        t3b, tl3b = _bar(stage_y, h3b, BLUE, "1/4", 14)
        t3b.stretch_to_fit_width(STAGE_BAR_W)
        t3b.move_to([stage_x1, stage_y + h3b / 2, 0])
        tl3b.move_to(t3b.get_center())
        self.play(LaggedStart(GrowFromEdge(t3a, DOWN), GrowFromEdge(t3b, DOWN),
                               lag_ratio=0.35), run_time=1.2)
        self.play(FadeIn(tl3a), FadeIn(tl3b), run_time=0.4)
        self.wait(0.6)

        bracket = _bracket(stage_x0 - STAGE_BAR_W / 2, stage_x1 + STAGE_BAR_W / 2,
                            max(stage_y + h3a, stage_y + h3b) + 0.35)
        self.play(Write(bracket), run_time=0.6)

        # A static "this tall = 1/2" reference, introduced once, left on
        # screen through steps 2-3 so every red block can be eyeballed
        # against it without any further redraw.
        ruler_x = 1.95
        ruler_y0 = -3.6
        ruler_h = 0.5 * SCALE
        ruler = Rectangle(width=0.45, height=ruler_h, stroke_color=RED,
                           stroke_width=3, fill_opacity=0)
        ruler = DashedVMobject(ruler, num_dashes=16)
        ruler.move_to([ruler_x, ruler_y0 + ruler_h / 2, 0])
        ruler_lab = annotation("= 1/2", font_size=16, color=RED)
        ruler_lab.next_to(ruler, RIGHT, buff=0.12)
        cap2 = self.caption("together, that's\nmore than a half")
        self.play(FadeOut(cap), FadeIn(cap2), FadeIn(ruler), FadeIn(ruler_lab),
                   run_time=0.8)
        cap = cap2
        note = self.note("1/3 + 1/4 > 1/2", cap)
        self.play(FadeIn(note), run_time=0.4)
        self.wait(1.1)

        block1, lab1 = _bar(TOPS[2][0], HEIGHTS[2], RED, "1/3+1/4", 16)
        staging1 = VGroup(t3a, tl3a, t3b, tl3b, bracket)
        self.play(FadeOut(staging1, shift=UP * 0.2),
                   FadeIn(block1, shift=DOWN * 0.2), FadeOut(note),
                   run_time=1.1)
        self.play(FadeIn(lab1), run_time=0.4)
        new_read = self.readout(f"terms   4\nsum     {float(CUM[2]):.3f}")
        self.play(FadeOut(read), FadeIn(new_read), run_time=0.5)
        read = new_read
        self.wait(1.6)

        # 3b. STEP 2 — group 1/5..1/8, faster: no staging bars this time.
        cap2 = self.caption("next four terms:\n1/5 through 1/8")
        tag2 = annotation("4 terms", font_size=18, color=INK)
        tag2.move_to([TOWER_X, TOPS[3][0] + HEIGHTS[3] / 2, 0])
        self.play(FadeOut(cap), FadeIn(cap2), FadeIn(tag2), run_time=0.6)
        cap = cap2
        self.wait(0.6)

        block2, lab2 = _bar(TOPS[3][0], HEIGHTS[3], RED, "1/5..1/8", 14)
        self.play(FadeOut(tag2), FadeIn(block2, shift=DOWN * 0.15),
                   FadeIn(lab2), run_time=0.7)
        new_read = self.readout(f"terms   8\nsum     {float(CUM[3]):.3f}")
        cap2 = self.caption("still more\nthan a half")
        self.play(FadeOut(cap), FadeIn(cap2), FadeOut(read), FadeIn(new_read),
                   run_time=0.6)
        cap, read = cap2, new_read
        self.wait(1.0)

        # 3c. STEP 3 — group 1/9..1/16, fastest.
        cap2 = self.caption("next eight terms:\nsame story")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.5)
        cap = cap2
        block3, lab3 = _bar(TOPS[4][0], HEIGHTS[4], RED, "8 terms", 14)
        new_read = self.readout(f"terms   16\nsum     {float(CUM[4]):.3f}")
        self.play(FadeIn(block3, shift=DOWN * 0.15), FadeIn(lab3),
                   FadeOut(read), FadeIn(new_read), run_time=0.6)
        read = new_read
        self.wait(1.0)

        self.play(FadeOut(ruler), FadeOut(ruler_lab), run_time=0.4)

        # 3d. "...forever" — every batch adds another half, without end.
        cap2 = self.caption("and this keeps\nhappening forever")
        arrow = Arrow(start=[TOWER_X, TOP_AFTER_G3, 0],
                      end=[TOWER_X, TOP_AFTER_G3 + 0.9, 0],
                      color=INK, stroke_width=4, buff=0)
        self.play(FadeOut(cap), FadeIn(cap2), GrowFromEdge(arrow, DOWN),
                   run_time=0.9)
        cap = cap2
        self.wait(1.6)

        # 4. PAYOFF — the question mark resolves: infinitely many halves
        #    means the total passes ANY line you draw.
        new_lim = annotation("→ ∞", font_size=24, color=RED)
        new_lim.next_to(stage, DOWN, buff=0.25).align_to(stage, LEFT)
        cap2 = self.caption("so the total passes\nANY number you pick")
        target_y = 2.4
        target_line = DashedLine([TOWER_X - 1.3, target_y, 0],
                                  [TOWER_X + 2.0, target_y, 0],
                                  color=RED, stroke_width=3.5)
        target_lab = annotation("any line\nyou draw", font_size=18, color=RED)
        target_lab.next_to(target_line, RIGHT, buff=0.2)
        self.play(FadeOut(lim), FadeIn(new_lim), FadeOut(cap), FadeIn(cap2),
                   FadeIn(target_line), FadeIn(target_lab), run_time=0.9)
        cap, lim = cap2, new_lim
        self.wait(1.1)

        leap_bottom = TOP_AFTER_G3 + 0.9
        leap_top = 3.0
        leap = Rectangle(width=BAR_W, height=leap_top - leap_bottom,
                          fill_color=RED, fill_opacity=1.0,
                          stroke_color=PAPER, stroke_width=2)
        leap.move_to([TOWER_X, (leap_bottom + leap_top) / 2, 0])
        self.play(FadeOut(arrow), GrowFromEdge(leap, DOWN), run_time=1.2)
        self.play(Flash([TOWER_X, target_y, 0], color=YELLOW,
                         flash_radius=0.6), run_time=0.7)
        new_read = self.readout(f"terms   {TERMS_TO_PASS_10}\nsum     > 10")
        self.play(FadeOut(read), FadeIn(new_read), run_time=0.5)
        read = new_read
        cap2 = self.caption(f"{TERMS_TO_PASS_10} terms just\nto pass 10")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(3.2)

        # 5. RECAP
        cap2 = self.caption("shrinking terms...\nstill no ceiling")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.7)
        cap = cap2
        self.wait(4.5)

        self.end_card("1 + 1/2 + 1/3 + …\ndiverges",
                      kicker="terms shrink; the sum never stops",
                      hold=3.0)
