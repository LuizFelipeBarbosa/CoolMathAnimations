"""Bernoulli trials -> Poisson process (the limit, watched) — 9:16 short.

Anchor: your phone gets ~3 texts an hour. One hour is chopped into n equal
slots, each holding an independent coin flip with p = λ/n — so the readout
always shows n × p = 3, the mechanism that survives the limit. The first
coarse slotting (n = 12, p = 1/4) is walked slowly: one slot's coin visibly
flips heads and is absorbed into the slot. A close pair of texts that the
coarse grid squashes into one slot is zoomed into and visibly splits at
n = 60. When the grid dissolves, only the random moments remain — a Poisson
process in pure time.

Arrivals: lib.walks.poisson_times(3.0, 1.0, seed=16)
  -> [0.130, 0.560, 0.571, 0.781]; the close pair 0.560/0.571 shares a
  cell at n = 12 and 24 and splits at n = 60; n·p = 3 at every stage
  (checked numerically).

Render:  tools/render.sh bernoulli_poisson
Check:   uv run python tools/frames.py bernoulli_poisson

# BEATS (draft-verified against frames, 58.0s draft):
#   0.0  title card (question readable 1.5-4.2)
#   6.2  setup: hour line + labels; rate label 6.9
#   9.4  four texts land (true times); caption morph 10.7
#  14.0  grid intro: 12 slots
#  16.5  chance beat: 3/12 = 1 in 4
#  19.3  coin appears; flip ~20.5-21.5; heads absorbed 23.3
#  25.7  flip the rest: three slots hit
#  28.7  merge: "2 texts in here" pointer
#  31.6  mechanism: n=24, 24 x 1/8 = 3 (note 32.3)
#  36.7  zoomed into the crowded slot
#  39.1  split at n=60 (zoomed)
#  42.0  zoom out; 43.6 n=240
#  46.3  grid dissolves -> pure moments
#  47.4  payoff: yellow Indicate; note 49.1
#  50.5  end card; ends ~58.0
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import numpy as np
from manim import (
    DOWN,
    RIGHT,
    UP,
    Circle,
    Create,
    FadeIn,
    FadeOut,
    FadeTransform,
    GrowFromCenter,
    Indicate,
    LaggedStart,
    Line,
    Rectangle,
    Transform,
    VGroup,
    rate_functions,
)

from lib.base import BrandShortScene, use_portrait
from lib.brand import BLUE, INK, PAPER, RED, YELLOW, annotation
from lib.walks import poisson_times

use_portrait()   # MUST run at import time, before the class body

# ---- The process ------------------------------------------------------------
LAM = 3.0                       # rate: 3 texts per hour
SEED = 16                       # -> 4 arrivals incl. close pair .560/.571
TIMES = poisson_times(LAM, 1.0, SEED)
STAGES = [12, 24, 60, 240]      # slot counts; the pair splits at n = 60
GRID_STROKE = {12: 2.5, 24: 2.2, 60: 1.6, 240: 1.0}
GRID_OPACITY = {12: 1.0, 24: 1.0, 60: 0.9, 240: 0.55}

# ---- Timeline strip -> screen (portrait frame x ±4.0, y ±7.11) ---------------
# The strip sits ABOVE y = 0, so it may run out to x = ±3.6: the shorts
# icon-column exclusion (x > 3.2) only applies below y = 0. Caption band
# is above at y = 3.8; the band below the strip holds the rate label and
# the pair pointer.
X0, X_SPAN = -3.6, 7.2          # t = 0 .. 1 hour
Y_MID = 0.8                     # strip centerline
CELL_H = 0.7
TICK_H = 0.55


def to_screen(t):
    return np.array([X0 + X_SPAN * t, Y_MID, 0.0])


def cell_of(t, n):
    return min(int(t * n), n - 1)


def centers(n):
    """Slot-center times of the arrivals on an n-slot grid, arrival order."""
    return [(cell_of(t, n) + 0.5) / n for t in TIMES]


def event_ticks(ts):
    """One vertical red tick per arrival, in arrival order (stable count and
    order so the group Transforms cleanly between stages)."""
    g = VGroup()
    for t in ts:
        p = to_screen(t)
        g.add(Line(p + DOWN * TICK_H / 2, p + UP * TICK_H / 2,
                   color=RED, stroke_width=5))
    return g


def slot_grid(n):
    """n blue-stroked cells over the hour; cells holding an arrival get a
    light blue fill — the slot whose coin came up heads."""
    hit = {cell_of(t, n) for t in TIMES}
    w = X_SPAN / n
    g = VGroup()
    for i in range(n):
        r = Rectangle(width=w, height=CELL_H,
                      stroke_color=BLUE, stroke_width=GRID_STROKE[n],
                      fill_color=BLUE,
                      fill_opacity=0.25 if i in hit else 0.0)
        r.set_stroke(opacity=GRID_OPACITY[n])
        r.move_to([X0 + (i + 0.5) * w, Y_MID, 0])
        g.add(r)
    return g


def empty_grid(n):
    """Same grid, no fills — the slots before any coin is flipped."""
    g = slot_grid(n)
    for r in g:
        r.set_fill(opacity=0.0)
    return g


def slot_readout(n):
    """Two short mono lines: the parameters, then the invariant product."""
    frac = round(n / LAM)
    return (f"slots: {n} chance: 1/{frac}\n"
            f"{n} × 1/{frac} = 3 average")


def coin(face, face_color=INK, at=None):
    """A small coin above a slot: paper disc, ink rim, mono face."""
    disc = Circle(radius=0.34, stroke_color=INK, stroke_width=3.5,
                  fill_color=PAPER, fill_opacity=1.0)
    f = annotation(face, font_size=22, color=face_color)
    c = VGroup(disc, f)
    if at is not None:
        c.move_to(at)
    return c


class BernoulliPoisson(BrandShortScene):
    def construct(self):
        # 1. HOOK ----------------------------------------------------------
        # Hand-broken ≤14 chars/line so title_card's wrap keeps the breaks.
        self.title_card("three texts\nan hour —\nbut when\ndo they land?",
                        "chop time, flip a coin", hold=1.6)
        self.add_watermark()

        # 2. SETUP — one hour of your life, laid out as a line ---------------
        baseline = Line(to_screen(0), to_screen(1), color=INK, stroke_width=3)
        t0 = annotation("0", font_size=20)
        t0.move_to([-3.5, 0.13, 0])
        t1 = annotation("1 hour", font_size=20)
        t1.move_to([2.85, 0.13, 0])
        lam_lbl = annotation("3 texts per hour,\non average", font_size=24)
        lam_lbl.move_to([0, -1.7, 0])

        stage, limit_lbl = self.stage_label("bernoulli trials",
                                            limit="poisson process")

        self.play(Create(baseline), FadeIn(t0), FadeIn(t1),
                  FadeIn(stage), FadeIn(limit_lbl), run_time=1.2)
        self.play(FadeIn(lam_lbl, shift=UP * 0.2), run_time=0.6,
                  rate_func=rate_functions.ease_out_cubic)
        self.wait(0.8)

        # Four texts actually landed this hour — the true random moments.
        ticks = event_ticks(TIMES)
        cap = self.caption("this hour: four texts,\nat random moments")
        self.play(LaggedStart(*[Create(m) for m in ticks], lag_ratio=0.25),
                  FadeIn(cap), run_time=1.4)
        self.wait(1.2)
        self.play(Transform(cap, self.caption(
            "no schedule — so how\ndo we model 'when'?")), run_time=0.8)
        self.wait(1.0)

        # 3. STEP 1, SLOW — twelve slots, one coin flip walked fully ---------
        n = STAGES[0]
        grid = empty_grid(n)
        readout = self.readout(f"slots: {n}")
        self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.2) for r in grid],
                              lag_ratio=0.05),
                  Transform(cap, self.caption(
                      "chop the hour into\ntwelve 5-minute slots")),
                  FadeIn(readout),
                  run_time=1.6, rate_func=rate_functions.ease_out_cubic)
        self.bring_to_front(ticks)
        self.wait(1.5)

        # Where the chance comes from: 3 texts spread over 12 slots.
        self.play(Transform(cap, self.caption(
                      "3 texts ÷ 12 slots:\na 1-in-4 chance each")),
                  Transform(readout,
                            self.readout("slots: 12 chance: 1/4")),
                  run_time=0.9)
        self.wait(2.2)

        # One slot's coin, flipped on screen. Slot 1 holds the first text.
        slot1_x = X0 + (cell_of(TIMES[0], n) + 0.5) * X_SPAN / n
        c = coin("?", at=[slot1_x, 2.35, 0])
        self.play(Transform(cap, self.caption(
                      "each slot flips\nits own coin")),
                  GrowFromCenter(c), run_time=1.0,
                  rate_func=rate_functions.ease_out_cubic)
        self.wait(0.8)
        # The flip: squash edge-on, come back showing heads.
        self.play(c.animate.stretch(0.04, 0), run_time=0.3,
                  rate_func=rate_functions.ease_in_sine)
        heads = coin("hit", face_color=RED, at=[slot1_x, 2.35, 0])
        self.play(Transform(c, heads), run_time=0.35,
                  rate_func=rate_functions.ease_out_sine)
        self.wait(0.6)
        # Heads: the coin is absorbed into its slot, which lights up, and
        # the text mark snaps to the slot's center (the grid rounds it).
        cen12 = event_ticks(centers(n))
        self.play(FadeOut(c, shift=DOWN * 0.9, scale=0.3),
                  grid[cell_of(TIMES[0], n)].animate.set_fill(opacity=0.25),
                  Transform(ticks[0], cen12[0]),
                  Transform(cap, self.caption(
                      "heads — a text\nlands in this slot")),
                  run_time=0.9)
        self.bring_to_front(ticks)
        self.wait(1.6)

        # 4. FLIP THE REST — and the product that never moves ----------------
        hit_cells = sorted({cell_of(t, n) for t in TIMES})
        rest_fills = [grid[i].animate.set_fill(opacity=0.25)
                      for i in hit_cells[1:]]
        self.play(LaggedStart(*rest_fills, lag_ratio=0.3),
                  Transform(ticks, cen12),
                  Transform(readout, self.readout(slot_readout(n))),
                  Transform(cap, self.caption(
                      "flip all twelve:\nthree slots hit")),
                  run_time=1.3)
        self.bring_to_front(ticks)
        self.wait(2.0)

        # Merge problem: four texts, but the wide slot swallowed two.
        pair_x12 = X0 + (cell_of(TIMES[1], n) + 0.5) * X_SPAN / n
        ptr = VGroup(
            Line([pair_x12, -0.05, 0], [pair_x12, 0.38, 0],
                 color=RED, stroke_width=3),
            annotation("2 texts in here", font_size=18, color=RED)
            .move_to([pair_x12, -0.42, 0]),
        )
        self.play(FadeIn(ptr, shift=UP * 0.2),
                  Transform(cap, self.caption(
                      "but we had four —\ntwo share one wide slot")),
                  run_time=1.0, rate_func=rate_functions.ease_out_cubic)
        self.wait(2.2)

        # 5. MECHANISM — double the slots, halve the chance: n·p stays 3 -----
        n = STAGES[1]                       # 24
        finer = slot_grid(n)
        cen24 = event_ticks(centers(n))
        pair_x24 = X0 + (cell_of(TIMES[1], n) + 0.5) * X_SPAN / n
        self.play(FadeTransform(grid, finer),
                  Transform(ticks, cen24),
                  Transform(readout, self.readout(slot_readout(n))),
                  ptr.animate.shift(RIGHT * (pair_x24 - pair_x12)),
                  Transform(cap, self.caption(
                      "double the slots,\nhalve the chance")),
                  run_time=1.4)
        grid = finer
        self.bring_to_front(ticks)
        note = self.note("same average: 3", cap)
        self.play(FadeIn(note, shift=UP * 0.2), run_time=0.6,
                  rate_func=rate_functions.ease_out_cubic)
        self.wait(2.4)

        # 6. ZOOM — watch the crowded slot, then the split at n = 60 ---------
        zoom_p = np.array([pair_x24, Y_MID, 0.0])
        ZOOM = 4.0
        art = VGroup(baseline, grid, ticks)
        self.play(art.animate.scale(ZOOM, about_point=zoom_p),
                  FadeOut(t0), FadeOut(t1), FadeOut(note),
                  FadeOut(ptr, shift=DOWN * 0.3),
                  Transform(cap, self.caption(
                      "zoom in on that\ncrowded slot")),
                  run_time=1.5)
        self.wait(0.8)

        n = STAGES[2]                       # 60 — the pair separates
        finer = slot_grid(n)
        finer.scale(ZOOM, about_point=zoom_p)
        cen60 = event_ticks(centers(n))
        cen60.scale(ZOOM, about_point=zoom_p)
        self.play(FadeTransform(grid, finer),
                  Transform(ticks, cen60),
                  Transform(readout, self.readout(slot_readout(n))),
                  Transform(cap, self.caption(
                      "finer slots pull\nthe pair apart")),
                  run_time=1.5)
        grid = finer
        self.bring_to_front(ticks)
        self.wait(2.0)

        # Zoom back out; the whole hour again, now at 60 slots.
        art = VGroup(baseline, grid, ticks)
        self.play(art.animate.scale(1 / ZOOM, about_point=zoom_p),
                  FadeIn(t0), FadeIn(t1), run_time=1.2)
        self.wait(0.4)

        # 7. ACCELERATE — 240 slots, the grid is almost gone ------------------
        n = STAGES[3]                       # 240
        finer = slot_grid(n)
        cen240 = event_ticks(centers(n))
        self.play(FadeTransform(grid, finer),
                  Transform(ticks, cen240),
                  Transform(readout, self.readout(slot_readout(n))),
                  Transform(cap, self.caption(
                      "keep slicing —\nsame average, always")),
                  run_time=1.2)
        grid = finer
        self.bring_to_front(ticks)
        self.wait(1.0)

        # The grid dissolves — the moments are all that remain.
        self.play(FadeOut(grid), FadeOut(lam_lbl, shift=DOWN * 0.3),
                  Transform(ticks, event_ticks(TIMES)),
                  Transform(readout,
                            self.readout("slots → ∞ chance → 0\n"
                                         "average: still 3")),
                  Transform(cap, self.caption(
                      "no grid left —\njust pure moments")),
                  run_time=1.4)
        self.wait(1.0)

        # 8. PAYOFF — the one yellow accent, on the moments themselves --------
        self.play(Indicate(ticks, color=YELLOW, scale_factor=1.25),
                  run_time=1.2)
        note = self.note("a poisson process", cap)
        self.play(FadeIn(note, shift=UP * 0.2), run_time=0.5,
                  rate_func=rate_functions.ease_out_cubic)
        self.wait(1.8)

        self.end_card("chop time fine,\nmake luck rare:\n"
                      "randomness in\npure time.",
                      kicker="bernoulli → poisson", hold=3.8)
