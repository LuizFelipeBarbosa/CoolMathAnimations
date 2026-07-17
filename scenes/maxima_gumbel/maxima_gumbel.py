"""Sample maxima -> Gumbel (the extreme-value limit) — 9:16 short.

Reworked step-by-step build. Anchor: ONE batch of four random exponential(1)
waits, drawn as dots on the axis; keep only the biggest — the record. The
mechanism beat: grow the batch 4 → 16 → 64 and the record climbs in EQUAL
steps (+ln 4 = 1.39 per ×4) — records drift like ln n — so slide each record
back by its own ln n and they land on the same spot. Pile thousands of slid
records into a histogram and grow the batch: the pile locks onto the Gumbel.

Every histogram stage is exact math on one fixed 36-bin grid (width 0.25
over [−3, 6]): density of max − ln n at a bin midpoint x is
n·F(x+ln n)^(n−1)·f(x+ln n). Fixed bin count keeps Transform(bars, …) safe.
The three shown records are the typical (quantile) records ln 2n, so the
+1.39 steps and the common landing spot ln 2 ≈ 0.69 are exact, not staged.

Render:  tools/render.sh maxima_gumbel
Check:   uv run python tools/frames.py maxima_gumbel
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from math import log

from manim import (
    DOWN,
    LEFT,
    UP,
    Arrow,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    Flash,
    GrowFromCenter,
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
from lib.brand import BLUE, INK, LINE, RED, YELLOW, annotation
from lib.charts import ContinuousChart
from lib.pmf import exponential_cdf, exponential_pdf, gumbel_pdf, max_pdf

use_portrait()   # MUST run at import time, before the class body

# BEATS (cumulative; draft-verified against frames at 480x854@15):
#   0.0  title card
#   4.8  setup: axis + one batch of 4 waits as dots (dots land 8.1)
#   9.9  step 1 (slow): keep the biggest — the record (2.1)
#  12.4  mechanism a: batch 16 (13.0) then 64 (15.8) — equal +1.4 steps
#  18.1  "same step every ×4" insight caption, held
#  21.3  mechanism b: slide back by ln n (23.0-24.8); land caption 25.4
#  27.4  pile: thousands of slid records -> histogram (bars 28.0-29.8)
#  30.8  target: the red gumbel curve (31.4-32.8)
#  34.0  convergence loop: n = 16, 64, 256, 1024 lock on (ends 42.1)
#  42.1  payoff: yellow marker + flash (43.2), note 44.5
#  46.7  end card; ends ~53.9

X_MIN, X_MAX = -3.0, 6.0     # one axis: raw waits (right) and slid records
Y_MAX = 0.50                 # n = 4 stage peaks at 0.418 (gumbel: 0.365)
N_BINS = 36                  # fixed bin count → Transform-safe; width 0.25
BIN_W = (X_MAX - X_MIN) / N_BINS
MIDS = [X_MIN + (i + 0.5) * BIN_W for i in range(N_BINS)]
CONV_STAGES = [16, 64, 256, 1024]   # batch sizes after the anchor n = 4

# The anchor batch and the crowd that joins it. Records are the typical
# (median-position quantile) records ln(2n): 2.08, 3.47, 4.85 — equal steps
# of ln 4, and record − ln n = ln 2 for all three (verified in G1).
BATCH4 = [0.13, 0.47, 0.98, log(8)]
REC4, REC16, REC64 = log(8), log(32), log(128)
EXTRA16 = [-log(1 - (i + 0.5) / 13) for i in range(11)]          # 11 ghosts
EXTRA64 = [-log(1 - (i + 0.5) / 49) for i in range(47)]          # 47 ghosts

SHELF4, SHELF16, SHELF64 = -3.4, -2.65, -1.9   # parked records (y)
ARROW_Y = -4.05                                # drift arrows, above the dots
LN4_STEP = "+1.4"                              # ln 4 = 1.386


def shifted_density(n):
    """Exact density of max(n iid exp(1) draws) − ln n on the fixed grid."""
    xs = [x + log(n) for x in MIDS]
    return max_pdf(exponential_cdf(1, xs), exponential_pdf(1, xs), n)


class MaximaGumbel(BrandShortScene):
    def construct(self):
        # ---- 1. HOOK -------------------------------------------------------
        self.title_card("is there a\nbell curve\nfor record-\nbreakers?",
                        "averages already have one", hold=1.7)
        self.add_watermark()

        # ---- 2. SETUP — the anchor batch: four waits, four dots ------------
        chart = ContinuousChart(X_MIN, X_MAX, Y_MAX,
                                height=SHORT_CHART_HEIGHT,
                                baseline=SHORT_CHART_BASELINE,
                                width=SHORT_CHART_WIDTH)
        self.play(FadeIn(chart.axis(ticks=(-2, 0, 2, 4, 6))), run_time=1.0)

        def blue_dot(v, r=0.10):
            return Dot([chart.x_of(v), chart.baseline + r, 0],
                       radius=r, color=BLUE)

        def ghost_dot(v, r=0.07):
            d = Dot([chart.x_of(v), chart.baseline + r, 0],
                    radius=r, color=LINE)
            d.set_stroke(INK, width=1, opacity=0.6)
            return d

        def swap_cap(text, *extra, rt=0.6):
            nonlocal cap
            new = self.caption(text)
            self.play(FadeOut(cap), FadeIn(new), *extra, run_time=rt)
            cap = new

        stage, _ = self.stage_label("the record")
        cap = self.caption("four random waits —\none dot per wait")
        self.play(FadeIn(stage), FadeIn(cap, shift=UP * 0.2), run_time=0.7)
        dots4 = VGroup(*[blue_dot(v) for v in BATCH4])
        self.play(LaggedStart(*[GrowFromCenter(d) for d in dots4],
                              lag_ratio=0.35), run_time=1.6,
                  rate_func=rate_functions.ease_out_cubic)
        self.wait(1.2)

        # ---- 3a. STEP ONE (slow) — keep only the biggest --------------------
        rec4 = dots4[3]                      # the wait at 2.08
        losers = VGroup(*dots4[:3])
        swap_cap("keep only the biggest:\nthe record")
        readout = self.readout("batch of  4\nrecord   2.1")
        self.play(rec4.animate.scale(1.4),
                  losers.animate.set_fill(LINE, opacity=1.0)
                        .set_stroke(INK, width=1, opacity=0.6),
                  FadeIn(readout), run_time=1.1)
        self.wait(1.4)

        # ---- 3b. MECHANISM a — records climb in equal ln-sized steps -------
        swap_cap("more waits —\nthe record climbs")
        arrows = VGroup()
        crowd = VGroup(*losers)   # every non-record dot, for the pile beat

        def grow_batch(extras, old_rec, old_val, shelf_y, shelf_text,
                       new_val, ro, rt_a, rt_b, hold):
            """Crowd joins, old record parks on a shelf, new record + arrow."""
            ghosts = VGroup(*[ghost_dot(v) for v in extras])
            crowd.add(*ghosts)
            self.play(LaggedStart(*[FadeIn(g, shift=UP * 0.15)
                                    for g in ghosts], lag_ratio=0.04),
                      old_rec.animate.move_to(
                          [chart.x_of(old_val), shelf_y, 0]),
                      run_time=rt_a,
                      rate_func=rate_functions.ease_in_out_sine)
            lab = annotation(shelf_text, font_size=18, color=INK)
            lab.next_to(old_rec, LEFT, buff=0.22)
            new_rec = blue_dot(new_val)
            arrow = Arrow([chart.x_of(old_val), ARROW_Y, 0],
                          [chart.x_of(new_val), ARROW_Y, 0],
                          color=INK, stroke_width=3, buff=0,
                          max_tip_length_to_length_ratio=0.14)
            step = annotation(LN4_STEP, font_size=20, color=INK)
            step.next_to(arrow, UP, buff=0.15)
            arrows.add(arrow, step)
            self.play(GrowFromCenter(new_rec), FadeIn(lab), Create(arrow),
                      FadeIn(step), Transform(readout, self.readout(ro)),
                      run_time=rt_b,
                      rate_func=rate_functions.ease_out_cubic)
            self.wait(hold)
            return new_rec, VGroup(old_rec, lab)

        rec16, parked4 = grow_batch(
            EXTRA16, rec4, REC4, SHELF4, "best of 4", REC16,
            "batch of 16\nrecord   3.5", 1.2, 0.9, 0.7)
        rec64, parked16 = grow_batch(
            EXTRA64, rec16, REC16, SHELF16, "best of 16", REC64,
            "batch of 64\nrecord   4.9", 1.0, 0.8, 0.5)
        swap_cap("same step every ×4 —\nrecords grow like ln n")
        self.wait(2.6)

        # ---- 3c. MECHANISM b — slide each record back by its own ln n ------
        swap_cap("so slide each record\nback by its ln n")
        self.play(rec64.animate.move_to([chart.x_of(REC64), SHELF64, 0]),
                  run_time=0.7,
                  rate_func=rate_functions.ease_in_out_sine)
        lab64 = annotation("best of 64", font_size=18, color=INK)
        lab64.next_to(rec64, LEFT, buff=0.22)
        parked64 = VGroup(rec64, lab64)
        self.play(FadeIn(lab64), run_time=0.4)
        self.play(
            parked4.animate.shift(LEFT * log(4) * chart.scale_x),
            parked16.animate.shift(LEFT * log(16) * chart.scale_x),
            parked64.animate.shift(LEFT * log(64) * chart.scale_x),
            FadeOut(arrows),
            Transform(readout, self.readout("slide back ln n:\n1.4  2.8  4.2")),
            run_time=1.8, rate_func=rate_functions.ease_in_out_sine)
        swap_cap("they all land\nin the same spot")
        self.wait(2.0)

        # ---- 4. PILE — thousands of slid records become a histogram --------
        bars = chart.hist_bars(shifted_density(4))
        swap_cap("pile up thousands of\nbatches of four")
        self.play(LaggedStart(*[FadeIn(b, shift=UP * 0.2) for b in bars],
                              lag_ratio=0.02),
                  FadeOut(crowd),
                  FadeOut(parked4, shift=DOWN * 0.3),
                  FadeOut(parked16, shift=DOWN * 0.3),
                  FadeOut(parked64, shift=DOWN * 0.3),
                  Transform(readout, self.readout("batch of  4\nslid by  1.4")),
                  run_time=1.8)
        self.wait(1.0)

        # ---- 5. TARGET — the red gumbel curve over the pile -----------------
        swap_cap("the pile hugs one\nfixed red curve")
        lim = annotation("→ gumbel", font_size=24, color=RED)
        lim.next_to(stage, DOWN, buff=0.25).align_to(stage, LEFT)
        xs = [X_MIN + (X_MAX - X_MIN) * i / 300 for i in range(301)]
        curve = chart.curve(xs, gumbel_pdf(0, 1, xs))
        self.play(Create(curve), FadeIn(lim), run_time=1.4)
        self.bring_to_front(curve)      # bars fill INTO the red curve
        self.wait(1.2)

        # ---- 6. CONVERGENCE LOOP — grow the batch, watch it lock ------------
        swap_cap("grow the batch —\nit locks on tighter")
        run_times = [1.5, 1.2, 1.0, 0.9]
        holds = [0.8, 0.6, 0.5, 1.0]
        for n, rt, hold in zip(CONV_STAGES, run_times, holds):
            self.play(Transform(bars, chart.hist_bars(shifted_density(n))),
                      Transform(readout, self.readout(
                          f"batch of {n}\nslid by  {log(n):.1f}")),
                      run_time=rt)
            self.wait(hold)

        # ---- 7. PAYOFF — the one yellow, on the pinned peak -----------------
        swap_cap("records get their own\nlopsided bell")
        mode = chart.marker(0, YELLOW)
        self.play(FadeIn(mode, shift=UP * 0.2), run_time=0.5)
        self.play(Flash(mode.get_center(), color=YELLOW, flash_radius=0.5),
                  run_time=0.8)
        note = self.note("this is the gumbel", cap)
        self.play(FadeIn(note, shift=UP * 0.15), run_time=0.5)
        self.wait(2.2)

        self.end_card("averages get the bell.\nrecords get the gumbel.",
                      kicker="records → gumbel", hold=3.0)
