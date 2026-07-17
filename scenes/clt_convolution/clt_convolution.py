"""CLT by convolution, anchored in a loaded spinner — 9:16.

The spinner lands 0 half the time, 1 a tenth of the time, 2 the rest:
PMF (0.5, 0.1, 0.4) on {0, 1, 2}, mu = 0.9, var = 0.89. Two spins convolve
to (0.25, 0.10, 0.41, 0.08, 0.16) on {0..4}: a total of 2 happens THREE
ways (0+2, 1+1, 2+0) while each end has one — more ways in the middle is
the mechanism that smooths the lumps. Standardizing ((S − 0.9m)/√(0.89m))
and doubling copies, the sup gap between the bar densities and the standard
normal falls 0.20 (m=2) → 0.15 → 0.07 → 0.01 (m=16).

Render:  tools/render.sh clt_convolution
Check:   uv run python tools/frames.py clt_convolution
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from math import sqrt

import numpy as np
from manim import (
    DOWN,
    LEFT,
    UP,
    Create,
    FadeIn,
    FadeOut,
    FadeTransform,
    Indicate,
    LaggedStart,
    Transform,
    VGroup,
    rate_functions,
)

from lib.base import (
    SHORT_CHART_BASELINE,
    SHORT_CHART_HEIGHT,
    SHORT_CHART_WIDTH,
    BrandShortScene,
    use_portrait,
)
from lib.brand import BLUE, INK, YELLOW, annotation
from lib.charts import ContinuousChart, PMFChart
from lib.pmf import mean_var, normal_pdf, self_convolve, standardized_bars

use_portrait()   # MUST run at import time, before the class body

BASE = [0.5, 0.1, 0.4]     # the spinner's PMF on {0, 1, 2}: mu=0.9, var=0.89
BASE_PCT = ["50%", "10%", "40%"]
M_STAGES = [2, 4, 8, 16]   # spins per standardized stage (2 is walked raw)
Z_MIN, Z_MAX = -3.5, 3.5   # shown z-range, in sigma units
Y_MAX = 0.56               # peak standardized density is 0.547 (at m = 2)

# BEATS (cumulative; frame-verified against the 53.7s draft, 2026-07-13):
#    0.0  title card (hook question)
#    5.4  setup: labels in; 6.3 spinner PMF builds; 10.5 % labels;
#         12.3 "two tall lumps"
#   14.0  step 1 (slow): "spin it twice"; 15.0-17.0 bars convolve
#   18.5  mechanism: "3 ways" caption; 18.7-20.5 routes; 21.0 pulse;
#         23.0 "one way each"; 25.8 "more ways in the middle"
#   29.4  standardize: 29.7-31.5 morph to z-chart; 32.0 "average"
#   33.2  red bell target + caption; 34.0 gap readout (0.20)
#   36.1  accelerate: m=4 lands 37.4; m=8 lands 39.6; m=16 lands 41.7
#   42.2  payoff: yellow Indicate 42.2-43.6; note 44.3
#   46.9  end card; ends 53.7


def stage_geometry(chart, m):
    """Standardized bars for m spins + the sup gap to the standard normal."""
    pmf = self_convolve(BASE, m)
    mean, var = mean_var(range(len(pmf)), pmf)
    sd = sqrt(var)
    centers, w, dens = standardized_bars(pmf, mean, sd)
    bell = normal_pdf(0, 1, centers)
    gap = max(abs(d - b) for d, b in zip(dens, bell))
    return chart.bars_at(centers, w, dens), gap


class CLTConvolution(BrandShortScene):
    def _swap_cap(self, old, text):
        """Cross-fade a caption in place; returns (new_caption, anims) so the
        swap can share one play() call with the move it announces."""
        new = self.caption(text)
        return new, [FadeOut(old), FadeIn(new)]

    def construct(self):
        # 1. HOOK
        self.title_card("why does\neverything\nbecome\na bell curve?",
                        "any shape in, bell out", hold=1.5)
        self.add_watermark()

        # 2. SETUP — the concrete anchor: a loaded spinner. Its PMF lives on
        # the raw 0..4 axis from the start (the k=3,4 bars are flat until we
        # add spins), so the first convolution is a Transform on ONE chart.
        # Width 4.6, not more: the axis overhangs each end by 0.7*dx and
        # anything wider crosses the x=3.2 shorts-UI column below y=0.
        raw = PMFChart(range(5), y_max=0.6, height=3.6, baseline=-2.4,
                       width=4.6)
        raw_axis = raw.axis()
        bars = raw.solid_bars(BASE + [0.0, 0.0])

        stage, limit_lbl = self.stage_label("spin total", limit="the bell")
        read = self.readout("spins: 1")
        self.play(FadeIn(stage, shift=UP * 0.2),
                  FadeIn(limit_lbl, shift=UP * 0.2),
                  FadeIn(read, shift=UP * 0.2), run_time=0.8,
                  rate_func=rate_functions.ease_out_cubic)

        cap = self.caption("a loaded spinner:\nlands 0, 1, or 2")
        self.play(FadeIn(cap, shift=UP * 0.3), run_time=0.7,
                  rate_func=rate_functions.ease_out_cubic)
        self.play(Create(raw_axis), run_time=0.9)
        self.play(LaggedStart(*[FadeIn(b, shift=UP * 0.2) for b in bars],
                              lag_ratio=0.08), run_time=1.2,
                  rate_func=rate_functions.ease_out_cubic)
        self.wait(0.8)

        pcts = VGroup(*[annotation(t, font_size=22, color=INK)
                        for t in BASE_PCT])
        for i, p in enumerate(pcts):
            p.next_to(bars[i], UP, buff=0.22)
        self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.2) for p in pcts],
                              lag_ratio=0.15), run_time=0.9,
                  rate_func=rate_functions.ease_out_cubic)
        self.wait(0.8)

        cap, anims = self._swap_cap(cap,
                                    "two tall lumps —\nnothing like a bell")
        self.play(*anims, run_time=0.7)
        self.wait(1.6)

        # 3. STEP 1, walked slowly — the first convolution. Retire the %
        # labels into their bars, announce the move, THEN morph the bars.
        two = self_convolve(BASE, 2)     # (0.25, 0.10, 0.41, 0.08, 0.16)
        cap, anims = self._swap_cap(cap, "spin it twice —\nadd the two spins")
        self.play(*anims, FadeOut(pcts, shift=DOWN * 0.3),
                  Transform(read, self.readout("spins: 2")), run_time=0.8)
        self.wait(0.6)
        self.play(Transform(bars, raw.solid_bars(two)), run_time=2.0,
                  rate_func=rate_functions.ease_in_out_sine)
        self.wait(1.0)

        # 4. MECHANISM — why adding smooths: count the ways. A total of 2
        # has three routes; each end has exactly one.
        cap, anims = self._swap_cap(cap, "a total of 2 can\nhappen 3 ways")
        self.play(*anims, run_time=0.7)
        routes = VGroup(*[annotation(t, font_size=24, color=BLUE)
                          for t in ("2+0", "1+1", "0+2")])
        for i, r in enumerate(routes):
            r.move_to([raw.x_at(2), 0.42 + 0.46 * i, 0])
        self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.2) for r in routes],
                              lag_ratio=0.35), run_time=1.8,
                  rate_func=rate_functions.ease_out_cubic)
        self.play(Indicate(bars[2], color=BLUE, scale_factor=1.12),
                  run_time=1.0)
        self.wait(0.9)

        ways = VGroup(annotation("1 way", font_size=20, color=INK),
                      annotation("1 way", font_size=20, color=INK))
        ways[0].next_to(bars[0], UP, buff=0.22)
        ways[1].next_to(bars[4], UP, buff=0.22)
        cap, anims = self._swap_cap(cap, "the ends? just\none way each")
        self.play(*anims, FadeIn(ways, shift=UP * 0.2), run_time=0.8,
                  rate_func=rate_functions.ease_out_cubic)
        self.wait(2.0)

        cap, anims = self._swap_cap(cap,
                                    "more ways in the\nmiddle: adding smooths")
        self.play(*anims, run_time=0.7)
        self.wait(3.0)

        # 5. STANDARDIZE — recenter on the average, rescale the spread, so
        # every stage lands on the same axis. The chart morphs (no hard cut);
        # the word "average" sits on the tick row where the 0 tick would be.
        chart = ContinuousChart(Z_MIN, Z_MAX, y_max=Y_MAX,
                                height=SHORT_CHART_HEIGHT,
                                baseline=SHORT_CHART_BASELINE,
                                width=SHORT_CHART_WIDTH)
        std_axis = chart.axis(ticks=(-3, -2, -1, 1, 2, 3))
        bars_std, gap = stage_geometry(chart, 2)

        cap, anims = self._swap_cap(cap, "recenter, rescale —\ncompare the shape")
        self.play(*anims, FadeOut(routes, shift=DOWN * 0.3),
                  FadeOut(ways, shift=DOWN * 0.3), run_time=0.8)
        self.play(FadeTransform(raw_axis, std_axis),
                  FadeTransform(bars, bars_std), run_time=1.8,
                  rate_func=rate_functions.ease_in_out_sine)
        bars = bars_std
        avg_word = annotation("average", font_size=18, color=INK)
        avg_word.move_to([chart.x_of(0), chart.baseline - 0.28, 0])
        self.play(FadeIn(avg_word), run_time=0.5)
        self.wait(0.7)

        zs = np.linspace(Z_MIN, Z_MAX, 300)
        curve = chart.curve(zs, normal_pdf(0, 1, zs))
        cap, anims = self._swap_cap(cap, "the red bell\nis the target")
        self.play(*anims, Create(curve), run_time=1.2)
        self.bring_to_front(curve)   # bars fill INTO the red curve
        gap_read = annotation(f"gap: {gap:.2f}", font_size=22, color=INK)
        gap_read.next_to(read, DOWN, buff=0.15).align_to(read, LEFT)
        self.play(FadeIn(gap_read, shift=UP * 0.2), run_time=0.5)
        self.wait(1.4)

        # 6. ACCELERATE — each doubling is the same move, faster; only the
        # readout numbers and the shrinking gap carry the story.
        stage_caps = {4: "double it — 4 spins",
                      8: "again — 8 spins",
                      16: "16 spins: the\nlumps are gone"}
        stage_rt = {4: 1.5, 8: 1.2, 16: 1.2}
        stage_wait = {4: 1.0, 8: 0.9, 16: 1.2}
        for m in M_STAGES[1:]:
            new_bars, gap = stage_geometry(chart, m)
            new_gap = annotation(f"gap: {gap:.2f}", font_size=22, color=INK)
            new_gap.move_to(gap_read)
            cap, anims = self._swap_cap(cap, stage_caps[m])
            self.play(*anims, Transform(bars, new_bars),
                      Transform(read, self.readout(f"spins: {m}")),
                      Transform(gap_read, new_gap), run_time=stage_rt[m],
                      rate_func=rate_functions.ease_in_out_sine)
            self.bring_to_front(curve)
            self.wait(stage_wait[m])

        # 7. PAYOFF — the bars sit flush on the curve. The single yellow
        # emphasis of the video: one Indicate on the bell.
        self.play(Indicate(curve, color=YELLOW, scale_factor=1.04),
                  run_time=1.4)
        note = self.note("the bell always wins", cap)
        self.play(FadeIn(note, shift=UP * 0.2), run_time=0.6,
                  rate_func=rate_functions.ease_out_cubic)
        self.wait(2.0)

        self.end_card("add enough of\nanything: the bell\nalways wins.",
                      kicker="central limit theorem", hold=3.2)
