"""Negative binomial -> Gamma (9:16 portrait short) — reworked step-by-step.

Anchor: lucky breaks arrive about once an hour. Check every half hour
(win chance 1 in 2) and wait for the THIRD win. One concrete run is walked
slowly first (✗ ✓ ✗ ✗ ✓ ✓ → third win on check 6 = 3 hours), then the full
distribution appears as a chunky staircase. The mechanism beat shows WHY the
limit is a bump and not a slope: one wait alone is a downhill slope (mini
exponential inset), but the total is three waits laid end to end — all three
tiny at once is rare, so the density starts at zero and bumps near 2 h.
Shrinking Δt (1/2 → 1/16) melts the staircase into the gamma(3, 1) curve.

Every stage is drawn on ONE fixed 128-bin grid (width 1/16 over [0, 8]):
a coarse negative binomial has constant density inside each Δt interval,
so spreading each interval's mass evenly over its fine bins reproduces the
coarse staircase exactly — and hist_bars always yields 128 rects, keeping
Transform(bars, new_bars) safe across stages.

Render:  tools/render.sh negbinom_gamma
Check:   uv run python tools/frames.py negbinom_gamma
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from manim import (
    DOWN,
    LEFT,
    UP,
    Create,
    FadeIn,
    FadeOut,
    GrowFromEdge,
    Indicate,
    LaggedStart,
    Rectangle,
    Transform,
    VGroup,
    rate_functions,
)

from lib.base import (
    SHORT_CHART_BASELINE,
    SHORT_CHART_HEIGHT,
    SHORT_CHART_WIDTH,
    SHORT_SAFE_LEFT,
    BrandShortScene,
    use_portrait,
)
from lib.brand import BLUE, INK, RED, YELLOW, annotation
from lib.charts import ContinuousChart
from lib.pmf import bin_density, exponential_pdf, gamma_pdf, negative_binomial

use_portrait()   # MUST run at import time, before the class body

R = 3                        # wait for the third success
LAM = 1                      # lucky breaks per hour; mean wait = r/λ = 3 h
T_MAX = 8                    # hours shown
Y_MAX = 0.40                 # first-stage staircase peaks at 0.375
DT_STAGES = [1 / 2, 1 / 4, 1 / 8, 1 / 16]   # the ONE thing that moves

N_FINE = 128                 # fixed fine grid: 128 bins of width 1/16
EDGES = [i / 16 for i in range(N_FINE + 1)]
FINE_MIDS = [(i + 0.5) / 16 for i in range(N_FINE)]

# BEATS (cumulative; estimates until draft-verified):
#    0.0  title card
#    4.7  setup A: labels + readout + axis; demo run ✗✓✗✗✓✓ 8.3-12.7
#   13.7  demo result → yellow average marker at t = 3
#   15.8  setup B: staircase bars grow (Δt = 1/2), "chunky staircase"
#   20.8  MECHANISM: why a bump — mini one-wait slope 22.3-25.5,
#         three waits stack end to end 26.1-30.0,
#         "all three short? rare" → red gamma target drawn 31.4-35.1
#   35.1  MOVE: Δt shrinks 1/4 (slow) → 1/8 → 1/16, readout tracks
#   43.3  PAYOFF: staircase melts into the gamma; yellow Indicate
#   48.6  end card; ends ~55.8


def staircase_densities(dt):
    """The third-success wait rendered on the fixed fine grid.

    P(3rd success on check k) = C(k-1, 2)·p³·(1-p)^(k-3) with p = λ·Δt lands
    in the interval [(k-1)Δt, kΔt); its density there is constant, so
    splitting the mass evenly across that interval's fine bins is exact,
    not approximate.
    """
    ks = range(R, int(T_MAX / dt) + 1)
    probs = negative_binomial(R, LAM * dt, ks)
    per_fine = round(dt * 16)            # fine bins per coarse interval

    def weight(t):
        k = int(t // dt) + 1             # the check whose interval holds t
        return probs[k - R] / per_fine if k >= R else 0.0

    return bin_density(FINE_MIDS, EDGES,
                       weights=[weight(t) for t in FINE_MIDS])


def readout_text(dt):
    """Plain-words parameters, one fact per line, ≤26 chars each."""
    n = int(1 / dt)
    return (f"check every 1/{n} hour\n"
            f"win chance: 1 in {n}")


class NegBinomGamma(BrandShortScene):
    def construct(self):
        ease_out = rate_functions.ease_out_cubic
        ease_inout = rate_functions.ease_in_out_sine

        # ---- 1. HOOK -------------------------------------------------------
        self.title_card("how long until\nyour THIRD\nlucky break?",
                        "one wait, stacked three times", hold=1.6)
        self.add_watermark()

        # ---- 2. SETUP A — the game, then ONE concrete run -------------------
        chart = ContinuousChart(0, T_MAX, Y_MAX,
                                width=SHORT_CHART_WIDTH,
                                baseline=SHORT_CHART_BASELINE,
                                height=SHORT_CHART_HEIGHT)
        axis = chart.axis(ticks=list(range(T_MAX + 1)))

        stage, limit_lbl = self.stage_label("waiting for 3 wins",
                                            limit="the gamma bump")
        readout = self.readout(readout_text(DT_STAGES[0]))
        cap = self.caption("luck strikes about\nonce an hour")
        self.play(FadeIn(stage), FadeIn(limit_lbl), FadeIn(readout),
                  FadeIn(cap, shift=UP * 0.2), run_time=0.9,
                  rate_func=ease_out)
        self.wait(0.6)
        self.play(FadeIn(axis, shift=UP * 0.3), run_time=1.0,
                  rate_func=ease_out)
        self.wait(0.5)

        new_cap = self.caption("one run: check every\nhalf hour for a win")
        self.play(FadeOut(cap), FadeIn(new_cap), run_time=0.6)
        cap = new_cap
        # the run: misses ink, wins blue; third win = check 6 = 3 hours
        symbols = annotation("✗ ✓ ✗ ✗ ✓ ✓", font_size=44, t2c={"✓": BLUE})
        symbols.move_to([0, 1.8, 0])
        self.play(LaggedStart(*[FadeIn(ch, shift=DOWN * 0.3)
                                for ch in symbols],
                              lag_ratio=0.25), run_time=1.8,
                  rate_func=ease_out)
        self.wait(0.4)
        counters = VGroup(*[
            annotation(str(i + 1), font_size=24, color=BLUE)
            for i in range(3)])
        for c, idx in zip(counters, (1, 4, 5)):     # the win glyphs
            c.next_to(symbols[idx], DOWN, buff=0.3)
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.15)
                                for c in counters],
                              lag_ratio=0.3), run_time=1.0,
                  rate_func=ease_out)
        self.wait(0.5)
        result = annotation("3rd win: check 6 = 3 hours", font_size=24)
        result.move_to([0, 0.45, 0])
        self.play(FadeIn(result, shift=UP * 0.2), run_time=0.7,
                  rate_func=ease_out)
        self.wait(1.0)

        # the run's finish drops onto the axis — and it IS the average wait
        mark = chart.marker(R / LAM, YELLOW)        # the one yellow shape
        new_cap = self.caption("3 hours — exactly the\naverage wait")
        self.play(FadeOut(cap), FadeIn(new_cap),
                  FadeOut(symbols, shift=UP * 0.3),
                  FadeOut(counters, shift=UP * 0.3),
                  FadeOut(result, shift=DOWN * 0.4),
                  FadeIn(mark, shift=UP * 0.2), run_time=0.9)
        cap = new_cap
        self.wait(1.2)

        # ---- 3. SETUP B — every possible run at once: the staircase ---------
        new_cap = self.caption("every possible run:\nthe odds of each finish")
        self.play(FadeOut(cap), FadeIn(new_cap), run_time=0.7)
        cap = new_cap
        bars = chart.hist_bars(staircase_densities(DT_STAGES[0]))
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars],
                              lag_ratio=0.008), run_time=1.8,
                  rate_func=ease_out)
        self.bring_to_front(mark)     # the one yellow, buried under bars
        self.wait(0.6)
        new_cap = self.caption("half-hour checks:\na chunky staircase")
        self.play(FadeOut(cap), FadeIn(new_cap), run_time=0.7)
        cap = new_cap
        self.wait(1.2)

        # ---- 4. MECHANISM — why a bump, not a slope --------------------------
        new_cap = self.caption("why a bump,\nnot a slope?")
        self.play(FadeOut(cap), FadeIn(new_cap), run_time=0.6)
        cap = new_cap
        self.wait(0.9)

        # one wait alone: a downhill slope (mini exponential inset)
        mini = ContinuousChart(0, 5, y_max=1.08, height=1.5, baseline=0.2,
                               width=3.2, x_center=-1.7)
        mini_ax = mini.axis(ticks=[])
        mxs = [5 * i / 150 for i in range(151)]
        mini_curve = mini.curve(mxs, exponential_pdf(LAM, mxs),
                                color=BLUE)
        one_lbl = annotation("one wait", font_size=24, color=BLUE)
        one_lbl.move_to([-1.5, 1.0, 0])   # inside the mini, clear of the
        # curve (low there) and of the wait-segment rows to the right
        self.play(FadeIn(mini_ax), Create(mini_curve), run_time=1.1)
        self.play(FadeIn(one_lbl, shift=UP * 0.2), run_time=0.5,
                  rate_func=ease_out)
        new_cap = self.caption("one wait alone:\nusually short")
        self.play(FadeOut(cap), FadeIn(new_cap), run_time=0.6)
        cap = new_cap
        self.wait(1.0)

        # but the total is THREE waits, laid end to end
        new_cap = self.caption("but you're waiting\nfor three wins")
        self.play(FadeOut(cap), FadeIn(new_cap), run_time=0.6)
        cap = new_cap
        seg_ws = (1.0, 1.4, 0.7)
        segs = VGroup(*[
            Rectangle(width=w, height=0.22, fill_color=BLUE,
                      fill_opacity=1.0, stroke_color=INK, stroke_width=1.5)
            for w in seg_ws])
        seg_lbls = VGroup(*[
            annotation(f"wait {i + 1}", font_size=20, color=INK)
            for i in range(3)])
        for i, (s, l) in enumerate(zip(segs, seg_lbls)):
            s.move_to([1.55 + s.width / 2, 1.55 - 0.5 * i, 0])
            l.move_to([1.35, 1.55 - 0.5 * i, 0], aligned_edge=LEFT)
            l.shift(LEFT * l.width)
        self.play(LaggedStart(*[FadeIn(VGroup(s, l), shift=LEFT * 0.3)
                                for s, l in zip(segs, seg_lbls)],
                              lag_ratio=0.3), run_time=1.2,
                  rate_func=ease_out)
        self.wait(0.5)

        # concatenate: wait + wait + wait = the whole wait
        x_cursor = -3.2
        seg_moves = []
        for s in segs:
            seg_moves.append(s.animate.move_to(
                [x_cursor + s.width / 2, -0.35, 0]))
            x_cursor += s.width
        total_lbl = annotation("= the whole wait", font_size=22, color=INK)
        total_lbl.move_to([0.2, -0.35, 0], aligned_edge=LEFT)
        self.play(*seg_moves, FadeOut(seg_lbls, shift=DOWN * 0.2),
                  run_time=1.4, rate_func=ease_inout)
        self.play(FadeIn(total_lbl, shift=LEFT * 0.2), run_time=0.5,
                  rate_func=ease_out)
        self.wait(0.8)

        new_cap = self.caption("all three short at once?\nalmost never")
        self.play(FadeOut(cap), FadeIn(new_cap), run_time=0.6)
        cap = new_cap
        self.wait(0.8)

        # so the limit starts at zero and bumps: draw the red target
        xs = [T_MAX * i / 300 for i in range(301)]
        curve = chart.curve(xs, gamma_pdf(R, 1 / LAM, xs))
        self.play(Create(curve),
                  FadeOut(VGroup(mini_ax, mini_curve, one_lbl),
                          shift=DOWN * 0.4),
                  FadeOut(segs, shift=DOWN * 0.4),
                  FadeOut(total_lbl, shift=DOWN * 0.4),
                  run_time=1.4)
        self.bring_to_front(curve)    # stairs will visibly fill INTO it
        self.bring_to_front(mark)
        target_lbl = annotation("the target", font_size=26, color=RED)
        target_lbl.move_to([SHORT_SAFE_LEFT, 1.2, 0], aligned_edge=UP + LEFT)
        self.play(FadeIn(target_lbl, shift=UP * 0.2), run_time=0.5,
                  rate_func=ease_out)
        new_cap = self.caption("so it starts at zero\nand bumps at 2 hours")
        self.play(FadeOut(cap), FadeIn(new_cap), run_time=0.6)
        cap = new_cap
        self.wait(1.2)

        # ---- 5. MOVE — shrink Δt: the staircase melts into the curve --------
        new_cap = self.caption("check twice as often —\nsmaller chance each")
        self.play(FadeOut(cap), FadeIn(new_cap), run_time=0.6)
        cap = new_cap
        self.wait(0.3)
        self.play(Transform(bars,
                            chart.hist_bars(staircase_densities(1 / 4))),
                  Transform(readout, self.readout(readout_text(1 / 4))),
                  run_time=2.0, rate_func=ease_inout)
        self.wait(1.0)

        new_cap = self.caption("finer steps —\nsame bump")
        self.play(FadeOut(cap), FadeIn(new_cap), run_time=0.6)
        cap = new_cap
        for dt, rt, hold in ((1 / 8, 1.3, 0.6), (1 / 16, 1.0, 0.8)):
            self.play(Transform(bars,
                                chart.hist_bars(staircase_densities(dt))),
                      Transform(readout, self.readout(readout_text(dt))),
                      run_time=rt, rate_func=ease_inout)
            self.wait(hold)

        # ---- 6. PAYOFF -------------------------------------------------------
        new_cap = self.caption("the staircase melts\ninto the gamma")
        self.play(FadeOut(cap), FadeIn(new_cap), run_time=0.7)
        cap = new_cap
        self.wait(0.4)
        self.play(Indicate(curve, color=YELLOW, scale_factor=1.05),
                  run_time=1.4)
        note = self.note("three waits, one shape", cap)
        self.play(FadeIn(note, shift=UP * 0.15), run_time=0.6,
                  rate_func=ease_out)
        self.wait(2.2)

        # ---- 7. RECAP ---------------------------------------------------------
        self.end_card("one wait: a slope.\nthree waits: a bump.",
                      kicker="negative binomial → gamma", hold=3.2)
