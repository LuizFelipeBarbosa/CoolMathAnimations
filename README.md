# cool-algorithm-visuals

Short (45–60s) math explainer animations for school, made with
[Manim](https://www.manim.community/), for the **coolmathanimations** channel.
Every video is rendered 9:16 portrait (1080×1920) for TikTok / Instagram
Reels / YouTube Shorts.

## Animations

| Scene | File | What it shows |
|---|---|---|
| `PiExplainer` | `scenes/pi_circle/pi_circle.py` | Why π? — a wheel of width 1 rolls one full turn along a ruler while the rim it has used paints on in red (rolling IS unrolling); it lands exactly at π, checked by stamping three width-copies plus the 0.14159 leftover (~52s, short). |
| `ThreeDistributions` | `scenes/three_distributions/three_distributions.py` | Hypergeometric → binomial → Poisson, anchored in a raffle box (20 tickets, 6 winners, draw 10): growing the box kills the after-a-win odds dip (26% → 30%), then rare wins at a pinned average n×p = 3 leave one shape standing (~54s, short). |
| `GoldenSpiral` | `scenes/golden_spiral/golden_spiral.py` | Fibonacci squares built edge by edge — red segments show each new side is the sum of the last two — wrap outward under a zooming camera; quarter-circles join at their corners into one continuous spiral and 34/21 ≈ φ (~56s, short). |
| `BinomialNormal` | `scenes/binomial_normal/binomial_normal.py` | Binomial → normal from one real run (H T T H → 2 heads): build the raw histogram, recenter the average onto zero, rescale as n doubles 4 → 64, and the coin-flip pile melts into the standard bell (~51s, short). |
| `CLTConvolution` | `scenes/clt_convolution/clt_convolution.py` | CLT by convolution: a loaded spinner (50/10/40%) is spun twice — three routes to a middle total vs one to each end shows WHY adding smooths — then m = 4 → 16 standardized copies melt into the bell, gap 0.20 → 0.01 (~53s, short). |
| `WalkBrownian` | `scenes/walk_brownian/walk_brownian.py` | Random walk → Brownian motion: a coin walked flip by flip, then the path is literally squeezed (time ÷4, height ÷2) stage after stage inside the red ±√t band — including the flatline demo of why ÷n would kill it — and the jaggedness never smooths out (~56s, short). |
| `WalkHeat` | `scenes/walk_heat/walk_heat.py` | Random walk → heat equation: one walker hops its first three flips, then 300 walkers piled at zero split half-left half-right at every tick (the smoothing mechanism), and by t = 256 the crowd fills the red heat kernel (~56s, short). |
| `BernoulliPoisson` | `scenes/bernoulli_poisson/bernoulli_poisson.py` | Bernoulli → Poisson process: three texts an hour, the hour chopped into slots with a coin flip each (3 ÷ 12 = 1/4 derived on screen); double the slots, halve the chance, same average 3 — the grid dissolves into pure random moments and a merged pair splits under a 4× zoom (~58s, short). |
| `GeometricExponential` | `scenes/geometric_exponential/geometric_exponential.py` | Geometric → exponential: waiting for a bus that averages one per hour — the first half-hour-slice staircase is built bar by bar (1 in 2, 1 in 4, 1 in 8), every slice is cut in half while the average never moves, and e^(−t) is traced along the staircase's edge (~57s, short). |
| `NegBinomGamma` | `scenes/negbinom_gamma/negbinom_gamma.py` | Negative binomial → gamma: wait for the third lucky break — one run walked check by check, then the mechanism (one wait is a downhill slope; three waits stack end to end, and all-three-short almost never happens) before the staircase melts into the gamma(3, 1) bump (~56s, short). |
| `MaximaGumbel` | `scenes/maxima_gumbel/maxima_gumbel.py` | Sample maxima → Gumbel: keep only the biggest of n waits; records climb by the SAME step every ×4 (that's ln n), so slide each record back by ln n and the lopsided histogram locks onto the Gumbel by n = 1024 (~54s, short). |
| `ECDFStaircase` | `scenes/ecdf_staircase/ecdf_staircase.py` | Empirical CDF → true CDF: five real draws rain onto the axis and build the staircase one 1/5-jump at a time; the worst miss is a live yellow gap that shrinks 0.25 → 0.06 as n grows to 320, with a zoom on the 1/80 steps hugging the curve (~53s, short). |
| `DijkstraScene` | `scenes/dijkstra/dijkstra.py` | Pathfinding 1/4 — Dijkstra on real New York streets (OSMnx): a 34× zoom performs one settle step slowly (measure, visit nearest, note neighbors), then the blind wave floods 6,829 corners — first touch of the goal is provably the fastest 9.3 km route (~51s, short). |
| `AStarScene` | `scenes/astar/astar.py` | Pathfinding 2/4 — A* on the same map: the score (driven + beeline guess) is compared at two real corners, the dart slams into the East River where the guess lies, hunts the shoreline, finds the Manhattan Bridge — 1,471 corners vs Dijkstra's 6,829 (~51s, short). |
| `BidirectionalDijkstraScene` | `scenes/bidirectional_dijkstra/bidirectional_dijkstra.py` | Pathfinding 3/4 — Dijkstra from both ends: a work ≈ r² disc morphs into two quarter-size discs (¼ + ¼ = half the work) before the two street waves meet near the river — 4,189 corners, 39% less (~57s, short). |
| `BidirectionalAStarScene` | `scenes/bidirectional_astar/bidirectional_astar.py` | Pathfinding 4/4 — both tricks at once: series recap in three ghosts, then two aimed darts split the river trap between them and meet at the bridge — 1,332 corners, and the 4-row scoreboard lands: 6,829 → 1,471 → 4,189 → 1,332 (~54s, short). |
| `HalfSeriesScene` | `scenes/half_series/half_series.py` | Why 1/2 + 1/4 + 1/8 + … = 1: the first halving walked slowly, a dashed outline tracking the still-empty region as every piece takes half of what's left — the gap always equals the last piece, so the pieces tile the whole square (~45s, short). |
| `BirthdayParadox` | `scenes/birthday_paradox/birthday_paradox.py` | The birthday paradox: a room fills one real person at a time while a chart tracks the running odds of a shared birthday — the mechanism (253 pairs, not 23 people, and 253/365 ≈ ln 2) tips the curve past 50% at exactly n=23, not the guessed 183 (~47s, short). |
| `MontyHall` | `scenes/monty_hall/monty_hall.py` | The Monty Hall problem: you pick door 1, the host is forced to open the only goat door — enumerating all 3 equally likely car placements shows switching wins 2 of 3 worlds, staying just 1 (~51s, short). |
| `EulersNumberScene` | `scenes/eulers_number/eulers_number.py` | Euler's number from compound interest — $1 at 100% interest, compounded once a year is $2, but twice/quarterly/monthly/daily climbs 2.25 → 2.4414 → 2.6130 → 2.7146, shrinking-gain tick marks showing why it never blows up, walling off at e ≈ 2.71828 (~49s, short). |
| `HarmonicDivergenceScene` | `scenes/harmonic_divergence/harmonic_divergence.py` | Why 1 + 1/2 + 1/3 + … diverges: a tower of stacked terms groups the classic Oresme way — 1/3+1/4, then 1/5..1/8, then 1/9..1/16 — each doubling batch beating 1/2, forever, so the total passes any line you draw (12,367 terms just to pass 10) (~51s, short). |
| `OddSquaresScene` | `scenes/odd_squares/odd_squares.py` | watch odd numbers wrap L-shaped layers around a growing square to build any perfect square, one odd number at a time (~48s, short). |
| `PointNineRepeatingScene` | `scenes/point_nine_repeating/point_nine_repeating.py` | Why 0.999… exactly equals 1: a bar standing for the number 1 fills in as each new 9 eats nine tenths of what's left, the dashed gap shrinking 0.1 → 0.01 → 0.001 (a zoom proves it's still there, just tiny), backed by the classic 10x − x algebra check — a gap smaller than every positive number can only be zero (~55s, short). |
| `NvCenter` | `scenes/nv_center/nv_center.py` | NV centres in diamond: swap one carbon lattice atom for nitrogen, pull out its neighbor into a vacancy that traps an electron's spin — green light drives it back through a quick bright path or a slow dark detour, and a nearby magnet swapping which one glows turns a single atom into a room-temperature magnetic-field sensor (~55s, short). |

## Making a new one

```sh
mkdir scenes/my_topic                       # one folder per topic
cp scenes/_template/_template.py scenes/my_topic/my_topic.py
tools/render.sh my_topic                    # draft render (480p15, fast)
uv run python tools/frames.py my_topic      # stills -> media/frames/ — LOOK at them
tools/render.sh my_topic final              # 1080p60, opens when done
```

The full workflow, the brand rules, and the gotchas that have already bitten us
are in **`CLAUDE.md`** — read it before writing a scene.

Or just ask Claude — one topic or a whole list. Each topic is produced
end-to-end by the `video-producer` agent (`.claude/agents/video-producer.md`,
Sonnet 5) running the make-video skill: verified math, step-by-step animation,
custom Lyria music, ElevenLabs voiceover. Fleet doctrine lives in `CLAUDE.md`.

## Layout

```
design.md            the brand guide — binding on all visual output
lib/brand.py         colors, fonts, rings, wordmark  (mirrors design.md)
lib/base.py          BrandShortScene: background, title/end cards, safe zones
lib/charts.py        PMFChart: bar charts with a convergence outline
lib/pmf.py           hypergeometric / binomial / poisson / normal
scenes/<topic>/      one folder per animation: <topic>.py scene, plus its
                     <topic>.beats.md beat sheet and <topic>.vo.txt narration
scenes/_template/    starting point for a new animation
tools/render.sh      render a scene (draft | final)
tools/frames.py      pull stills out of a render to check layout
tests/               numeric verification gates for lib/
assets/fonts/        Archivo Black + Space Mono
assets/voice/        voice-clone reference for the narration
cache/               regenerable data (OSM street networks)
media/               renders, music beds, voiceovers; media/final/ = done videos
```

Every scene subclasses `BrandShortScene`, which supplies the paper background,
the corner watermark, the title card, and the mandatory c∞lmath end card — so a new
animation is just the middle: draw the object, move one thing, land the fact.

## Notes

- Everything runs through `uv`; no manual venv. Manim bundles its own ffmpeg.
- LaTeX is **not** installed: scenes use `Text` with unicode (π, λ, →), never
  `MathTex`/`Tex`. To unlock LaTeX typography:
  `brew install --cask mactex-no-gui`, then restart the terminal.
