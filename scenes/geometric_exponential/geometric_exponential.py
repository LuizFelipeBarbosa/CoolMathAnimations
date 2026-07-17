"""Geometric -> Exponential (9:16 portrait short).

A bus comes about once an hour. Cut time into slices and check each one:
with Δt-hour slices each check wins with p = λ·Δt (λ = 1 per hour), so the
wait is a geometric staircase of halves — 1 in 2, 1 in 4, 1 in 8. Cut every
slice in half and the chance halves with it, so the AVERAGE wait never
moves (exactly 1/λ = 1 hour at every Δt — verified); the staircase just
grows finer steps until its edge is the smooth curve e^(-t).

Every stage is drawn on ONE fixed 80-bin grid (width 1/16 over [0, 5]):
a coarse geometric has constant density inside each Δt interval, so
spreading each interval's mass evenly over its fine bins reproduces the
coarse staircase exactly — and hist_bars always yields 80 rects, keeping
Transform(bars, new_bars) safe across stages. The slow first-experiment
walk animates SLICES of that same 80-rect group (8 fine rects grow as one
coarse bar), then the group is re-added whole so later Transforms are clean.

Portrait notes: at SHORT_CHART_WIDTH the 80 fine bins are ~0.09 units,
below hist_bars' 0.1 stroke threshold, so the stairs read as a solid blue
silhouette — the coarse-Δt steps still show because the density itself is
piecewise constant; the slice GRID (hairlines) carries the "slices" idea.
Curve/marker labels live in the mid-band pocket (y ≈ 0..1.4), never right
of x=3.2 below y=0.

Render:  tools/render.sh geometric_exponential
Check:   uv run python tools/frames.py geometric_exponential
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from manim import (DOWN, LEFT, UP, Create, FadeIn, FadeOut, GrowFromEdge,
                   Indicate, LaggedStart, Line, Transform, VGroup)

from lib.base import (
    SHORT_CHART_BASELINE,
    SHORT_CHART_HEIGHT,
    SHORT_CHART_WIDTH,
    SHORT_SAFE_LEFT,
    BrandShortScene,
    use_portrait,
)
from lib.brand import INK, LINE, RED, YELLOW, annotation
from lib.charts import ContinuousChart
from lib.pmf import bin_density, exponential_pdf, geometric

use_portrait()   # MUST run at import time, before the class body

# BEATS (draft-verified against 854p15 frames, 57.5s total):
#   0.0  title card: "when's the bus coming?"
#   5.3  setup: axis + caption land ~7.2; yellow avg marker lands ~9.0
#  11.4  slices: 30-min grid lands ~12.7, readout ~13.3
#  16.2  step 1 SLOW: bar one grows (done ~18.1), "1 in 2" at ~18.6
#  20.0  bar two "miss once" (~21.6), bar three "1 in 8" (~23.7)
#  24.6  rule caption; rest of the staircase fills 25.3-26.9
#  29.3  MECHANISM: midlines land ~30.3, bars morph to dt=1/4
#        31.1-32.9, note "the average never moves" ~34.3
#  36.4  accelerate: grid retires, dt=1/8 at ~38.2, 1/16 at ~39.8
#  40.7  payoff: curve traced 41.4-43.3, e^(-t) label ~43.8,
#        yellow Indicate 44.5-45.6
#  47.4  recap caption + readout -> end card at 50.9; ends 57.5

LAM = 1                      # buses per hour; mean wait = 1/λ = 1 h exactly
T_MAX = 5                    # hours shown
Y_MAX = 1.1                  # peak density is exactly 1.0 at every stage
DT_STAGES = [1 / 2, 1 / 4, 1 / 8, 1 / 16]   # the ONE thing that moves

N_FINE = 80                  # fixed fine grid: 80 bins of width 1/16
EDGES = [i / 16 for i in range(N_FINE + 1)]
FINE_MIDS = [(i + 0.5) / 16 for i in range(N_FINE)]
PER_COARSE = 8               # fine bins per dt=1/2 slice (for the slow walk)

# Mid-band pocket (between caption and chart top) for the marker label —
# hand-placed art labels are allowed here, never below y = 0 on the right
# where shorts-player icons live.
POCKET_TOP_Y = 1.4


def staircase_densities(dt):
    """The geometric wait rendered on the fixed fine grid.

    P(first success on check k) = (1-p)^(k-1)·p with p = λ·Δt lands in the
    interval [(k-1)Δt, kΔt); its density there is constant, so splitting the
    mass evenly across that interval's fine bins is exact, not approximate.
    """
    ks = range(1, int(T_MAX / dt) + 1)
    probs = geometric(LAM * dt, ks)
    per_fine = round(dt * 16)            # fine bins per coarse interval
    weights = [probs[int(t // dt)] / per_fine for t in FINE_MIDS]
    return bin_density(FINE_MIDS, EDGES, weights=weights)


def readout_text(dt):
    """Live parameters, aligned mono rows — the avg row NEVER changes."""
    minutes = 60 * dt
    n = int(1 / dt)
    return (f"slice  {minutes:g} min\n"
            f"chance 1 in {n}\n"
            f"avg    1 hour")


class GeometricExponential(BrandShortScene):
    def construct(self):
        # 1. HOOK
        self.title_card("when's the\nbus coming?", "one an hour, on average",
                        hold=1.8)
        self.add_watermark()

        # 2. SETUP — the axis is the anchor: your wait, in hours. The one
        #    yellow shape marks the average wait; it will refuse to move.
        stage, limit_lbl = self.stage_label("geometric", "exponential")
        self.play(FadeIn(stage), FadeIn(limit_lbl), run_time=0.6)

        chart = ContinuousChart(0, T_MAX, Y_MAX,
                                width=SHORT_CHART_WIDTH,
                                baseline=SHORT_CHART_BASELINE,
                                height=SHORT_CHART_HEIGHT)
        cap = self.caption("your wait for the\nbus, in hours")
        self.play(Create(chart.axis(ticks=[0, 1, 2, 3, 4, 5])),
                  FadeIn(cap), run_time=1.3)
        self.wait(0.9)

        mean_tick = chart.marker(1 / LAM, YELLOW)   # mean wait t = 1
        mean_lbl = annotation("yellow mark =\naverage wait: 1 hour",
                              font_size=24, color=INK)
        mean_lbl.move_to([SHORT_SAFE_LEFT, POCKET_TOP_Y, 0],
                         aligned_edge=UP + LEFT)
        self.play(GrowFromEdge(mean_tick, DOWN),
                  FadeIn(mean_lbl, shift=UP * 0.2), run_time=0.9)
        self.wait(2.4)

        # 3a. SLICES — cut time into 30-minute slices (hairline grid).
        cap2 = self.caption("cut time into\n30-minute slices")
        grid = VGroup(*[
            Line([chart.x_of(x), chart.y_of(0), 0],
                 [chart.x_of(x), chart.y_of(1.05), 0],
                 stroke_color=LINE, stroke_width=2)
            for x in [0.5 * i for i in range(1, 10)]
        ])
        self.play(FadeOut(cap), FadeIn(cap2),
                  LaggedStart(*[Create(g) for g in grid], lag_ratio=0.06),
                  run_time=1.3)
        cap = cap2
        readout = self.readout(readout_text(DT_STAGES[0]))
        self.play(FadeIn(readout, shift=UP * 0.2), run_time=0.6)
        self.wait(2.6)

        # 3b. STEP ONE, SLOW — the first experiment, slice by slice.
        #     bars is the full fixed 80-rect group; the walk animates
        #     slices of it so later Transforms stay submobject-safe.
        bars = chart.hist_bars(staircase_densities(DT_STAGES[0]))
        cap2 = self.caption("half the time it\ncomes in slice one")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.play(*[GrowFromEdge(r, DOWN) for r in bars[:PER_COARSE]],
                  run_time=1.5)
        # Bar labels hang to the upper-right of their bar so they clear the
        # taller neighbor to the left AND stay inside safe-left (x ≥ −3.6).
        lab1 = annotation("1 in 2", font_size=24, color=INK)
        lab1.move_to([-3.5, chart.y_of(1.0) + 0.32, 0], aligned_edge=LEFT)
        self.play(FadeIn(lab1, shift=UP * 0.2), run_time=0.5)
        self.wait(1.3)

        cap2 = self.caption("miss it once,\nthen catch it: 1 in 4")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        lab2 = annotation("1 in 4", font_size=22, color=INK)
        lab2.move_to([chart.x_of(0.78), chart.y_of(0.5) + 0.30, 0],
                     aligned_edge=LEFT)
        self.play(*[GrowFromEdge(r, DOWN)
                    for r in bars[PER_COARSE:2 * PER_COARSE]],
                  run_time=1.1)
        self.play(FadeIn(lab2, shift=UP * 0.2), run_time=0.4)
        self.wait(0.8)

        lab3 = annotation("1 in 8", font_size=20, color=INK)
        lab3.move_to([chart.x_of(1.28), chart.y_of(0.25) + 0.28, 0],
                     aligned_edge=LEFT)
        self.play(*[GrowFromEdge(r, DOWN)
                    for r in bars[2 * PER_COARSE:3 * PER_COARSE]],
                  FadeIn(lab3, shift=UP * 0.2), run_time=0.9)
        self.wait(0.9)

        # 3c. The rest of the staircase of halves fills in.
        cap2 = self.caption("each slice: half the\nchance of the last")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.play(LaggedStart(*[GrowFromEdge(r, DOWN)
                                for r in bars[3 * PER_COARSE:]],
                              lag_ratio=0.015),
                  run_time=1.6)
        # Re-add the 80 rects as ONE group so Transform(bars, …) is clean.
        self.remove(*bars)
        self.add(bars)
        self.bring_to_front(mean_tick)   # the one yellow, buried under bars
        self.wait(2.0)

        # 4. MECHANISM — cut every slice in half; the chance halves too,
        #    so the average wait is pinned. This is WHY the limit exists.
        cap2 = self.caption("now cut every\nslice in half")
        midlines = VGroup(*[
            Line([chart.x_of(0.25 + 0.5 * i), chart.y_of(0), 0],
                 [chart.x_of(0.25 + 0.5 * i), chart.y_of(1.05), 0],
                 stroke_color=LINE, stroke_width=2)
            for i in range(10)
        ])
        self.play(FadeOut(cap), FadeIn(cap2),
                  LaggedStart(*[Create(m) for m in midlines],
                              lag_ratio=0.06),
                  run_time=1.2)
        cap = cap2
        self.wait(1.0)
        cap2 = self.caption("thinner slice =\nhalf the chance")
        self.play(FadeOut(cap), FadeIn(cap2),
                  Transform(bars,
                            chart.hist_bars(staircase_densities(1 / 4))),
                  Transform(readout, self.readout(readout_text(1 / 4))),
                  *[FadeOut(l, shift=DOWN * 0.2) for l in (lab1, lab2, lab3)],
                  run_time=1.8)
        cap = cap2
        self.bring_to_front(mean_tick)
        self.wait(0.9)
        note = self.note("the average never moves", cap)
        self.play(FadeIn(note, shift=UP * 0.2), run_time=0.6)
        self.wait(2.0)

        # 5. ACCELERATE — same move again, twice as fast each time; the
        #    grid retires (slices too thin to draw) and the steps melt.
        cap2 = self.caption("keep slicing:\nthe steps melt away")
        self.play(FadeOut(cap), FadeIn(cap2), FadeOut(note),
                  FadeOut(grid), FadeOut(midlines), run_time=0.7)
        cap = cap2
        for dt, rt, hold in [(1 / 8, 1.2, 0.5), (1 / 16, 1.0, 0.9)]:
            self.play(Transform(bars,
                                chart.hist_bars(staircase_densities(dt))),
                      Transform(readout, self.readout(readout_text(dt))),
                      run_time=rt)
            self.bring_to_front(mean_tick)
            self.wait(hold)

        # 6. PAYOFF — trace the edge: the smooth curve was hiding in the
        #    stairs. The one yellow emphasis lands on the curve.
        cap2 = self.caption("now trace the edge\nof the staircase")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.7)
        cap = cap2
        xs = [T_MAX * i / 300 for i in range(301)]
        curve = chart.curve(xs, exponential_pdf(LAM, xs))
        self.play(Create(curve), run_time=1.9)
        curve_lbl = annotation("e^(-t)", font_size=28, color=RED)
        curve_lbl.move_to([chart.x_of(2.35), chart.y_of(0.32), 0])
        self.play(FadeIn(curve_lbl, shift=UP * 0.2), run_time=0.5)
        self.wait(0.7)
        note = self.note("the exponential curve", cap)
        self.play(Indicate(curve, color=YELLOW, scale_factor=1.02),
                  FadeIn(note), run_time=1.1)
        self.wait(1.9)

        # 7. RECAP — any slice size, same curve; then the end card.
        cap2 = self.caption("rare thing, random\nwait: always this curve")
        self.play(FadeOut(cap), FadeIn(cap2), FadeOut(note),
                  Transform(readout, self.readout("slice  → 0\n"
                                                  "stairs → curve\n"
                                                  "avg    1 hour")),
                  run_time=0.8)
        self.wait(2.6)

        self.end_card("waiting for\nrare things is\nalways exponential.",
                      kicker="geometric → exponential", hold=3.0)
