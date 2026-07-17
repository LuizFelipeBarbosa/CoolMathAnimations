"""odd_squares — why do the first n odd numbers always add up to a
perfect square?

One growing square, built out of unit tiles, is the anchor for the whole
video. Starting from a single 1x1 tile, each step wraps an L-shaped layer
of tiles around it — a top row the width of the NEW side, plus a column
down the side to close the corner. That L always takes an odd number of
tiles (3, then 5, then 7, ...) because the new top row (length s) plus the
new side column (length s-1) is exactly 2s-1 — the mechanism beat (step 1)
draws this out explicitly, in two sub-moves, instead of just stating the
total. The payoff pulls back to a row of four built squares (1x1..4x4)
next to the general rule.

Render:  tools/render.sh odd_squares
Check:   uv run python tools/frames.py odd_squares --beats --guides

BEATS (self.beat() labels; see scenes/odd_squares/odd_squares.beats.md for full sheet):
  hook    title card: "add up odd numbers -- why a square?"
  setup   one unit tile = "square number"; readout sum: 1
  step1   MECHANISM: +3 tiles (2-wide top row, then 1 side tile) -> 2x2, sum 4
  step2   +5 tiles -> 3x3, sum 9
  step3   +7 tiles -> 4x4, sum 16
  payoff  row of four squares (1,4,9,16) + general "n odds -> n x n" (yellow)
  recap   quick re-indicate of the row, then end card
  end     end_card
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from manim import (DOWN, LEFT, Circumscribe, Create, FadeIn, FadeOut,
                   Indicate, LaggedStart, Square, VGroup, rate_functions)

from lib.base import SHORT_ART_CENTER_Y, BrandShortScene, use_portrait
from lib.brand import BLUE, INK, PAPER, RED, YELLOW, annotation

use_portrait()   # MUST run at import time, before the class body

# ---- Tile geometry -----------------------------------------------------
TILE = 0.95          # visual size of one unit tile
GAP = 0.10            # grout gap between adjacent tile centers
STEP = TILE + GAP     # center-to-center spacing

# grid_pos() below re-centers the WHOLE square every time its side grows by
# one (so it always sits on SHORT_ART_CENTER_Y) -- this is provably a fixed
# half-STEP translate for every tile already on screen (the center-offset
# term (side-1)/2 increases by exactly 0.5 per layer, for every col/row), so
# existing tiles are re-centered with this one constant shift, applied in
# the same play() as the new layer's FadeIn -- never recomputed per tile.
RECENTER_SHIFT = LEFT * (STEP / 2) + DOWN * (STEP / 2)

# ---- Mini row geometry (payoff) -----------------------------------------
MINI = 0.45            # unit-tile size in the pulled-back row of 4
ROW_GAP = 0.3
ROW_BASELINE_Y = -3.2  # bottom edge all four mini squares share


def grid_pos(col, row, side):
    """Centered position of grid cell (col, row) when the square has the
    given side length -- growing the square by one layer is exactly a
    uniform half-STEP shift of everything already placed (verified: the
    center-offset term (side-1)/2 increases by 0.5 every layer)."""
    x = (col - (side - 1) / 2) * STEP
    y = SHORT_ART_CENTER_Y + (row - (side - 1) / 2) * STEP
    return [x, y, 0]


def make_tile(col, row, side, color=BLUE):
    t = Square(side_length=TILE, fill_color=color, fill_opacity=1.0,
               stroke_color=PAPER, stroke_width=3)
    t.move_to(grid_pos(col, row, side))
    return t


def make_l_layer(side, color=RED):
    """The new tiles that wrap a square of side (side-1) up to `side`:
    a full top row (length `side`) plus a side column (length side-1,
    excluding the corner tile the top row already covers)."""
    top_row = [make_tile(c, side - 1, side, color) for c in range(side)]
    side_col = [make_tile(side - 1, r, side, color) for r in range(side - 1)]
    return VGroup(*top_row), VGroup(*side_col)


class OddSquaresScene(BrandShortScene):
    def construct(self):
        # 1. HOOK
        self.beat("hook")
        self.title_card("add up odd numbers --\n1, 3, 5, 7...\nwhy a square?",
                        "no calculator. just tiles.")
        self.add_watermark()

        # 2. SETUP -- one lone tile is the anchor for the whole video.
        self.beat("setup")
        stage, _ = self.stage_label("building a square")
        tile1 = make_tile(0, 0, 1, color=BLUE)
        square = VGroup(tile1)   # the anchor: grows tile-by-tile, survives
        cap = self.caption("start with\none tile.")
        self.play(FadeIn(stage), run_time=0.5)
        self.play(Create(tile1), FadeIn(cap), run_time=1.1)
        self.wait(1.8)

        sq_label = annotation("square number", font_size=20, color=RED)
        sq_label.next_to(square, DOWN, buff=0.4)
        cap2 = self.caption("that's a\nsquare number.")
        self.play(FadeOut(cap), FadeIn(cap2), FadeIn(sq_label, shift=DOWN * 0.15),
                  run_time=0.7)
        cap = cap2
        read = self.readout("sum: 1")
        self.play(FadeIn(read), run_time=0.5)
        self.wait(2.0)

        # 3a. STEP ONE -- slow, complete: the MECHANISM. Two sub-moves:
        #     a two-wide top row, THEN one tile down the side to close it.
        self.beat("step1")
        cap2 = self.caption("wrap an L:\ntop row of 2.")
        self.play(FadeOut(cap), FadeOut(sq_label), FadeIn(cap2), run_time=0.6)
        cap = cap2
        top_row, side_col = make_l_layer(2, color=RED)
        self.play(square.animate.shift(RECENTER_SHIFT),
                  LaggedStart(*[FadeIn(t, shift=DOWN * 0.2) for t in top_row],
                              lag_ratio=0.25), run_time=1.3)
        self.wait(1.8)

        cap2 = self.caption("+1 tile = 3\ntotal: 2x2 square.")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.5)
        cap = cap2
        self.play(FadeIn(side_col[0], shift=DOWN * 0.2), run_time=0.9)
        self.wait(1.6)

        # both new pieces settle to the square's color -- one L, one move.
        new_l = VGroup(top_row, side_col)
        square.add(new_l)
        self.play(new_l.animate.set_fill(BLUE), run_time=0.7)
        new_read = self.readout("sum: 1+3 = 4\nside: 1 → 2")
        self.play(FadeOut(read), FadeIn(new_read), run_time=0.6)
        read = new_read
        self.wait(2.2)

        # 3b. STEP TWO -- medium speed, same move one size up.
        self.beat("step2")
        cap2 = self.caption("same move again:\n+5 tiles.")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.5)
        cap = cap2
        top_row2, side_col2 = make_l_layer(3, color=RED)
        l2 = VGroup(top_row2, side_col2)
        self.play(square.animate.shift(RECENTER_SHIFT),
                  LaggedStart(*[FadeIn(t, shift=DOWN * 0.15) for t in l2],
                              lag_ratio=0.06), run_time=1.0)
        square.add(l2)
        self.play(l2.animate.set_fill(BLUE), run_time=0.5)
        new_read = self.readout("sum: 1+3+5 = 9\nside: 2 → 3")
        self.play(FadeOut(read), FadeIn(new_read), run_time=0.5)
        read = new_read
        self.wait(1.6)

        # 3c. STEP THREE -- accelerate: one quick fused move.
        self.beat("step3")
        cap2 = self.caption("again: +7 tiles\n→ 4x4.")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.4)
        cap = cap2
        top_row3, side_col3 = make_l_layer(4, color=RED)
        l3 = VGroup(top_row3, side_col3)
        self.play(square.animate.shift(RECENTER_SHIFT), FadeIn(l3),
                  run_time=0.6)
        square.add(l3)
        self.play(l3.animate.set_fill(BLUE), run_time=0.4)
        new_read = self.readout("sum: 1+3+5+7 = 16\nside: 3 → 4")
        self.play(FadeOut(read), FadeIn(new_read), run_time=0.5)
        read = new_read
        self.wait(1.5)

        # 4. PAYOFF -- pull back: the 4x4 square (still the SAME anchor
        #    mobject) shrinks into the rightmost slot of a row of four
        #    built squares; two smaller solid squares fade in beside it.
        self.beat("payoff")
        cap2 = self.caption("each odd number\n= one more layer.")
        self.play(FadeOut(cap), FadeOut(read), FadeIn(cap2), run_time=0.6)
        cap = cap2

        counts = [1, 4, 9, 16]
        widths = [k * MINI for k in (1, 2, 3, 4)]
        total_w = sum(widths) + ROW_GAP * (len(widths) - 1)
        xs = []
        x = -total_w / 2
        for w in widths:
            xs.append(x + w / 2)
            x += w + ROW_GAP

        mini1 = Square(side_length=widths[0], fill_color=BLUE,
                       fill_opacity=1.0, stroke_color=PAPER, stroke_width=3)
        mini1.move_to([xs[0], ROW_BASELINE_Y + widths[0] / 2, 0])
        mini2 = Square(side_length=widths[1], fill_color=BLUE,
                       fill_opacity=1.0, stroke_color=PAPER, stroke_width=3)
        mini2.move_to([xs[1], ROW_BASELINE_Y + widths[1] / 2, 0])
        mini3 = Square(side_length=widths[2], fill_color=BLUE,
                       fill_opacity=1.0, stroke_color=PAPER, stroke_width=3)
        mini3.move_to([xs[2], ROW_BASELINE_Y + widths[2] / 2, 0])
        minis = [mini1, mini2, mini3]

        scale_factor = widths[3] / square.width
        target_pos = [xs[3], ROW_BASELINE_Y + widths[3] / 2, 0]

        labels = VGroup(*[
            annotation(str(n), font_size=18, color=INK).move_to(
                [cx, ROW_BASELINE_Y - 0.35, 0])
            for n, cx in zip(counts, xs)
        ])

        self.play(
            square.animate.scale(scale_factor, about_point=square.get_center())
                  .move_to(target_pos),
            LaggedStart(*[FadeIn(m, shift=DOWN * 0.2) for m in minis],
                        lag_ratio=0.2),
            run_time=1.4, rate_func=rate_functions.ease_out_cubic)
        self.play(FadeIn(labels), run_time=0.6)
        self.wait(1.3)

        cap2 = self.caption("n odd numbers\n= an n-by-n square.")
        general = annotation("n odd numbers\n→ n × n square", font_size=24,
                             color=INK)
        general.move_to([0, SHORT_ART_CENTER_Y + 2.6, 0])
        self.play(FadeOut(cap), FadeIn(cap2), FadeIn(general, shift=DOWN * 0.2),
                  run_time=0.7)
        cap = cap2
        self.wait(1.0)
        self.play(Circumscribe(general, color=YELLOW, stroke_width=3,
                               time_width=0.6), run_time=1.0)
        self.wait(1.8)

        # 5. RECAP -- quick re-indicate of the row, then the end card.
        self.beat("recap")
        cap2 = self.caption("1, 4, 9, 16...\nodd numbers, wrapped.")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.play(LaggedStart(
            *[Indicate(m, color=RED, scale_factor=1.12)
              for m in (mini1, mini2, mini3, square)],
            lag_ratio=0.2), run_time=1.8)
        self.wait(1.2)

        self.beat("end")
        self.end_card("odd numbers wrap\ninto perfect squares.",
                      kicker="one L-shaped layer at a time", hold=3.2)
