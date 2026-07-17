"""Binomial -> Normal (the de Moivre–Laplace central limit) — 9:16 short.

Reworked step-by-step version. Anchor: flip 4 coins, count the heads —
a concrete pile of 5 bars ([1,4,6,4,1]/16). The mechanism gets its own
beats: STEP 1 slide the average to zero (recenter), STEP 2 squeeze by the
spread (rescale). Then doubling the coins 8 -> 16 -> 32 -> 64 melts the
standardized histogram into the standard normal bell.

Every bar group has exactly 17 rectangles in the same k-order (padded with
invisible zero-probability bars), so every stage Transform is a clean morph.

Render:  tools/render.sh binomial_normal
Check:   uv run python tools/frames.py binomial_normal
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from math import sqrt

import numpy as np
from manim import (
    DOWN,
    UP,
    Create,
    FadeIn,
    FadeOut,
    GrowFromEdge,
    Indicate,
    LaggedStart,
    Transform,
    rate_functions,
)

from lib.base import (
    SHORT_CHART_BASELINE,
    SHORT_CHART_HEIGHT,
    SHORT_CHART_WIDTH,
    BrandShortScene,
    use_portrait,
)
from lib.brand import BLUE, RED, YELLOW, annotation
from lib.charts import ContinuousChart
from lib.pmf import binomial, normal_pdf, standardized_bars

use_portrait()   # MUST run at import time, before the class body

P = 0.5          # fair coin, held fixed — only n moves
GHOST = 6e-3     # bars below this density are padding: hide fill + stroke
Y_MAX = 0.45     # tallest height any stage shows is 0.396

# BEATS (cumulative; draft-verified at 51.3s):
#    0.0  title card
#    4.7  setup A: labels; flips demo 5.9-8.2 "H T T H -> 2 heads"
#    9.2  setup B: bar pile grows 10.1-11.6
#   12.5  average marker (yellow) on 2 heads
#   14.7  the big number line centered at zero fades in below
#   16.8  STEP 1 (mechanism): caption, then drop+slide 17.7-19.6
#   21.2  double to 8 coins: spread transform 21.9-23.4 (spread 1.41)
#   24.8  STEP 2 (mechanism): squeeze transform 25.7-27.5
#   28.9  the red target bell drawn 29.5-30.9
#   32.4  doubling loop: n16 @33.3, n32 @35.4, n64 @37.1
#   38.9  payoff: caption, yellow Indicate 39.9-41.3, note
#   43.9  end card; ends ~51.3


def hide_ghosts(bars, dens):
    """The padding bars (zero / negligible probability) must not show as
    baseline hairlines: kill their fill and stroke. Transforms interpolate
    the opacities back in when a stage gives them real mass."""
    for r, d in zip(bars, dens):
        if d < GHOST:
            r.set_fill(opacity=0)
            r.set_stroke(opacity=0)
    return bars


def raw_bars(chart, n, shift=0.0):
    """17 bars at integer head-counts (window centered on the mode),
    heights = probabilities. `shift` slides the centers: 0 = raw counts,
    -n/2 = recentered so the average sits at 0."""
    ks = range(n // 2 - 8, n // 2 + 9)
    probs = binomial(n, P, ks)
    bars = chart.bars_at([k + shift for k in ks], 0.75, probs)
    return hide_ghosts(bars, probs)


def std_bars(chart, n):
    """17 bars for (heads - n/2) / spread — recentered AND rescaled."""
    probs = binomial(n, P, range(0, n + 1))
    sd = sqrt(n / 4)
    centers, w, dens = standardized_bars(probs, n / 2, sd)
    return hide_ghosts(chart.bars_at(centers, w, dens), dens), sd


class BinomialNormal(BrandShortScene):
    def construct(self):
        ease_out = rate_functions.ease_out_cubic
        ease_inout = rate_functions.ease_in_out_sine

        # ---- 1. HOOK -------------------------------------------------------
        self.title_card("flip 4 coins.\nwhat shape\nhides inside?",
                        "count the heads", hold=1.6)
        self.add_watermark()

        # ---- 2. SETUP A — one concrete run of the experiment ----------------
        stage, limit_lbl = self.stage_label("counting heads",
                                            limit="the bell")
        readout = self.readout("n = 4 coins")
        cap = self.caption("flip 4 coins —\ncount the heads")
        self.play(FadeIn(stage), FadeIn(limit_lbl), FadeIn(readout),
                  FadeIn(cap, shift=UP * 0.2), run_time=0.8,
                  rate_func=ease_out)
        self.wait(0.4)

        flips = annotation("H T T H", font_size=48, t2c={"H": BLUE})
        flips.move_to([0, 1.5, 0])
        self.play(LaggedStart(*[FadeIn(ch, shift=DOWN * 0.35)
                                for ch in flips],
                              lag_ratio=0.3), run_time=1.3,
                  rate_func=ease_out)
        self.wait(0.4)
        count = annotation("→ 2 heads", font_size=32)
        count.next_to(flips, DOWN, buff=0.5)
        self.play(FadeIn(count, shift=UP * 0.2), run_time=0.6,
                  rate_func=ease_out)
        self.wait(1.0)

        # ---- SETUP B — every possible count, stacked into a small pile ------
        mini = ContinuousChart(-0.9, 4.9, y_max=Y_MAX, height=2.9,
                               baseline=0.0, width=5.2, x_center=0.6)
        mini_ax = mini.axis(ticks=(0, 1, 2, 3, 4))
        bars = raw_bars(mini, 4)
        new_cap = self.caption("0 to 4 heads —\nhow likely is each?")
        self.play(FadeOut(cap), FadeIn(new_cap),
                  FadeOut(flips, shift=UP * 0.3),
                  FadeOut(count, shift=UP * 0.3),
                  FadeIn(mini_ax), run_time=0.9)
        cap = new_cap
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars],
                              lag_ratio=0.06), run_time=1.5,
                  rate_func=ease_out)
        self.wait(0.9)

        # The single solid yellow shape: the average, soon pinned at 0.
        mark = mini.marker(2, YELLOW)
        new_cap = self.caption("the average count:\n2 heads")
        self.play(FadeOut(cap), FadeIn(new_cap),
                  FadeIn(mark, shift=UP * 0.2),
                  Transform(readout, self.readout("n = 4 coins\n"
                                                  "avg = 2 heads")),
                  run_time=0.8)
        cap = new_cap
        self.wait(1.4)

        # ---- 3. The big number line, centered at zero ------------------------
        chart = ContinuousChart(-4.0, 4.0, y_max=Y_MAX,
                                height=SHORT_CHART_HEIGHT,
                                baseline=SHORT_CHART_BASELINE,
                                width=SHORT_CHART_WIDTH)
        axis = chart.axis(ticks=(-3, -2, -1, 0, 1, 2, 3))
        new_cap = self.caption("below: a number line\ncentered at zero")
        self.play(FadeOut(cap), FadeIn(new_cap),
                  FadeIn(axis, shift=UP * 0.3), run_time=0.9,
                  rate_func=ease_out)
        cap = new_cap
        self.wait(1.2)

        # ---- 4. STEP 1 — recenter: slide the average onto zero ---------------
        new_cap = self.caption("step 1: slide the\naverage to zero")
        # retire the small axis BEFORE the bars travel over it
        self.play(FadeOut(cap), FadeIn(new_cap),
                  FadeOut(mini_ax, shift=DOWN * 0.5), run_time=0.6)
        cap = new_cap
        self.wait(0.3)
        self.play(Transform(bars, raw_bars(chart, 4, shift=-2)),
                  Transform(mark, chart.marker(0, YELLOW)),
                  Transform(readout, self.readout("n = 4 coins\n"
                                                  "avg → 0")),
                  run_time=1.9, rate_func=ease_inout)
        self.wait(1.6)

        # ---- 5. Double the coins: the pile spreads out ------------------------
        new_cap = self.caption("double it: 8 coins.\nthe pile spreads out")
        self.play(FadeOut(cap), FadeIn(new_cap),
                  Transform(readout, self.readout("n = 8 coins\n"
                                                  "spread = 1.41")),
                  run_time=0.7)
        cap = new_cap
        self.play(Transform(bars, raw_bars(chart, 8, shift=-4)),
                  run_time=1.5, rate_func=ease_inout)
        self.wait(1.4)

        # ---- 6. STEP 2 — rescale: squeeze by the spread ------------------------
        new_cap = self.caption("step 2: squeeze it\nby the spread")
        self.play(FadeOut(cap), FadeIn(new_cap), run_time=0.6)
        cap = new_cap
        self.wait(0.3)
        squeezed, sd = std_bars(chart, 8)
        self.play(Transform(bars, squeezed),
                  Transform(readout, self.readout("n = 8 coins\n"
                                                  "spread: 1.41 → 1")),
                  run_time=1.8, rate_func=ease_inout)
        self.wait(1.4)

        # ---- 7. The target bell -------------------------------------------------
        zs = np.linspace(-3.6, 3.6, 300)
        curve = chart.curve(zs, normal_pdf(0, 1, zs))
        target_lbl = annotation("the target", font_size=26, color=RED)
        target_lbl.move_to([0, -0.85, 0])
        new_cap = self.caption("here's the target:\nthe bell curve")
        self.play(FadeOut(cap), FadeIn(new_cap), run_time=0.6)
        cap = new_cap
        self.play(Create(curve), run_time=1.4)
        self.play(FadeIn(target_lbl, shift=UP * 0.2), run_time=0.5,
                  rate_func=ease_out)
        self.bring_to_front(curve)   # bars fill INTO the red bell
        self.wait(1.0)

        # ---- 8. Doubling loop — same two moves, accelerating --------------------
        new_cap = self.caption("same two moves,\nmore and more coins")
        self.play(FadeOut(cap), FadeIn(new_cap), run_time=0.7)
        cap = new_cap
        self.wait(0.2)
        for n, rt, hold in ((16, 1.3, 0.8), (32, 1.0, 0.7), (64, 0.9, 0.9)):
            new_bars, sd = std_bars(chart, n)
            anims = [Transform(bars, new_bars),
                     Transform(readout, self.readout(
                         f"n = {n} coins\nspread: {sd:.2f} → 1"))]
            if n == 32:
                new_cap = self.caption("thinner bars —\nsame bell")
                anims += [FadeOut(cap), FadeIn(new_cap)]
            self.play(*anims, run_time=rt)
            if n == 32:
                cap = new_cap
            self.wait(hold)

        # ---- 9. PAYOFF ------------------------------------------------------------
        new_cap = self.caption("64 coins:\nit is the bell")
        self.play(FadeOut(cap), FadeIn(new_cap), run_time=0.7)
        cap = new_cap
        self.wait(0.3)
        self.play(Indicate(curve, color=YELLOW, scale_factor=1.05),
                  run_time=1.4)
        note = self.note("same bell, every time", cap)
        self.play(FadeIn(note, shift=UP * 0.15), run_time=0.6,
                  rate_func=ease_out)
        self.wait(2.0)

        # ---- 10. RECAP ---------------------------------------------------------------
        self.end_card("center it. squeeze it.\nevery coin count\n"
                      "becomes the bell.",
                      kicker="binomial → normal", hold=3.4)
