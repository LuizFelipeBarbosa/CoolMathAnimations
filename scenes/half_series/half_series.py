"""half_series — why 1/2 + 1/4 + 1/8 + … adds up to exactly 1.

Fill a square of area 1 with pieces that each take half of what's left.
The mechanism carried on screen the whole way: a dashed outline marks the
empty region, and after every piece it shrinks to exactly the size of the
piece just placed — so the leftover halves forever and the pieces tile the
whole square.

Render:  tools/render.sh half_series
Check:   uv run python tools/frames.py half_series
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from fractions import Fraction

from manim import (DOWN, LEFT, UP, Create, DashedVMobject, FadeIn, FadeOut,
                   Flash, GrowFromEdge, Rectangle, Square, Transform)

from lib.base import SHORT_ART_CENTER_Y, BrandShortScene, use_portrait
from lib.brand import BLUE, INK, PAPER, RED, YELLOW, annotation

use_portrait()   # MUST run at import time, before the class body

# BEATS (cumulative; estimates until draft-verified):
#   0.0  title card
#   4.4  setup: red square = area 1, labeled, held
#   9.6  step 1: take half — slow; dashed outline marks what's left
#  17.6  rule + steps 2-8: accelerating fill, outline shrinking
#  29.0  payoff: gap = last piece, yellow flash
#  36.0  recap: totals → 1
#  40.5  end card; ends ~47

SIDE = 5.6        # square side in scene units (area stands for 1)
N_PIECES = 8      # after 8 pieces the gap is 1/256 of the square
N_LABELED = 4     # pieces still big enough to carry a fraction label
LABEL_SIZES = [40, 32, 26, 20]
N_DASHES = 36     # fixed count so the outline Transforms cleanly


def _carve():
    """Alternate vertical/horizontal halvings of the remaining rectangle.
    Returns ([(cx, cy, w, h)] per piece, [(cx, cy, w, h)] remaining after
    each piece)."""
    x = -SIDE / 2                      # left edge of what's left
    y = SHORT_ART_CENTER_Y - SIDE / 2  # bottom edge of what's left
    w, h = SIDE, SIDE
    pieces, rems = [], []
    for n in range(1, N_PIECES + 1):
        if n % 2 == 1:                 # take the LEFT half
            pieces.append((x + w / 4, y + h / 2, w / 2, h))
            x, w = x + w / 2, w / 2
        else:                          # take the TOP half
            pieces.append((x + w / 2, y + 3 * h / 4, w, h / 2))
            h = h / 2
        rems.append((x + w / 2, y + h / 2, w, h))
    return pieces, rems


PIECES, REMS = _carve()


def _outline(rect):
    """Dashed ink outline marking the still-empty region."""
    cx, cy, w, h = rect
    r = Rectangle(width=w, height=h, stroke_color=INK, stroke_width=3.5)
    r.move_to([cx, cy, 0])
    return DashedVMobject(r, num_dashes=N_DASHES)


def _piece(rect):
    cx, cy, w, h = rect
    r = Rectangle(width=w, height=h, fill_color=BLUE, fill_opacity=1.0,
                  stroke_color=PAPER, stroke_width=2)
    r.move_to([cx, cy, 0])
    return r


class HalfSeriesScene(BrandShortScene):
    def construct(self):
        # 1. HOOK
        self.title_card("add forever,\nget exactly 1?", "1/2 + 1/4 + 1/8 + …")
        self.add_watermark()

        # 2. SETUP — the red square is the anchor: an area of exactly 1.
        stage, lim = self.stage_label("filling a square", limit="1")
        self.play(FadeIn(stage), FadeIn(lim), run_time=0.6)
        square = Square(side_length=SIDE, color=RED, stroke_width=7)
        square.move_to([0, SHORT_ART_CENTER_Y, 0])
        self.play(Create(square), run_time=1.4)
        one = annotation("area = 1", font_size=32, color=RED)
        one.move_to(square.get_center())
        cap = self.caption("this square is our\nwhole world: area 1")
        self.play(FadeIn(one, shift=UP * 0.2), FadeIn(cap), run_time=0.8)
        self.wait(2.4)

        # 3a. STEP ONE — slow and complete: take half, see what's left.
        cap2 = self.caption("step one:\ntake half of it")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        total = Fraction(1, 2)
        first = _piece(PIECES[0])
        # 'area = 1' hands over to the readout as the piece covers it.
        self.play(GrowFromEdge(first, LEFT), FadeOut(one, shift=UP * 0.3),
                  run_time=1.8)
        lab = annotation("1/2", font_size=LABEL_SIZES[0], color=PAPER)
        lab.move_to(first.get_center())
        read = self.readout("pieces  1\ntotal   1/2\nempty   1/2")
        self.play(FadeIn(lab), FadeIn(read), run_time=0.7)
        self.wait(1.4)
        outline = _outline(REMS[0])
        cap2 = self.caption("the other half\nis still empty")
        self.play(Create(outline), FadeOut(cap), FadeIn(cap2), run_time=1.0)
        cap = cap2
        self.wait(1.8)

        # 3b. THE RULE + steps 2-8 — accelerating; the dashed outline is
        #     the mechanism: it shrinks to the size of the piece just laid.
        cap2 = self.caption("every new piece takes\nhalf of what's left")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(0.7)

        run_times = [1.4, 1.1, 0.9, 0.7, 0.6, 0.5, 0.5]
        waits = [0.8, 0.6, 0.45, 0.35, 0.3, 0.3, 0.7]
        for i in range(1, N_PIECES):
            n = i + 1
            total += Fraction(1, 2 ** n)
            rect = _piece(PIECES[i])
            anims = [FadeIn(rect), Transform(outline, _outline(REMS[i]))]
            if i < N_LABELED:
                plab = annotation(f"1/{2 ** n}", font_size=LABEL_SIZES[i],
                                  color=PAPER)
                plab.move_to(rect.get_center())
                anims.append(FadeIn(plab))
            new_read = self.readout(
                f"pieces  {n}\n"
                f"total   {total.numerator}/{total.denominator}\n"
                f"empty   1/{2 ** n}")
            anims += [FadeOut(read), FadeIn(new_read)]
            read = new_read
            self.play(*anims, run_time=run_times[i - 1])
            self.wait(waits[i - 1])

        # 4. PAYOFF — the empty gap IS the last piece's size, and it
        #    halves forever. The outline becomes the one yellow accent.
        cap2 = self.caption("look at the gap —\nsame size as the last piece")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(0.8)
        gx, gy, gw, gh = REMS[-1]
        gap = Rectangle(width=gw, height=gh, fill_color=YELLOW,
                        fill_opacity=1.0, stroke_width=0)
        gap.move_to([gx, gy, 0])
        self.play(Transform(outline, gap), run_time=0.9)
        self.play(Flash(gap.get_center(), color=YELLOW, flash_radius=0.6),
                  run_time=0.8)
        self.wait(1.0)
        note = self.note("the gap halves forever", cap)
        self.play(FadeIn(note), run_time=0.5)
        self.wait(2.4)

        # 5. RECAP — the totals land, then the end card.
        cap2 = self.caption("so the pieces fill\nthe whole square")
        end_read = self.readout("pieces  → ∞\ntotal   → 1\nempty   → 0")
        self.play(FadeOut(cap), FadeIn(cap2), FadeOut(note),
                  FadeOut(read), FadeIn(end_read), run_time=0.8)
        self.wait(3.0)

        self.end_card("1/2 + 1/4 + 1/8 + …\nadds up to exactly 1",
                      kicker="nothing is left over", hold=3.0)
