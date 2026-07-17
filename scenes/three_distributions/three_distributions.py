"""Hypergeometric -> Binomial -> Poisson — 9:16 short.

One raffle box, two limiting arguments, watched as merging PMFs:

  Act 1  Grow the box (N -> infinity, winners fixed at 30%, 10 draws).
         MECHANISM on screen: the next-draw odds after a win climb
         5/19 = 26.3% -> 30.0% — the draws stop affecting each other,
         so sampling without replacement becomes the Binomial.

  Act 2  Keep the box huge; make winners rare but draw more, so the
         average stays pinned at 3 (n -> infinity, p -> 0, n*p = 3).
         MECHANISM on screen: the readout keeps printing n × p = 3
         while the yellow marker never moves — the Poisson only
         remembers the average.

Render:  tools/render.sh three_distributions
Check:   uv run python tools/frames.py three_distributions
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from manim import (UP, Create, FadeIn, FadeOut, Flash, GrowFromCenter,
                   LaggedStart, Transform, rate_functions)

from lib.base import (
    SHORT_CHART_BASELINE,
    SHORT_CHART_HEIGHT,
    SHORT_CHART_WIDTH,
    BrandShortScene,
    use_portrait,
)
from lib.brand import INK, RED, YELLOW, annotation
from lib.charts import PMFChart
from lib.pmf import binomial, hypergeometric, poisson

use_portrait()   # MUST run at import time, before the class body

# BEATS (cumulative; draft-verified at 54.2s):
#   0.0  title card
#   4.6  setup: the box (20 tickets, 6 winners), axis, bars land 7.9
#   9.1  mechanism 1: after a win the next draw drops to 5/19 (lands 10.8)
#  13.4  red binomial target: odds if draws didn't interact (lands 15.4)
#  17.6  grow loop N=40..2000 (first step slow), odds climb to 30%
#  25.45 perfect match — hypergeometric locks into the binomial
#  28.75 act-2 reset: target morphs to the poisson (lands 31.25)
#  32.15 yellow average pinned at 3 (marker lands 32.95)
#  34.55 rare loop n=20..600 (first step slow), n × p = 3 throughout
#  41.4  perfect match again
#  43.1  payoff: three names one shape, flash 43.9-44.7
#  47.2  end card; ends 54.2

KS = range(0, 13)          # displayed support: k = 0..12
N_SAMPLE = 10              # draws per sample (act 1)
P = 0.3                    # winner fraction K/N
LAM = N_SAMPLE * P         # = 3, the average held fixed in act 2

N_STAGES = [20, 40, 100, 400, 2000]      # growing box (act 1)
n_STAGES = [10, 20, 50, 150, 600]        # growing draw count (act 2)
GROW_RTS = [2.0, 1.2, 0.9, 0.8]          # first step slow, then accelerate
GROW_WAITS = [0.7, 0.4, 0.35, 0.5]

POCKET_LABEL_Y = 0.3       # mid-band pocket between caption and chart top
TICKS_SHOWN = {0, 3, 6, 9, 12}   # 13 ticks at width 7.4 are tight — thin them


def _pct(p):
    return f"{p * 100:g}%"


class ThreeDistributions(BrandShortScene):
    def construct(self):
        # 1. HOOK
        self.title_card("three laws,\none shape?",
                        "a raffle box explains it", hold=1.5)
        self.add_watermark()

        # 2. SETUP — the raffle box, then the chart of its outcomes.
        # Peak mass is hypergeometric(20, 6, 10) at k=3 = 0.372, so y_max=0.40.
        chart = PMFChart(KS, y_max=0.40,
                         width=SHORT_CHART_WIDTH,
                         baseline=SHORT_CHART_BASELINE,
                         height=SHORT_CHART_HEIGHT)
        axis = chart.axis()
        axis_line, ticks = axis[0], axis[1]
        tick_three = ticks[3]
        for i, t in enumerate(list(ticks)):
            if i not in TICKS_SHOWN:
                ticks.remove(t)

        stage, limit_lbl = self.stage_label("hypergeometric", "binomial")
        readout = self.readout("box: 20 tickets\nwinners: 30%\ndraws: 10")
        cap = self.caption("a box of 20 tickets —\n6 are winners. draw 10.")
        self.play(FadeIn(stage), FadeIn(readout),
                  FadeIn(cap, shift=UP * 0.2), run_time=0.8)
        self.wait(0.3)
        self.play(Create(axis_line),
                  LaggedStart(*[FadeIn(t, shift=UP * 0.15) for t in ticks],
                              lag_ratio=0.1),
                  run_time=1.0)

        bars = chart.solid_bars(hypergeometric(N_STAGES[0],
                                               round(P * N_STAGES[0]),
                                               N_SAMPLE, KS))
        pocket = annotation("each bar: the chance\nof that many winners",
                            font_size=26, color=INK)
        pocket.move_to([0, POCKET_LABEL_Y, 0])
        self.play(LaggedStart(*[FadeIn(b, shift=UP * 0.2) for b in bars],
                              lag_ratio=0.05),
                  FadeIn(pocket),
                  run_time=1.2, rate_func=rate_functions.ease_out_cubic)
        self.wait(1.2)

        # 3a. MECHANISM 1 — draws interact: winning dents the next odds.
        cap2 = self.caption("each draw changes\nthe odds for the next")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(0.3)
        odds = annotation("first draw: 6/20 = 30%\nafter a win: 5/19 ≈ 26%",
                          font_size=26, color=INK)
        odds.move_to([0, POCKET_LABEL_Y, 0])
        self.play(Transform(pocket, odds),
                  Transform(readout, self.readout(
                      "box: 20 tickets\nfirst draw: 30%\nafter a win: 26.3%")),
                  run_time=0.8)
        self.wait(2.6)

        # 3b. THE TARGET — what the odds would be if draws never interacted.
        cap2 = self.caption("in red: the odds if\ndraws didn't interact")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(0.2)
        target = chart.outline_bars(binomial(N_SAMPLE, P, KS))
        self.play(Create(target), run_time=1.2)
        target_lbl = annotation("the red outline\nis the target",
                                font_size=26, color=RED)
        target_lbl.move_to([0, POCKET_LABEL_Y, 0])
        self.play(FadeIn(limit_lbl), Transform(pocket, target_lbl),
                  run_time=0.6)
        self.bring_to_front(target)   # bars visibly fill INTO the outline
        self.wait(1.6)

        # 3c. GROW THE BOX — first step slow, then accelerate; the readout
        #     carries the mechanism: after-a-win odds climb back to 30%.
        cap2 = self.caption("now grow the box —\nkeep 30% winners")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(0.4)
        for N, rt, w in zip(N_STAGES[1:], GROW_RTS, GROW_WAITS):
            K = round(P * N)
            probs = hypergeometric(N, K, N_SAMPLE, KS)
            new_read = self.readout(
                f"box: {N} tickets\nfirst draw: 30%\n"
                f"after a win: {(K - 1) / (N - 1) * 100:.1f}%")
            self.play(Transform(bars, chart.solid_bars(probs)),
                      Transform(readout, new_read), run_time=rt)
            self.wait(w)

        # 3d. MATCH — settle exactly onto the binomial; act 2 starts from it.
        cap2 = self.caption("huge box: each draw\nbarely dents the odds")
        self.play(Transform(bars,
                            chart.solid_bars(binomial(N_SAMPLE, P, KS))),
                  FadeOut(cap), FadeIn(cap2), run_time=0.9)
        cap = cap2
        note = self.note("a perfect match", cap)
        self.play(FadeIn(note, shift=UP * 0.2), run_time=0.5)
        self.wait(1.9)

        # 4a. ACT-2 RESET — same chart, new game: winners get rare.
        stage2, limit2 = self.stage_label("binomial", "poisson")
        cap2 = self.caption("keep the box huge —\nnow make winners rare")
        pocket2 = annotation("new red target:\nthe poisson",
                             font_size=26, color=RED)
        pocket2.move_to([0, POCKET_LABEL_Y, 0])
        self.play(FadeOut(cap), FadeIn(cap2), FadeOut(note),
                  Transform(stage, stage2), Transform(limit_lbl, limit2),
                  run_time=0.9)
        cap = cap2
        self.wait(0.4)
        self.play(Transform(target, chart.outline_bars(poisson(LAM, KS))),
                  Transform(pocket, pocket2),
                  Transform(readout, self.readout(
                      "draws: 10\nwin rate: 30%\n10 × 30% = 3")),
                  run_time=1.2)
        self.bring_to_front(target)
        self.wait(0.9)

        # 4b. MECHANISM 2 — the average is pinned: n × p = 3 every stage.
        #     The single yellow accent lives on the mean, named in plain
        #     words on the tick row right under it (the tick-word trick).
        cap2 = self.caption("more draws, rarer wins —\nstill 3 on average")
        mean_tick = chart.marker(int(LAM), YELLOW)
        mean_word = annotation("average", font_size=18, color=INK)
        mean_word.move_to([chart.x_at(int(LAM)), chart.baseline - 0.28, 0])
        self.play(FadeOut(cap), FadeIn(cap2),
                  GrowFromCenter(mean_tick),
                  FadeOut(tick_three), FadeIn(mean_word), run_time=0.8)
        cap = cap2
        self.bring_to_front(target, mean_tick)
        self.wait(1.6)

        for n, rt, w in zip(n_STAGES[1:], GROW_RTS, GROW_WAITS):
            p = LAM / n
            new_read = self.readout(
                f"draws: {n}\nwin rate: {_pct(p)}\n{n} × {_pct(p)} = 3")
            self.play(Transform(bars, chart.solid_bars(binomial(n, p, KS))),
                      Transform(readout, new_read), run_time=rt)
            self.wait(w)

        note2 = self.note("a perfect match again", cap)
        self.play(FadeIn(note2, shift=UP * 0.2), run_time=0.5)
        self.wait(1.2)

        # 5. PAYOFF — one flash, on the only thing both limits kept.
        cap2 = self.caption("three names,\none shape")
        self.play(FadeOut(cap), FadeIn(cap2), FadeOut(note2),
                  FadeOut(pocket), run_time=0.8)
        cap = cap2
        self.play(Flash(mean_tick.get_center(), color=YELLOW,
                        flash_radius=0.55), run_time=0.8)
        note3 = self.note("the average survives", cap)
        self.play(FadeIn(note3, shift=UP * 0.2), run_time=0.5)
        self.wait(2.0)

        self.end_card("grow the box,\nmake wins rare —\nthe shape survives.",
                      kicker="only the average matters", hold=3.0)
