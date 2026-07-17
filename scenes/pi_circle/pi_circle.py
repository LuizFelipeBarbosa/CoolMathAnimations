"""Why pi shows up in circles — 9:16 short.

A circle of width (diameter) 1 rolls one full turn along a ruler that
counts in circle-widths. The mechanism is carried on screen the whole way:
the part of the rim that has already touched the ruler is painted red, and
it always equals the red distance printed on the line — rolling IS
unrolling the rim. One full turn lands at pi; a check beat stamps three
copies of the width along the distance and finds a little extra: 0.14159…

Render:  tools/render.sh pi_circle
Check:   uv run python tools/frames.py pi_circle
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arc,
    Circle,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    Flash,
    GrowFromCenter,
    LaggedStart,
    Line,
    TracedPath,
    Transform,
    ValueTracker,
    VGroup,
    always_redraw,
    linear,
    rate_functions,
)

from lib.base import BrandShortScene, use_portrait
from lib.brand import BLUE, INK, LINE, RED, YELLOW, annotation

use_portrait()   # MUST run at import time, before the class body

# BEATS (draft-verified against frames, 52.5s draft):
#   0.0  title card
#   4.5  setup: the wheel, width = 1, labeled + held
#   9.7  ruler that counts in widths; unit demo (tick gap = the width)
#  13.9  park at zero; yellow rim dot introduced (dot 15.0-17.5)
#  17.0  step 1 SLOW: quarter turn 18.2-21.2 — used rim peels off in red
#  21.4  mechanism hold: red rim used = red distance rolled
#  24.4  steps: half / three-quarter / full turn; readout counts quarters
#  30.7  payoff: lands exactly at pi, yellow flash ~31.7-32.6
#  34.3  check: stamp 3 width-copies (35-38.5) + yellow extra (~39)
#  39.2  "3 widths plus a little extra" + note
#  42.5  recap caption
#  45.9  end card; ends 52.5

# ---- Geometry, tuned for the 8-unit-wide portrait frame ---------------------
# The whole roll (circle diameter + unrolled length pi) must fit the frame:
# pi*U + 2*R = (pi + 1)*U = 7.87 < 8.0, so nothing clips at either end.
# The end-of-roll tick lands at x = 2.97 <= 3.2, keeping every label out of
# the shorts-player icon column (x > 3.2 once y < 0).
U = 1.9           # screen units per width (one diameter = our unit "1")
R = U / 2         # circle radius on screen
LINE_Y = -3.5     # number line sits low; the circle rolls above it
START_X = -3.0    # x of the number line's zero
SETUP_POS = np.array([0.0, -0.4, 0.0])   # where the circle is introduced
SEG_Y = LINE_Y + 0.4                     # measuring sticks hover here


def line_point(t):
    """Point on the number line at value t (in widths/diameters)."""
    return np.array([START_X + t * U, LINE_Y, 0])


def width_seg(a, b, color=RED, inset=0.06, stroke_width=7):
    """A measuring stick lying above the ruler from value a to value b,
    inset a hair at each end so adjacent sticks read as separate pieces."""
    return Line(line_point(a) + UP * 0.4 + RIGHT * inset,
                line_point(b) + UP * 0.4 + LEFT * inset,
                color=color, stroke_width=stroke_width)


class PiExplainer(BrandShortScene):
    def construct(self):
        # 1. HOOK ----------------------------------------------------------
        self.title_card("how far around\nis a circle?", "roll it and see")
        self.add_watermark()

        stage, lim = self.stage_label("rolling circle", "π")
        self.play(FadeIn(stage), FadeIn(lim), run_time=0.6)

        # 2. SETUP — the wheel, and the one number it owns: width = 1 -------
        circle = Circle(radius=R, color=BLUE, stroke_width=7)
        circle.move_to(SETUP_POS)
        cap = self.caption("take a circle —\nany circle at all")
        self.play(Create(circle), FadeIn(cap, shift=UP * 0.2), run_time=1.4)
        self.wait(0.9)

        diameter = Line(circle.get_left(), circle.get_right(),
                        color=RED, stroke_width=6)
        d_label = annotation("width = 1", font_size=28, color=RED)
        d_label.next_to(circle, DOWN, buff=0.35)
        cap2 = self.caption("its width, straight\nacross, is exactly 1")
        self.play(GrowFromCenter(diameter), FadeIn(d_label, shift=UP * 0.2),
                  FadeOut(cap), FadeIn(cap2), run_time=1.0)
        cap = cap2
        self.wait(1.3)

        # Ruler that counts in circle-widths -------------------------------
        axis = Line(line_point(-0.15), line_point(3.26), color=INK,
                    stroke_width=3)
        ticks = VGroup()
        labels = VGroup()
        for n in range(4):
            tick = Line(line_point(n) + UP * 0.12, line_point(n) + DOWN * 0.12,
                        color=INK, stroke_width=3)
            num = annotation(str(n), font_size=26)
            num.next_to(tick, DOWN, buff=0.2)
            ticks.add(tick)
            labels.add(num)

        cap2 = self.caption("this ruler counts in\ncircle-widths")
        self.play(Create(axis),
                  LaggedStart(*[FadeIn(m, shift=UP * 0.15)
                                for m in (*ticks, *labels)], lag_ratio=0.08),
                  FadeOut(cap), FadeIn(cap2), run_time=1.6)
        cap = cap2

        # Unit demo: one tick gap IS the circle's width.
        dcopy = diameter.copy()
        self.play(Transform(dcopy, width_seg(0, 1, stroke_width=6)),
                  run_time=1.2, rate_func=rate_functions.ease_in_out_sine)
        self.wait(0.9)
        self.play(FadeOut(dcopy, shift=DOWN * 0.2), run_time=0.5)

        # Park the wheel on the zero mark, ready to roll --------------------
        readout = self.readout("turn    0/4\nrolled  0.00")
        park = line_point(0) + UP * R
        self.play(VGroup(circle, diameter).animate.shift(
                      park - circle.get_center()),
                  FadeOut(d_label, shift=DOWN * 0.3), FadeIn(readout),
                  run_time=1.2, rate_func=rate_functions.ease_in_out_sine)

        # The width stick retires; the yellow rim dot takes over.
        spoke = Line(park, line_point(0), color=INK, stroke_width=3)
        rim_dot = Dot(line_point(0), color=YELLOW, radius=0.1)
        watch = annotation("watch this point", font_size=22, color=INK)
        watch.move_to([-0.85, -3.05, 0])
        self.play(FadeOut(diameter), Create(spoke),
                  GrowFromCenter(rim_dot), FadeIn(watch), run_time=0.9)
        self.wait(1.0)

        # 3. STEP 1, SLOW — quarter turn; the rim prints onto the ruler -----
        t = ValueTracker(0.0)

        def center():
            return line_point(t.get_value()) + UP * R

        def rim_point():
            phi = -np.pi / 2 - 2 * t.get_value()   # clockwise roll
            return center() + R * np.array([np.cos(phi), np.sin(phi), 0])

        roll_circle = always_redraw(
            lambda: Circle(radius=R, color=BLUE, stroke_width=7)
            .move_to(center()))
        roll_spoke = always_redraw(
            lambda: Line(center(), rim_point(), color=INK, stroke_width=3))
        # The MECHANISM: the stretch of rim that has already touched the
        # ruler, painted red — it always equals the red distance below.
        used_rim = always_redraw(
            lambda: Arc(radius=R, start_angle=-np.pi / 2 - 2 * t.get_value(),
                        angle=2 * t.get_value() + 1e-3, arc_center=center(),
                        color=RED, stroke_width=7))
        roll_dot = always_redraw(
            lambda: Dot(rim_point(), color=YELLOW, radius=0.1))
        unrolled = always_redraw(
            lambda: Line(line_point(0), line_point(t.get_value()), color=RED,
                         stroke_width=8))
        cycloid = TracedPath(roll_dot.get_center, stroke_color=LINE,
                             stroke_width=3)

        self.remove(circle, spoke, rim_dot)
        self.add(unrolled, cycloid, roll_circle, roll_spoke, used_rim,
                 roll_dot)

        cap2 = self.caption("roll — the rim prints\nonto the ruler")
        self.play(FadeOut(watch, shift=DOWN * 0.2),
                  FadeOut(cap), FadeIn(cap2), run_time=0.7)
        cap = cap2
        self.wait(0.5)

        self.play(t.animate(rate_func=linear).set_value(np.pi / 4),
                  run_time=3.0)
        r2 = self.readout("turn    1/4\nrolled  0.79")
        self.play(FadeOut(readout), FadeIn(r2), run_time=0.35)
        readout = r2
        cap2 = self.caption("the rim it used equals\nthe distance it rolled")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(1.7)

        # 3b. Finish the turn — quarter by quarter, quickening --------------
        cap2 = self.caption("keep rolling —\none full turn")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        for mark, txt, rt in ((np.pi / 2, "turn    2/4\nrolled  1.57", 1.8),
                              (3 * np.pi / 4, "turn    3/4\nrolled  2.36", 1.4),
                              (np.pi, "turn    4/4\nrolled  3.14", 1.4)):
            self.play(t.animate(rate_func=linear).set_value(mark),
                      run_time=rt)
            r2 = self.readout(txt)
            self.play(FadeOut(readout), FadeIn(r2), run_time=0.3)
            readout = r2
        self.wait(0.4)

        # 4. PAYOFF — one full turn lands exactly at pi ----------------------
        pi_tick = Line(line_point(np.pi) + UP * 0.12,
                       line_point(np.pi) + DOWN * 0.12,
                       color=RED, stroke_width=4)
        # "π" sits on its own row below the integer labels so it cannot
        # collide with the "3" — still well above the safe bottom (-5.2).
        pi_label = annotation("π", font_size=34, color=RED)
        pi_label.move_to([line_point(np.pi)[0], -4.35, 0])
        drop = DashedLine(line_point(np.pi) + UP * 2 * R, line_point(np.pi),
                          color=RED, stroke_width=3)

        r_pi = self.readout("turn    4/4\nrolled  π ≈ 3.14…")
        cap2 = self.caption("one full turn lands\nexactly at π")
        self.play(Create(drop), Create(pi_tick),
                  FadeIn(pi_label, shift=UP * 0.2),
                  FadeOut(readout), FadeIn(r_pi),
                  FadeOut(cap), FadeIn(cap2), run_time=1.0)
        readout = r_pi
        cap = cap2
        # The one yellow emphasis of the video, on the landing point.
        self.play(Flash(line_point(np.pi), color=YELLOW, flash_radius=0.55),
                  run_time=0.9)
        self.wait(1.4)

        # 5. CHECK — does the width really fit 3.14 times? -------------------
        for m in (roll_circle, roll_spoke, roll_dot, used_rim, unrolled):
            m.clear_updaters()
        cap2 = self.caption("so: how many widths\nfit in that distance?")
        self.play(FadeOut(cycloid), FadeOut(drop),
                  *(FadeOut(m, shift=DOWN * 0.3)
                    for m in (roll_circle, roll_spoke, roll_dot, used_rim)),
                  FadeOut(cap), FadeIn(cap2), run_time=0.9)
        cap = cap2
        self.wait(0.4)

        # Stamp copies of the width along the rolled distance: 1, 2, 3 …
        stick = width_seg(0, 1)
        counts = VGroup()
        num = annotation("1", font_size=26, color=RED)
        num.next_to(stick, UP, buff=0.18)
        counts.add(num)
        self.play(GrowFromCenter(stick), FadeIn(num, shift=UP * 0.15),
                  run_time=1.1)
        self.wait(0.5)
        sticks = VGroup(stick)
        for n, rt in ((1, 1.0), (2, 0.8)):
            new = stick.copy()
            num = annotation(str(n + 1), font_size=26, color=RED)
            num.next_to(width_seg(n, n + 1), UP, buff=0.18)
            counts.add(num)
            sticks.add(new)
            self.play(new.animate(rate_func=rate_functions.ease_in_out_sine)
                      .shift(RIGHT * U * n),
                      FadeIn(num, shift=UP * 0.15), run_time=rt)
        self.wait(0.3)

        # … and a little yellow leftover.
        leftover = width_seg(3, np.pi, color=YELLOW, inset=0.03,
                             stroke_width=8)
        self.play(Create(leftover), run_time=0.5)
        cap2 = self.caption("3 full widths, plus\na little extra")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.7)
        cap = cap2
        note = self.note("the extra ≈ 0.14159…", cap)
        self.play(FadeIn(note, shift=UP * 0.15), run_time=0.5)
        self.wait(1.9)

        # 6. RECAP -----------------------------------------------------------
        cap2 = self.caption("distance around =\nπ × the width")
        self.play(FadeOut(cap), FadeIn(cap2), FadeOut(note), run_time=0.7)
        cap = cap2
        self.wait(2.2)

        self.end_card("every circle: the\ndistance around is\nπ × the width.",
                      kicker="π = 3.14159…", hold=3.0)
