"""Why do birthdays collide so soon? The birthday paradox (9:16 short).

Concrete anchor: a room that fills up ONE PERSON AT A TIME, up to 23 real
people, while a chart tracks the running chance that two of them share a
birthday. The curve climbs past the red 50% target line exactly at n=23 —
far sooner than the "half of 365 = 183" guess most people make. The
mechanism beat is the WHY: it was never about you matching someone, it's
about how many PAIRS of people exist — pairs grow combinatorially
(C(n,2)), not linearly, so the odds explode fast. A hidden bonus: at the
crossover, pairs/days = 253/365 = 0.69315 -- almost exactly ln(2) =
0.69315, which is exactly the constant that makes 1 - e^(-pairs/days) hit
one half.

Math check (uv run python -, no libraries beyond stdlib):
    p_collision(n) = 1 - prod_{i=0}^{n-1} (365-i)/365
    pairs(n)       = n*(n-1)/2

    n= 2  pairs=  1  P=0.0027  (0.3%)
    n= 5  pairs= 10  P=0.0271  (3%)
    n=10  pairs= 45  P=0.1169  (12%)
    n=15  pairs=105  P=0.2529  (25%)
    n=20  pairs=190  P=0.4114  (41%)
    n=22  pairs=231  P=0.4757  (48%)
    n=23  pairs=253  P=0.5073  (51%)   <- first n crossing 50%
    253/365 = 0.693151, ln(2) = 0.693147 (matches to 5 places)

Render:  tools/render.sh birthday_paradox          (draft, 480x854@15)
Check:   uv run python tools/frames.py birthday_paradox
"""

import sys
from itertools import combinations
from math import comb, cos, pi, sin

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from manim import (
    DOWN,
    UP,
    Create,
    Dot,
    DashedLine,
    FadeIn,
    FadeOut,
    Flash,
    LaggedStart,
    Line,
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
from lib.brand import BLUE, INK, RED, YELLOW, annotation
from lib.charts import ContinuousChart

use_portrait()   # MUST run at import time, before the class body

# BEATS (cumulative; draft-verified against media/frames/BirthdayParadox,
# draft duration 47.6s):
#   0.0  title card
#   4.9  setup: axis + red 50% target line, labeled
#   9.1  step 1 (slow): 0 -> 2 people, curve barely off the floor
#  13.2  step 2: 2 -> 10 people, still under a coin flip
#  16.7  mechanism: 6-person cluster, all 15 pairs form
#  26.2  step 3: 10 -> 20 people, curve climbing
#  29.9  step 4: 20 -> 22 people, so close
#  32.9  payoff: 22 -> 23, crosses 50%, yellow flash
#  38.0  recap: pairs vs days readout, note
#  41.1  end card; ends ~47.6

DAYS = 365


def p_collision(n, days=DAYS):
    """Probability at least two of n people share a birthday."""
    if n <= 1:
        return 0.0
    p_no = 1.0
    for i in range(n):
        p_no *= (days - i) / days
    return 1 - p_no


FULL_NS = list(range(0, 24))            # 0..23, every integer
FULL_PS = [p_collision(n) for n in FULL_NS]
PAIRS_23 = comb(23, 2)                  # 253


def segment(chart, lo, hi):
    """A curve piece over the exact integers lo..hi (inclusive)."""
    xs = FULL_NS[lo:hi + 1]
    ys = FULL_PS[lo:hi + 1]
    return chart.curve(xs, ys, color=BLUE, stroke_width=6)


class BirthdayParadox(BrandShortScene):
    def construct(self):
        # 1. HOOK
        self.title_card("how many people\nshare a birthday?",
                        "not 183. just 23.", hold=1.8)
        self.add_watermark()

        # 2. SETUP — the chart is the anchor: it survives every beat. Red
        # dashed line is the target (50%); the curve (blue) climbs into it.
        chart = ContinuousChart(0, 25, y_max=1.0,
                                width=SHORT_CHART_WIDTH,
                                baseline=SHORT_CHART_BASELINE,
                                height=SHORT_CHART_HEIGHT)
        axis_m = chart.axis(ticks=[0, 5, 10, 15, 20, 23])
        stage, limit_lbl = self.stage_label("shared birthday", "50%")
        self.play(FadeIn(axis_m, shift=UP * 0.25), FadeIn(stage),
                  run_time=0.9, rate_func=rate_functions.ease_out_cubic)

        cap = self.caption("picture a room\nfilling up")
        self.play(FadeIn(cap), run_time=0.5)
        target = DashedLine([chart.x_of(0), chart.y_of(0.5), 0],
                            [chart.x_of(25), chart.y_of(0.5), 0],
                            color=RED, stroke_width=4, dash_length=0.15)
        self.play(Create(target), run_time=1.0)
        self.play(FadeIn(limit_lbl), run_time=0.4)
        self.wait(1.4)

        # 3a. STEP 1 (slow, complete) — the first two people.
        cap2 = self.caption("two people:\nchance is basically zero")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        seg1 = segment(chart, 0, 2)
        readout = self.readout("people  2\nchance  0.3%")
        self.play(Create(seg1), run_time=1.6)
        self.play(FadeIn(readout), run_time=0.5)
        self.wait(1.4)

        # 3b. STEP 2 — accelerate to ten people.
        cap2 = self.caption("ten people... still\nunder a coin flip")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        seg2 = segment(chart, 2, 10)
        new_read = self.readout("people  10\nchance  12%")
        self.play(Create(seg2), run_time=1.1)
        self.play(FadeOut(readout), FadeIn(new_read), run_time=0.5)
        readout = new_read
        self.wait(1.3)

        # 4. MECHANISM — why it climbs so fast: it's not about YOU matching
        # someone, it's about how many PAIRS of people exist. Six people
        # sits in the clear band between the caption and the chart.
        cap2 = self.caption("why so fast?\nit's not about you...")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(0.9)

        cap3 = self.caption("...it's about\nhow many PAIRS exist")
        self.play(FadeOut(cap), FadeIn(cap3), run_time=0.6)
        cap = cap3
        center = [0, 1.3, 0]
        radius = 0.85
        n_people = 6
        pts = [
            [center[0] + radius * cos(2 * pi * i / n_people - pi / 2),
             center[1] + radius * sin(2 * pi * i / n_people - pi / 2), 0]
            for i in range(n_people)
        ]
        dots = VGroup(*[Dot(p, radius=0.09, color=BLUE) for p in pts])
        self.play(LaggedStart(*[FadeIn(d, shift=UP * 0.15) for d in dots],
                              lag_ratio=0.15), run_time=1.0)
        self.wait(0.7)

        lines = VGroup(*[
            Line(pts[i], pts[j], color=INK, stroke_width=1.5)
            for i, j in combinations(range(n_people), 2)
        ])
        self.play(LaggedStart(*[Create(ln) for ln in lines], lag_ratio=0.05),
                  run_time=1.8)
        pairs_lbl = annotation("6 people = 15 pairs", font_size=22,
                               color=INK)
        pairs_lbl.next_to(VGroup(dots, lines), DOWN, buff=0.3)
        self.play(FadeIn(pairs_lbl, shift=UP * 0.15), run_time=0.5)
        self.wait(1.7)

        mech_group = VGroup(dots, lines, pairs_lbl)
        cap4 = self.caption("more people =\nmany more pairs")
        self.play(FadeOut(cap), FadeIn(cap4), FadeOut(mech_group,
                  shift=UP * 0.2), run_time=0.7)
        cap = cap4
        self.wait(0.4)

        # 5. STEP 3 — twenty people.
        cap2 = self.caption("twenty people:\ngetting close")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        seg3 = segment(chart, 10, 20)
        new_read = self.readout("people  20\nchance  41%")
        self.play(Create(seg3), run_time=1.1)
        self.play(FadeOut(readout), FadeIn(new_read), run_time=0.5)
        readout = new_read
        self.wait(1.1)

        # 6. STEP 4 — twenty two people, so close to the target line.
        cap2 = self.caption("twenty two people:\nforty eight percent")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        seg4 = segment(chart, 20, 22)
        new_read = self.readout("people  22\nchance  48%")
        self.play(Create(seg4), run_time=0.8)
        self.play(FadeOut(readout), FadeIn(new_read), run_time=0.5)
        readout = new_read
        self.wait(1.1)

        # 7. PAYOFF — person 23 crosses the line. ONE yellow accent.
        cap2 = self.caption("person twenty three\ntips it over")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        seg5 = segment(chart, 22, 23)
        cross_pt = [chart.x_of(23), chart.y_of(FULL_PS[23]), 0]
        new_read = self.readout("people  23\nchance  51%")
        self.play(Create(seg5), run_time=0.9)
        self.play(FadeOut(readout), FadeIn(new_read), run_time=0.4)
        readout = new_read
        self.play(Flash(cross_pt, color=YELLOW, flash_radius=0.5,
                        line_length=0.3), run_time=0.8)
        note = self.note("just 23 people, 50/50", cap)
        self.play(FadeIn(note), run_time=0.5)
        self.wait(1.9)

        # 8. RECAP — tie the mechanism back: 253 pairs, 365 days.
        cap2 = self.caption("253 pairs beat\n365 days")
        end_read = self.readout(f"people  23\npairs   {PAIRS_23}\nchance  51%")
        self.play(FadeOut(cap), FadeIn(cap2), FadeOut(note),
                  FadeOut(readout), FadeIn(end_read), run_time=0.7)
        readout = end_read
        self.wait(2.4)

        self.end_card("just 23 people\nfor a 50/50 chance.",
                      kicker="253 pairs, 365 days", hold=3.2)
