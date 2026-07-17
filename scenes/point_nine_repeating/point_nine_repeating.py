"""point_nine_repeating — why 0.999… exactly equals 1.

One bar stands for the number 1 (red outline, the anchor for the whole
video). A blue fill grows across it as we write more 9s; a dashed ink
outline marks the still-empty gap at the right end. Each new 9 eats nine
tenths of whatever gap remains, so the gap divides by 10 every time —
that shrinking-gap mechanism, not just symbol-pushing, is the payoff:
a gap smaller than every positive number can only be zero.

Render:  tools/render.sh point_nine_repeating
Check:   uv run python tools/frames.py point_nine_repeating

BEATS (cumulative; verified against the draft render + narration timing
table -- see scenes/point_nine_repeating/point_nine_repeating.vo.txt header for the audio side):
#   0.0  title card: "does 0.999… equal to 1?" / "not almost. exactly."
#   5.0  setup: red bar = the number 1, stage label "0.9…" -> "1", held
#   8.9  step 1 (slow): fill grows to 0.9, dashed gap = 0.1, readout
#  16.5  step 2: fill grows to 0.99, gap shrinks to 0.01
#  19.0  step 3 (MECHANISM): fill grows to 0.999, gap -> 0.001, zoom in
#  25.5  step 4: algebra check (x = 0.999…, 10x - x = 9, x = 1)
#  35.8  payoff: gap flashes yellow and vanishes, stage merges "= 1"
#  ~44.5 recap: "0.999… and 1 are the same number", gap = 0
#  ~48.7 end card; ends ~54.9
"""

import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from manim import (DOWN, LEFT, UP, Create, DashedVMobject, FadeIn, FadeOut,
                    Flash, GrowFromEdge, Rectangle, ReplacementTransform,
                    Restore, Transform, VGroup, Write, rate_functions)

from lib.base import (SHORT_ART_CENTER_Y, SHORT_SAFE_LEFT, SHORT_SAFE_TOP,
                       BrandShortScene, use_portrait)
from lib.brand import BLUE, INK, PAPER, RED, YELLOW, annotation, headline

use_portrait()   # MUST run at import time, before the class body

# The bar stands for the number 1. Width/height chosen to sit inside the
# portrait safe zone (x in [-3.6, 3.2]) with room either side.
BAR_W = 6.2
BAR_H = 1.7
BAR_Y = SHORT_ART_CENTER_Y
N_DASHES = 18     # fixed dash count so the gap outline Transforms cleanly

# The three decimal stages we draw concretely: 0.9, 0.99, 0.999.
VALUES = [Fraction(9, 10), Fraction(99, 100), Fraction(999, 1000)]
VALUE_LABELS = ["0.9…", "0.99…", "0.999…"]
GAP_LABELS = ["gap 0.1", "gap 0.01", "gap 0.001"]
VALUE_READOUT_LABELS = ["value 0.9", "value 0.99", "value 0.999"]


def _fill_rect(value):
    """Blue fill from the bar's LEFT edge, width proportional to value."""
    w = max(float(value) * BAR_W, 0.001)
    r = Rectangle(width=w, height=BAR_H, fill_color=BLUE, fill_opacity=1.0,
                  stroke_color=PAPER, stroke_width=2)
    r.move_to([-BAR_W / 2 + w / 2, BAR_Y, 0])
    return r


def _gap_rect(value):
    """Dashed ink outline over the still-empty region at the RIGHT edge."""
    w = max((1 - float(value)) * BAR_W, 0.0004)
    r = Rectangle(width=w, height=BAR_H, stroke_color=INK, stroke_width=3.5)
    r.move_to([BAR_W / 2 - w / 2, BAR_Y, 0])
    return DashedVMobject(r, num_dashes=N_DASHES)


class PointNineRepeatingScene(BrandShortScene):
    def construct(self):
        # 1. HOOK
        self.title_card("does 0.999…\nequal to 1?", "not almost. exactly.")
        self.add_watermark()

        # 2. SETUP — the red bar is the anchor: it stands for exactly 1.
        stage, lim = self.stage_label("0.9…", limit="1")
        self.play(FadeIn(stage), FadeIn(lim), run_time=0.6)
        bar = Rectangle(width=BAR_W, height=BAR_H, stroke_color=RED,
                         stroke_width=7)
        bar.move_to([0, BAR_Y, 0])
        cap = self.caption("this bar is the\nnumber one")
        self.play(Create(bar), FadeIn(cap), run_time=1.3)
        self.wait(2.0)

        # 3a. STEP ONE — slow and complete: fill 0.9, see the gap.
        cap2 = self.caption("point nine — how\nfar is that from 1?")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(0.5)
        fill = _fill_rect(VALUES[0])
        self.play(GrowFromEdge(fill, LEFT), run_time=1.8)
        self.wait(0.6)
        gap = _gap_rect(VALUES[0])
        read = self.readout(f"{VALUE_READOUT_LABELS[0]}\n{GAP_LABELS[0]}")
        self.play(Create(gap), FadeIn(read), run_time=1.0)
        self.wait(1.2)
        cap2 = self.caption("one slice left,\nout of ten")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(1.4)

        # 3b. STEP TWO — medium speed: one more 9, gap shrinks 10x.
        cap2 = self.caption("add another 9 —\nthe gap shrinks by 10x")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.5)
        cap = cap2
        new_stage, _ = self.stage_label(VALUE_LABELS[1])
        new_fill = _fill_rect(VALUES[1])
        new_gap = _gap_rect(VALUES[1])
        new_read = self.readout(
            f"{VALUE_READOUT_LABELS[1]}\n{GAP_LABELS[1]}")
        self.play(Transform(stage, new_stage), Transform(fill, new_fill),
                  Transform(gap, new_gap), FadeOut(read), FadeIn(new_read),
                  run_time=1.1)
        read = new_read
        self.wait(0.9)

        # 3c. STEP THREE — MECHANISM: a third 9, gap -> 0.001, then zoom
        #     in on the (now tiny) gap to show it's still there.
        cap2 = self.caption("every new 9 eats\n9/10 of what's left")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.5)
        cap = cap2
        new_stage, _ = self.stage_label(VALUE_LABELS[2])
        new_fill = _fill_rect(VALUES[2])
        new_gap = _gap_rect(VALUES[2])
        new_read = self.readout(
            f"{VALUE_READOUT_LABELS[2]}\n{GAP_LABELS[2]}")
        self.play(Transform(stage, new_stage), Transform(fill, new_fill),
                  Transform(gap, new_gap), FadeOut(read), FadeIn(new_read),
                  run_time=1.0)
        read = new_read
        self.wait(0.6)

        art = VGroup(bar, fill, gap)
        art.save_state()
        zoom_point = gap.get_center()
        # Keep the HUD (stage label, readout, caption) drawn on top of the
        # zoomed art no matter what z-order .animate leaves them in.
        self.bring_to_front(stage, lim, read, cap)
        self.play(
            art.animate.scale(4, about_point=zoom_point)
            .shift(LEFT * zoom_point[0]),
            run_time=1.2, rate_func=rate_functions.ease_out_cubic)
        self.wait(1.8)
        self.play(Restore(art), run_time=0.9)
        self.wait(0.5)

        # 4. STEP FOUR — the algebra check: a second, independent proof.
        cap2 = self.caption("a second check:\nx = 0.999…")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.5)
        cap = cap2
        self.play(FadeOut(art), FadeOut(read), run_time=0.6)

        line1 = annotation("x = 0.999…", font_size=32, color=INK)
        line2 = annotation("10x = 9.999…", font_size=32, color=INK)
        line3 = annotation("10x − x = 9", font_size=32, color=BLUE)
        line4 = annotation("x = 1", font_size=38, color=RED)
        algebra = VGroup(line1, line2, line3, line4).arrange(
            DOWN, buff=0.55).move_to([0, BAR_Y + 0.3, 0])

        self.play(Write(line1), run_time=0.8)
        self.wait(1.1)
        self.play(FadeIn(line2, shift=DOWN * 0.2), run_time=0.7)
        self.wait(1.1)
        self.play(FadeIn(line3, shift=DOWN * 0.2), run_time=0.7)
        self.wait(1.1)
        self.play(FadeIn(line4, shift=DOWN * 0.2), run_time=0.6)
        self.wait(1.8)

        self.play(FadeOut(algebra), run_time=0.6)
        self.play(FadeIn(art), FadeIn(read), run_time=0.6)

        # 5. PAYOFF — the gap is smaller than every positive number; the
        #    only such non-negative number is 0. One yellow emphasis.
        cap2 = self.caption("smaller than every\npositive number? that's 0")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(1.2)
        self.play(Flash(gap.get_center(), color=YELLOW, flash_radius=0.7),
                  run_time=0.8)
        final_fill = _fill_rect(Fraction(1, 1))
        self.play(Transform(fill, final_fill), FadeOut(gap), FadeOut(read),
                  run_time=1.0)
        merged = headline("0.999… = 1", font_size=30, color=BLUE)
        merged.move_to([SHORT_SAFE_LEFT, SHORT_SAFE_TOP, 0],
                        aligned_edge=UP + LEFT)
        self.play(ReplacementTransform(VGroup(stage, lim), merged),
                  run_time=1.0)
        note = self.note("the gap hits zero", cap)
        self.play(FadeIn(note), run_time=0.5)
        self.wait(4.6)

        # 6. RECAP
        cap2 = self.caption("so 0.999… and 1\nare the same number")
        end_read = self.readout("gap = 0")
        self.play(FadeOut(cap), FadeIn(cap2), FadeOut(note),
                  FadeIn(end_read), run_time=0.8)
        self.wait(2.2)

        self.end_card("0.999… equals 1 —\nnot almost. exactly.",
                      kicker="the gap is zero", hold=3.0)
