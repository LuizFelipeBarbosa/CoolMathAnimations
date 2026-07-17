"""Random walk -> heat equation (9:16 portrait short) — reworked.

One concrete story: 300 walkers on a street, each flipping a coin every
second. We first ZOOM IN and walk ONE walker (the yellow bead on the
street line) through its actual first three flips — left, right, left
(seed 3, walker 3) — slowly. Then rewind, release all 300 at once, and
show the MECHANISM beat at the zoomed scale: at every spot half the crowd
steps left and half steps right (t=1: 152/148), so peaks split and the
middle refills (t=2: 82/134/84) — the discrete heat equation smoothing.
Then the street stretches out to ±48, the density chart fades in below,
and t runs 16 → 64 → 256: the blue bins fill the red heat kernel
N(0, √t). One walker is chaos; the crowd obeys a law.

Anchors: the street line survives every beat (it stretches at the zoom-
out), and the yellow walker bead rides it from the first flip to the
payoff Flash.

# BEATS (cumulative; draft-verified 2026-07-13 against frames, 56.2s):
#    0.0  title card
#    4.7  setup: zoomed street −4..4; walker appears 6.7 (cap1)
#    9.0  flips: cap2; flip1 lbl 10.6, hop 11.4; flip2 13.2; flip3 15.2
#   16.6  release: cap3; crowd pours in 18.2–19.6
#   20.7  mechanism: cap4; t=1 split 21.9–23.5
#   24.6  t=2 middle refills (cap5); t=3, t=4 quick 27.3–29.7
#   29.7  zoom out: cap6; street stretches 30.3–32.1; legend 32.1
#   33.0  t=16: bins rise 33.0–34.6; cap7 35.1; curve drawn 35.7–36.9
#   38.1  t=64: cap8, transform 38.7–40.3
#   41.1  t=256: transform 41.1–42.7
#   43.7  payoff: cap9; Flash 44.8; Indicate 46.2; note 47.2
#   49.3  end card; ends 56.2

Render:  tools/render.sh walk_heat
Check:   uv run python tools/frames.py walk_heat
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from manim import DOWN, LEFT, UP, Create, Dot, FadeIn, FadeOut, Flash, \
    GrowFromCenter, Indicate, LaggedStart, Line, Transform, VGroup, \
    rate_functions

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
from lib.pmf import normal_pdf, random_walk_pmf
from lib.walks import walker_positions

use_portrait()   # MUST run at import time, before the class body

N_WALKERS = 300
SEED = 3
RECORD_TS = [1, 2, 3, 4, 16, 64, 256]   # zoomed steps, then the long run
TRACKED = 3                   # the yellow walker: steps −1, 0, −1 … 12

X_LIM = 48                    # lattice window; max |pos| at t=256 is 46
SITES = list(range(-X_LIM, X_LIM + 1, 2))   # 49 even sites = 49 bins
Y_MAX = 0.105                 # t=16 bin peak 0.0982, kernel peak 0.0997

STREET_Y = 0.6                # the street line — the anchor, both scales
BAND_LO, BAND_HI = 0.75, 1.6  # crowd strip above the street
DOT_R = 0.035
ZOOM_UNIT = 0.75              # zoomed-in scale: 1 step = 0.75 screen units


def band_y(i):
    """Deterministic vertical jitter — walker i always keeps its lane."""
    return BAND_LO + (BAND_HI - BAND_LO) * ((i * 0.61803398875) % 1.0)


def jit_x(i, amount):
    """Fixed per-walker horizontal jitter so piles read as crowds."""
    return amount * (2.0 * ((i * 0.75487766625) % 1.0) - 1.0)


def readout_text(t):
    """Two lines, ≤26 mono chars each — the portrait readout budget."""
    s = t ** 0.5
    spread = f"{s:.0f}" if s == int(s) else f"{s:.1f}"
    return (f"time: {t} s\n"
            f"spread √t ≈ {spread}")


class WalkHeat(BrandShortScene):
    def construct(self):
        # 1. HOOK ----------------------------------------------------------
        self.title_card("why does randomness\nspread like heat?",
                        "300 walkers, one coin each", hold=1.6)
        self.add_watermark()

        # Chart owns the FULL-scale x-map; the zoomed scale is ZOOM_UNIT.
        chart = ContinuousChart(-X_LIM - 1, X_LIM + 1, Y_MAX,
                                width=SHORT_CHART_WIDTH,
                                baseline=SHORT_CHART_BASELINE,
                                height=SHORT_CHART_HEIGHT)

        def zoom_x(p):
            return p * ZOOM_UNIT

        def full_x(p):
            return chart.x_of(p)

        def crowd_at(positions, xmap, jitter):
            """The 299 blue walkers (TRACKED is a standalone yellow bead).
            Same dots in the same order every stage, so Transform morphs
            walker i to its own next position."""
            g = VGroup()
            for i, p in enumerate(positions):
                if i == TRACKED:
                    continue
                g.add(Dot([xmap(p) + jit_x(i, jitter), band_y(i), 0],
                          radius=DOT_R, color=BLUE,
                          fill_opacity=0.8, stroke_width=0))
            return g

        def bin_densities(t):
            """Mass of each 2-wide bin (one even site each) per unit x."""
            return [p / 2 for p in random_walk_pmf(t, SITES)]

        records = walker_positions(N_WALKERS, RECORD_TS, SEED)
        rec = dict(zip(RECORD_TS, records))

        # 2. SETUP — zoomed street, one yellow walker ------------------------
        street = Line([zoom_x(-4.7), STREET_Y, 0], [zoom_x(4.7), STREET_Y, 0],
                      color=INK, stroke_width=3)
        zoom_ticks = VGroup()
        for k in range(-4, 5):
            tick = annotation(str(k), font_size=16, color=INK)
            tick.move_to([zoom_x(k), STREET_Y - 0.32, 0])
            zoom_ticks.add(tick)
        stage, limit_lbl = self.stage_label("random walkers",
                                            limit="heat equation")
        self.play(Create(street), FadeIn(zoom_ticks, shift=UP * 0.2),
                  FadeIn(stage), FadeIn(limit_lbl),
                  run_time=1.2, rate_func=rate_functions.ease_out_cubic)
        self.wait(0.8)

        ydot = Dot([zoom_x(0), STREET_Y, 0], radius=0.085, color=YELLOW,
                   fill_opacity=1.0, stroke_width=0)
        readout = self.readout(readout_text(0))
        cap = self.caption("one walker starts\nat zero")
        self.play(GrowFromCenter(ydot), FadeIn(readout), FadeIn(cap),
                  run_time=1.0)
        self.wait(1.3)

        # 3. STEP 1 — walk ONE walker's first flips, slowly ------------------
        cap2 = self.caption("every second,\none coin flip")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.7)
        self.wait(0.9)

        flip_lbl = None
        pos = 0
        flips = [rec[1][TRACKED] - 0,
                 rec[2][TRACKED] - rec[1][TRACKED],
                 rec[3][TRACKED] - rec[2][TRACKED]]   # −1, +1, −1 (seed 3)
        hop_times = [0.9, 0.7, 0.6]
        lbl_times = [0.5, 0.4, 0.4]
        holds = [0.9, 0.5, 0.8]
        for k, (d, ht, lt, hd) in enumerate(
                zip(flips, hop_times, lbl_times, holds), start=1):
            word = "left  ←" if d < 0 else "right →"
            new_lbl = annotation(f"flip {k}: {word}", font_size=26, color=INK)
            new_lbl.move_to([0, -0.6, 0])
            if flip_lbl is None:
                flip_lbl = new_lbl
                self.play(FadeIn(flip_lbl, shift=UP * 0.2), run_time=lt)
                self.wait(0.3)
            else:
                self.play(FadeOut(flip_lbl), FadeIn(new_lbl), run_time=lt)
                flip_lbl = new_lbl
            pos += d
            self.play(ydot.animate(path_arc=1.9 * d)
                      .move_to([zoom_x(pos), STREET_Y, 0]),
                      Transform(readout, self.readout(readout_text(k))),
                      run_time=ht, rate_func=rate_functions.ease_in_out_sine)
            self.wait(hd)

        # 4. RELEASE — rewind, all 300 at once --------------------------------
        cap3 = self.caption("again — all 300,\nsame coin rule")
        self.play(FadeOut(cap2), FadeIn(cap3), run_time=0.7)
        self.play(ydot.animate.move_to([zoom_x(0), STREET_Y, 0]),
                  Transform(readout, self.readout(readout_text(0))),
                  FadeOut(flip_lbl, shift=DOWN * 0.3),
                  run_time=0.9, rate_func=rate_functions.ease_in_out_sine)
        dots = crowd_at([0] * N_WALKERS, zoom_x, jitter=0.22)
        self.play(LaggedStart(*[FadeIn(d, shift=UP * 0.25) for d in dots],
                              lag_ratio=0.003),
                  run_time=1.4, rate_func=rate_functions.ease_out_cubic)
        self.bring_to_front(ydot)
        self.wait(1.1)

        # 5. MECHANISM — half left, half right = smoothing --------------------
        cap4 = self.caption("at every spot:\nhalf left, half right")
        self.play(FadeOut(cap3), FadeIn(cap4), run_time=0.7)
        self.wait(0.5)
        self.play(Transform(dots, crowd_at(rec[1], zoom_x, 0.22)),
                  ydot.animate.move_to([zoom_x(rec[1][TRACKED]), STREET_Y, 0]),
                  Transform(readout, self.readout(readout_text(1))),
                  run_time=1.6, rate_func=rate_functions.ease_in_out_sine)
        self.wait(1.1)

        cap5 = self.caption("peaks split, the\nmiddle fills back in")
        self.play(FadeOut(cap4), FadeIn(cap5), run_time=0.6)
        self.play(Transform(dots, crowd_at(rec[2], zoom_x, 0.22)),
                  ydot.animate.move_to([zoom_x(rec[2][TRACKED]), STREET_Y, 0]),
                  Transform(readout, self.readout(readout_text(2))),
                  run_time=1.2, rate_func=rate_functions.ease_in_out_sine)
        self.wait(0.9)
        for t, rt, hd in [(3, 0.8, 0.3), (4, 0.7, 0.6)]:
            self.play(Transform(dots, crowd_at(rec[t], zoom_x, 0.22)),
                      ydot.animate.move_to([zoom_x(rec[t][TRACKED]),
                                            STREET_Y, 0]),
                      Transform(readout, self.readout(readout_text(t))),
                      run_time=rt, rate_func=rate_functions.ease_in_out_sine)
            self.wait(hd)

        # 6. ZOOM OUT — the street stretches, the chart appears ---------------
        cap6 = self.caption("zoom out.\nlet it run.")
        self.play(FadeOut(cap5), FadeIn(cap6), run_time=0.6)
        full_street = Line([full_x(-X_LIM - 1), STREET_Y, 0],
                           [full_x(X_LIM + 1), STREET_Y, 0],
                           color=INK, stroke_width=3)
        axis = chart.axis(ticks=[-40, -20, 0, 20, 40])
        bars = chart.hist_bars([0.0] * len(SITES))   # hairlines, rise at t=16
        yellow_lbl = annotation("yellow = one walker",
                                font_size=24, color=INK)
        yellow_lbl.move_to([SHORT_SAFE_LEFT, 0.35, 0], aligned_edge=UP + LEFT)
        self.play(Transform(street, full_street),
                  FadeOut(zoom_ticks, shift=DOWN * 0.3),
                  FadeIn(axis), FadeIn(bars),
                  Transform(dots, crowd_at(rec[4], full_x, 0.09)),
                  ydot.animate.move_to([full_x(rec[4][TRACKED]), STREET_Y, 0]),
                  run_time=1.8, rate_func=rate_functions.ease_in_out_sine)
        self.bring_to_front(ydot)
        self.play(FadeIn(yellow_lbl, shift=UP * 0.2), run_time=0.5)
        self.wait(0.4)

        # 7. RUN — t = 16: bins rise, the red heat kernel lands ---------------
        xs = [-X_LIM + 2 * X_LIM * i / 240 for i in range(241)]
        self.play(Transform(dots, crowd_at(rec[16], full_x, 0.09)),
                  Transform(bars, chart.hist_bars(bin_densities(16))),
                  ydot.animate.move_to([full_x(rec[16][TRACKED]),
                                        STREET_Y, 0]),
                  Transform(readout, self.readout(readout_text(16))),
                  run_time=1.6, rate_func=rate_functions.ease_in_out_sine)
        self.bring_to_front(ydot)
        self.wait(0.5)

        cap7 = self.caption("red curve: how\nheat spreads")
        curve = chart.curve(xs, normal_pdf(0, 4.0, xs))
        red_lbl = annotation("red curve = heat's\nspreading law",
                             font_size=24, color=RED)
        red_lbl.next_to(yellow_lbl, DOWN, buff=0.3)
        red_lbl.align_to(yellow_lbl, LEFT)
        self.play(FadeOut(cap6), FadeIn(cap7), run_time=0.6)
        self.play(Create(curve), FadeIn(red_lbl), run_time=1.2)
        self.bring_to_front(curve)
        self.bring_to_front(ydot)
        self.wait(1.2)

        # 8. RUN — t = 64, 256: the bins fill the kernel ----------------------
        cap8 = self.caption("the crowd spreads\nlike heat")
        self.play(FadeOut(cap7), FadeIn(cap8), run_time=0.6)
        for t, hd in [(64, 0.8), (256, 1.0)]:
            sigma = t ** 0.5
            self.play(Transform(dots, crowd_at(rec[t], full_x, 0.09)),
                      Transform(bars, chart.hist_bars(bin_densities(t))),
                      Transform(curve, chart.curve(xs, normal_pdf(0, sigma,
                                                                  xs))),
                      ydot.animate.move_to([full_x(rec[t][TRACKED]),
                                            STREET_Y, 0]),
                      Transform(readout, self.readout(readout_text(t))),
                      run_time=1.6, rate_func=rate_functions.ease_in_out_sine)
            self.bring_to_front(curve)
            self.bring_to_front(ydot)
            self.wait(hd)

        # 9. PAYOFF -----------------------------------------------------------
        cap9 = self.caption("one walker: random.\nthe crowd: a law")
        self.play(FadeOut(cap8), FadeIn(cap9), run_time=0.7)
        self.wait(0.4)
        self.play(Flash(ydot, color=YELLOW, flash_radius=0.35), run_time=0.9)
        self.wait(0.5)
        self.play(Indicate(curve, color=RED, scale_factor=1.02), run_time=1.0)
        note = self.note("chaos averages out", cap9)
        self.play(FadeIn(note, shift=UP * 0.2), run_time=0.5)
        self.wait(1.6)

        self.end_card("heat is just crowds\nof random walks.",
                      kicker="walk → heat equation", hold=2.8)
