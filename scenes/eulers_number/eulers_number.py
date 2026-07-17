"""eulers_number — where 2.71828... comes from: compound interest.

$1 in a bank at 100% interest for one year. Paid once a year, it becomes
$2. Compound it more often — twice, quarterly, monthly, daily — and the
payout keeps climbing... but it never blows up. It walls off at e, because
every extra round of compounding earns interest on a shorter and shorter
remaining slice of the year, so each new gain is smaller than the last.

Anchor: (1 + 1/n)^n dollars, n = payments per year, verified below.

Render:  tools/render.sh eulers_number
Check:   uv run python tools/frames.py eulers_number
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import math

from manim import (Create, DashedVMobject, DOWN, FadeIn, FadeOut, Flash,
                   GrowFromEdge, Line, Rectangle, Transform, UP,
                   rate_functions)

from lib.base import (
    SHORT_CHART_BASELINE,
    SHORT_CHART_HEIGHT,
    BrandShortScene,
    use_portrait,
)
from lib.brand import BLUE, INK, PAPER, RED, YELLOW, annotation

use_portrait()   # MUST run at import time, before the class body

# BEATS (cumulative; estimates until draft-verified):
#   0.0  title card
#   4.6  setup: $1 at 100%, compounded once -> $2.00, bar + tag, held
#  10.6  step 1 (slow): n=2, twice a year -> $2.25; formula appears;
#        "already beats $2"; then the red ceiling (e) is revealed
#  18.0  step 2: n=4, quarterly -> $2.4414
#  22.5  step 3: n=12, monthly -> $2.6130
#  27.5  mechanism step: n=365, daily -> $2.7146; gains visibly shrinking
#  33.5  payoff: n -> infinity, bar meets the red line, yellow flash = e
#  39.5  recap: (1+1/n)^n -> e as n -> infinity
#  44.5  end card; ends ~51

N_LIST = [1, 2, 4, 12, 365]
N_WORDS = ["once a year", "twice a year", "quarterly", "monthly", "daily"]
VALUES = [(1 + 1 / n) ** n for n in N_LIST]
E = math.e

BAR_W = 1.6            # bar width, scene units
TICK_LEN = 0.45         # ceiling tick sticking out to the right of the bar
OUTLINE_HALF_W = 1.5    # half-width of the dashed red target line
Y0 = SHORT_CHART_BASELINE                  # baseline: $1 principal
K = SHORT_CHART_HEIGHT / (E - 1)           # scale so value=e reaches the top
TOP_E = Y0 + SHORT_CHART_HEIGHT            # top_y(E), exactly


def top_y(value):
    return Y0 + (value - 1) * K


def _fit(mobj, max_w=7.0):
    if mobj.width > max_w:
        mobj.scale_to_fit_width(max_w)
    return mobj


def _bar(value):
    h = top_y(value) - Y0
    r = Rectangle(width=BAR_W, height=h, fill_color=BLUE, fill_opacity=1.0,
                  stroke_color=PAPER, stroke_width=2)
    r.move_to([0, Y0 + h / 2, 0])
    return r


def _tag(value):
    """Value label INSIDE the bar (paper-on-blue), near its top — keeps it
    clear of the red ceiling line/label sitting above the chart."""
    t = annotation(f"${value:.2f}", font_size=22, color=PAPER)
    t.move_to([0, top_y(value) - 0.35, 0])
    return t


def _tick(value):
    y = top_y(value)
    ln = Line([BAR_W / 2, y, 0], [BAR_W / 2 + TICK_LEN, y, 0],
             color=INK, stroke_width=3)
    return ln


def _formula(n, value):
    f = annotation(f"(1 + 1/{n})^{n} = {value:.4f}", font_size=24, color=INK)
    return _fit(f)


class EulersNumberScene(BrandShortScene):
    def construct(self):
        # 1. HOOK
        self.title_card("can you\nbeat $2?",
                        "$1 at 100% interest, one year", hold=1.5)
        self.add_watermark()

        # 2. SETUP — the concrete anchor: $1, paid once a year -> $2.
        stage, lim = self.stage_label("compounding n×/yr", limit="e ≈ 2.71828")
        principal = annotation("$1", font_size=20, color=INK)
        principal.move_to([-BAR_W / 2 - 0.55, Y0, 0])
        read = self.readout(f"n = 1\nvalue = $2.0000")
        cap = self.caption("start: $1 at 100%\ninterest, once a year")
        self.play(FadeIn(stage), FadeIn(lim), FadeIn(read),
                  FadeIn(cap, shift=UP * 0.2), run_time=0.8)
        self.wait(0.3)
        bar = _bar(VALUES[0])
        tag = _tag(VALUES[0])
        self.play(FadeIn(principal), GrowFromEdge(bar, DOWN),
                  run_time=1.4, rate_func=rate_functions.ease_out_cubic)
        self.play(FadeIn(tag, shift=UP * 0.2), run_time=0.6)
        self.wait(2.6)

        # 3a. STEP 1 (slow, complete) — compound twice a year: 1.5 x 1.5.
        cap2 = self.caption("compound twice a year\ninstead of once")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(0.3)
        formula = _formula(N_LIST[1], VALUES[1])
        formula.move_to([0, 2.3, 0])
        new_bar = _bar(VALUES[1])
        new_tag = _tag(VALUES[1])
        tick1 = _tick(VALUES[0])
        new_read = self.readout(
            f"n = 2\nvalue = ${VALUES[1]:.4f}\nΔ = +{VALUES[1] - VALUES[0]:.4f}")
        self.play(FadeIn(formula, shift=UP * 0.2),
                  FadeIn(tick1),
                  Transform(bar, new_bar), Transform(tag, new_tag),
                  Transform(read, new_read),
                  run_time=1.8, rate_func=rate_functions.ease_out_cubic)
        note = self.note("already beats $2", cap)
        self.play(FadeIn(note, shift=UP * 0.2), run_time=0.6)
        self.wait(2.4)

        # 3b. THE CEILING — reveal the red target line: e.
        cap2 = self.caption("but how high\ncan it climb?")
        self.play(FadeOut(cap), FadeIn(cap2), FadeOut(note), run_time=0.6)
        cap = cap2
        self.wait(0.3)
        outline_ln = Line([-OUTLINE_HALF_W, TOP_E, 0],
                          [OUTLINE_HALF_W, TOP_E, 0], color=RED,
                          stroke_width=5)
        outline = DashedVMobject(outline_ln, num_dashes=14)
        e_label = annotation("e ≈ 2.71828…", font_size=24, color=RED)
        e_label.move_to([0, TOP_E + 0.45, 0])
        self.play(Create(outline), FadeIn(e_label, shift=UP * 0.15),
                  run_time=1.1)
        self.wait(2.2)

        # 3c. STEP 2 — quarterly.
        cap2 = self.caption("now compound\nquarterly")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(0.2)
        formula2 = _formula(N_LIST[2], VALUES[2])
        formula2.move_to([0, 2.3, 0])
        tick2 = _tick(VALUES[1])
        new_read = self.readout(
            f"n = 4\nvalue = ${VALUES[2]:.4f}\nΔ = +{VALUES[2] - VALUES[1]:.4f}")
        self.play(Transform(formula, formula2), FadeIn(tick2),
                  Transform(bar, _bar(VALUES[2])),
                  Transform(tag, _tag(VALUES[2])),
                  Transform(read, new_read),
                  run_time=1.1, rate_func=rate_functions.ease_out_cubic)
        self.wait(1.0)

        # 3d. STEP 3 — monthly (accelerate).
        cap2 = self.caption("monthly: 12 tiny\npayments a year")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.5)
        cap = cap2
        self.wait(0.2)
        formula3 = _formula(N_LIST[3], VALUES[3])
        formula3.move_to([0, 2.3, 0])
        tick3 = _tick(VALUES[2])
        new_read = self.readout(
            f"n = 12\nvalue = ${VALUES[3]:.4f}\nΔ = +{VALUES[3] - VALUES[2]:.4f}")
        self.play(Transform(formula, formula3), FadeIn(tick3),
                  Transform(bar, _bar(VALUES[3])),
                  Transform(tag, _tag(VALUES[3])),
                  Transform(read, new_read),
                  run_time=0.9, rate_func=rate_functions.ease_out_cubic)
        self.wait(0.9)

        # 3e. MECHANISM STEP — daily. The gains are visibly shrinking:
        #     each new tick sits closer to the one before it.
        cap2 = self.caption("daily: 365 payments —\nbut watch the gains")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(0.3)
        formula4 = _formula(N_LIST[4], VALUES[4])
        formula4.move_to([0, 2.3, 0])
        tick4 = _tick(VALUES[3])
        new_read = self.readout(
            f"n = 365\nvalue = ${VALUES[4]:.4f}\nΔ = +{VALUES[4] - VALUES[3]:.4f}")
        self.play(Transform(formula, formula4), FadeIn(tick4),
                  Transform(bar, _bar(VALUES[4])),
                  Transform(tag, _tag(VALUES[4])),
                  Transform(read, new_read),
                  run_time=1.0, rate_func=rate_functions.ease_out_cubic)
        note2 = self.note("gains shrink each round", cap)
        self.play(FadeIn(note2, shift=UP * 0.2), run_time=0.6)
        self.wait(2.8)

        # 4. PAYOFF — let n run forever: the bar meets the ceiling, exactly.
        cap2 = self.caption("let n run\nforever…")
        self.play(FadeOut(cap), FadeIn(cap2), FadeOut(note2), run_time=0.6)
        cap = cap2
        self.wait(0.4)
        formula5 = annotation("(1 + 1/n)^n → e", font_size=28, color=RED)
        formula5.move_to([0, 2.3, 0])
        tick5 = _tick(VALUES[4])
        new_read = self.readout("n → ∞\nvalue → e\n≈ 2.718281828")
        self.play(Transform(formula, formula5), FadeIn(tick5),
                  Transform(bar, _bar(E)), Transform(tag, _tag(E)),
                  Transform(read, new_read),
                  run_time=1.2, rate_func=rate_functions.ease_out_cubic)
        self.bring_to_front(outline)   # the bar visibly fills INTO the line
        self.play(Flash(outline.get_center(), color=YELLOW, flash_radius=0.6),
                  run_time=0.9)
        self.wait(2.6)

        # 5. RECAP — the formula has done its job; hand off to the caption.
        cap2 = self.caption("(1 + 1/n)^n\n→ e as n → ∞")
        self.play(FadeOut(cap), FadeIn(cap2), FadeOut(formula), run_time=0.7)
        cap = cap2
        note3 = self.note("nature keeps hitting this", cap)
        self.play(FadeIn(note3, shift=UP * 0.2), run_time=0.6)
        self.wait(3.4)

        self.end_card("(1 + 1/n)^n → e\nas n → infinity",
                      kicker="2.718281828…", hold=3.6)
