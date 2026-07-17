"""Empirical CDF -> true CDF: the Glivenko-Cantelli picture (9:16 short).

Reworked step-by-step build: five concrete draws rain onto the axis, the
staircase is constructed ONE JUMP AT A TIME (each data point lifts the
stairs by exactly 1/n — the first jump is walked slowly with a "+1/5"
label), then the sample grows 5 -> 20 -> 80 -> 320. The yellow segment IS
the worst miss D = max|F-hat − F|; it moves and shrinks at every stage, and
a mid-video zoom shows the mechanism: tiny 1/n steps mean one point can
barely move the picture, so the stairs hug the curve.

Math check (seed 42, nested slices, 301-point grid on [-3, 3]):
    first 5 draws sorted: -1.951 -1.040 0.305 0.750 0.941
    n=5    D=0.2461  at x=-1.020   (F-hat 0.400 vs F 0.154)
    n=20   D=0.1271  at x=+1.140   (F-hat 1.000 vs F 0.873)
    n=80   D=0.1019  at x=+0.880   (F-hat 0.912 vs F 0.811)
    n=320  D=0.0585  at x=+0.500   (F-hat 0.750 vs F 0.691)
All 320 draws lie inside [-3, 3] (min -2.567, max +2.914).

Render:  tools/render.sh ecdf_staircase          (draft, 480x854@15)
Check:   uv run python tools/frames.py ecdf_staircase
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import numpy as np
from manim import (DOWN, UP, Create, Dot, FadeIn, FadeOut, Flash, Line,
                   Transform, VGroup, rate_functions)

from lib.base import (
    SHORT_CHART_BASELINE,
    SHORT_CHART_HEIGHT,
    SHORT_CHART_WIDTH,
    BrandShortScene,
    use_portrait,
)
from lib.brand import BLUE, RED, YELLOW, annotation
from lib.charts import ContinuousChart
from lib.pmf import ecdf, normal_cdf

use_portrait()   # MUST run at import time, before the class body

# BEATS (cumulative; estimates until draft-verified):
#   0.0  title card
#   4.6  setup: axis + red truth curve, labeled
#   9.6  step 1a: five draws rain onto the axis
#  12.6  step 1b: FIRST jump, slow, "+1/5" label
#  16.3  step 1c: jumps 2-5, accelerating
#  20.7  step 1d: "the data's guess" lands
#  22.8  worst miss: yellow gap segment
#  25.8  n=20: steps and miss shrink
#  29.2  n=80: one point barely moves it
#  32.3  mechanism zoom: tiny steps hug the curve
#  37.7  payoff: n=320, flash on the gap
#  43.5  recap: n -> inf, miss -> 0
#  46.4  end card; ends ~53.5

SEED = 42
N_TOTAL = 320
GRID = np.linspace(-3.0, 3.0, 301)   # ONE fixed grid -> clean Transforms

SAMPLES = np.random.default_rng(SEED).normal(0.0, 1.0, N_TOTAL)
FIRST5 = np.sort(SAMPLES[:5])
F_TRUE = np.array(normal_cdf(0.0, 1.0, GRID))


def _stage(n):
    """(n, ecdf values on GRID, worst gap D, x / lo / hi of the gap)."""
    fh = np.array(ecdf(SAMPLES[:n], GRID))
    gap = np.abs(fh - F_TRUE)
    i = int(np.argmax(gap))
    return {"n": n, "fh": fh, "d": gap[i], "x": GRID[i],
            "lo": min(fh[i], F_TRUE[i]), "hi": max(fh[i], F_TRUE[i])}


STAGES = {n: _stage(n) for n in (5, 20, 80, 320)}


def _partial5(k):
    """Staircase after the first k of the 5 sorted draws, still over 5 —
    each point contributes exactly one 1/5 jump."""
    return np.searchsorted(FIRST5[:k], GRID, side="right") / 5.0


class ECDFStaircase(BrandShortScene):
    # ---- small helpers -------------------------------------------------------
    def _readout_text(self, st):
        step = f"1/{st['n']} ≈ {1 / st['n']:.2f}" if st["n"] < 300 \
            else f"1/{st['n']} ≈ {1 / st['n']:.3f}"
        return f"n     {st['n']}\nstep  {step}\nmiss  {st['d']:.2f}"

    def construct(self):
        # 1. HOOK
        self.title_card("can raw data redraw the truth?",
                        "one point at a time", hold=1.5)
        self.add_watermark()

        # 2. SETUP — y is probability (a CDF runs 0 -> 1). The chart is the
        # anchor object: it survives every beat until the end card.
        chart = ContinuousChart(-3, 3, y_max=1.0,
                                width=SHORT_CHART_WIDTH,
                                baseline=SHORT_CHART_BASELINE,
                                height=SHORT_CHART_HEIGHT)
        axis_m = chart.axis(ticks=[-3, -2, -1, 0, 1, 2, 3])
        stage, limit_lbl = self.stage_label("stairs of data", "the truth")
        self.play(FadeIn(axis_m, shift=UP * 0.25), FadeIn(stage),
                  run_time=0.9, rate_func=rate_functions.ease_out_cubic)

        cap = self.caption("the red curve is the truth")
        self.play(FadeIn(cap), run_time=0.5)
        truth = chart.curve(GRID, F_TRUE)
        self.play(Create(truth), run_time=1.6)
        truth_lbl = annotation("the truth", font_size=24, color=RED)
        truth_lbl.move_to([chart.x_of(1.9), chart.y_of(0.32), 0])
        self.play(FadeIn(truth_lbl, shift=UP * 0.2), FadeIn(limit_lbl),
                  run_time=0.6)
        self.wait(1.3)

        # 3a. STEP 1 — five concrete draws rain onto the axis.
        cap2 = self.caption("grab five random draws")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        dots5 = VGroup(*[Dot([chart.x_of(v), chart.baseline, 0],
                             radius=0.055, color=BLUE)
                         for v in SAMPLES[:5]])
        readout = self.readout("n     5\nstep  1/5 ≈ 0.20")
        self.play(FadeIn(dots5, shift=DOWN * 0.5, lag_ratio=0.18),
                  FadeIn(readout),
                  run_time=1.4, rate_func=rate_functions.ease_out_cubic)
        self.wait(1.0)

        # 3b. The FIRST jump, slow and complete: one point = one 1/5 step.
        cap2 = self.caption("each point lifts the\nstairs by one fifth")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        stairs = chart.curve(GRID, _partial5(1), color=BLUE, stroke_width=5)
        self.play(Create(stairs), run_time=1.5)
        self.bring_to_front(truth)   # the staircase hugs INTO the outline
        plus_lbl = annotation("+1/5", font_size=24, color=BLUE)
        plus_lbl.move_to([chart.x_of(-1.45), chart.y_of(0.32), 0])
        self.play(FadeIn(plus_lbl, shift=UP * 0.2), run_time=0.5)
        self.wait(1.1)

        # 3c. Jumps 2-5, accelerating — the readout's 1/5 is doing the work.
        run_times = [0.9, 0.75, 0.6, 0.55]
        waits = [0.4, 0.3, 0.25, 0.6]
        for j, k in enumerate(range(2, 6)):
            anims = [Transform(stairs,
                               chart.curve(GRID, _partial5(k),
                                           color=BLUE, stroke_width=5))]
            if k == 3:   # retire the jump label before the pace picks up
                anims.append(FadeOut(plus_lbl, shift=UP * 0.3))
            self.play(*anims, run_time=run_times[j])
            self.wait(waits[j])

        cap2 = self.caption("the blue stairs are\nthe data's guess")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(1.5)

        # 3d. The worst miss — the ONE yellow shape: the widest gap between
        # the guess and the truth. It is the object the video measures.
        st = STAGES[5]
        cap2 = self.caption("yellow = the worst miss")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        gap_seg = Line([chart.x_of(st["x"]), chart.y_of(st["lo"]), 0],
                       [chart.x_of(st["x"]), chart.y_of(st["hi"]), 0],
                       color=YELLOW, stroke_width=7)
        new_read = self.readout(self._readout_text(st))
        self.play(Create(gap_seg), FadeOut(readout), FadeIn(new_read),
                  run_time=0.8)
        readout = new_read
        self.bring_to_front(gap_seg)
        self.wait(1.7)

        # 4. GROW THE SAMPLE — nested draws, so stairs refine, never
        # reshuffle. Each stage: rain the new points, morph the staircase,
        # move + shrink the yellow miss.
        batches = {}
        specs = [(20, 5, 0.045, 0.8, 0.06,
                  "20 draws: steps and\nmiss both shrink", 1.2),
                 (80, 20, 0.035, 0.6, 0.025,
                  "80 draws: one point\nbarely moves it", 0.9)]
        for n, prev, rad, opac, lag, cap_text, hold in specs:
            st = STAGES[n]
            cap2 = self.caption(cap_text)
            self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
            cap = cap2
            batch = VGroup(*[Dot([chart.x_of(v), chart.baseline, 0],
                                 radius=rad, color=BLUE, fill_opacity=opac)
                             for v in SAMPLES[prev:n]])
            batches[n] = batch
            new_read = self.readout(self._readout_text(st))
            self.play(Transform(stairs,
                                chart.curve(GRID, st["fh"],
                                            color=BLUE, stroke_width=5)),
                      Transform(gap_seg,
                                Line([chart.x_of(st["x"]),
                                      chart.y_of(st["lo"]), 0],
                                     [chart.x_of(st["x"]),
                                      chart.y_of(st["hi"]), 0],
                                     color=YELLOW, stroke_width=7)),
                      FadeIn(batch, shift=DOWN * 0.45, lag_ratio=lag),
                      FadeOut(readout), FadeIn(new_read),
                      run_time=1.6)
            readout = new_read
            self.bring_to_front(truth, gap_seg)
            self.wait(hold)

        # 5. MECHANISM ZOOM — the steps are 1/80 tall now: one point can
        # barely move the picture, so the stairs sit tight on the curve.
        st = STAGES[80]
        cap2 = self.caption("zoom in: tiny steps\nhug the curve")
        # retire the curve label BEFORE the art grows over it
        self.play(FadeOut(cap), FadeIn(cap2),
                  FadeOut(truth_lbl, shift=UP * 0.2), run_time=0.6)
        cap = cap2
        fp = np.array([chart.x_of(st["x"]),
                       chart.y_of((st["lo"] + st["hi"]) / 2), 0])
        zoomers = [axis_m, truth, stairs, gap_seg,
                   dots5, batches[20], batches[80]]
        self.play(*[m.animate.scale(1.9, about_point=fp) for m in zoomers],
                  run_time=1.3, rate_func=rate_functions.ease_in_out_sine)
        self.wait(1.7)
        self.play(*[m.animate.scale(1 / 1.9, about_point=fp)
                    for m in zoomers],
                  run_time=1.0, rate_func=rate_functions.ease_in_out_sine)
        self.wait(0.2)

        # 6. PAYOFF — 320 draws land as a downpour; the flash on the miss
        # is the video's single emphasis effect.
        st = STAGES[320]
        cap2 = self.caption("320 draws: the stairs\nbecome the truth")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        batch = VGroup(*[Dot([chart.x_of(v), chart.baseline, 0],
                             radius=0.03, color=BLUE, fill_opacity=0.5)
                         for v in SAMPLES[80:320]])
        new_read = self.readout(self._readout_text(st))
        self.play(Transform(stairs,
                            chart.curve(GRID, st["fh"],
                                        color=BLUE, stroke_width=5)),
                  Transform(gap_seg,
                            Line([chart.x_of(st["x"]),
                                  chart.y_of(st["lo"]), 0],
                                 [chart.x_of(st["x"]),
                                  chart.y_of(st["hi"]), 0],
                                 color=YELLOW, stroke_width=7)),
                  FadeIn(batch, shift=DOWN * 0.4, lag_ratio=0.004),
                  FadeOut(readout), FadeIn(new_read),
                  run_time=1.7)
        readout = new_read
        self.bring_to_front(truth, gap_seg)
        self.play(Flash(np.array([chart.x_of(st["x"]),
                                  chart.y_of((st["lo"] + st["hi"]) / 2), 0]),
                        color=YELLOW, flash_radius=0.5), run_time=0.8)
        note = self.note("worst miss → 0", cap)
        self.play(FadeIn(note), run_time=0.5)
        self.wait(2.2)

        # 7. RECAP — the readout goes to the limit, then the end card.
        cap2 = self.caption("keep going: the miss\nmelts toward zero")
        end_read = self.readout("n     → ∞\nstep  → 0\nmiss  → 0")
        self.play(FadeOut(cap), FadeIn(cap2), FadeOut(note),
                  FadeOut(readout), FadeIn(end_read), run_time=0.7)
        self.wait(2.2)

        self.end_card("enough data redraws\nthe truth by itself.",
                      kicker="empirical cdf → true cdf", hold=3.0)
