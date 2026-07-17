# odd_squares — beat sheet (rev 2 — addresses script-reviewer REVISE: line-length/pacing)

**Topic:** Why does adding up the first n odd numbers (1 + 3 + 5 + 7 + …)
always land exactly on a perfect square?

**Payoff in one sentence:** each new odd number is exactly the number of
tiles it takes to wrap one more L-shaped layer around the growing square,
so after n layers you've built an n-by-n square, and its tile count — n
times n — is the sum you just added up.

**Concrete anchor:** one growing square built out of small unit tiles (a
red-outlined grid on paper), starting as a single 1×1 tile and gaining one
L-shaped border of tiles per step. A running sum readout ("1, 1+3=4,
1+3+5=9…") and the square's current side length stay on screen and survive
every beat.

**Rev-2 note:** every narration line below was re-timed against ~2.5–2.7
words/second (the "10–14 words per 4–5s" pace). Long lines from rev 1 are
now split across two or three short cued lines within the same beat —
matching the timing mechanics in narration.md, where an un-cued line just
follows the previous one +gap. Total narration is now ~124 words across
13 lines spanning ~53s, leaving air for the end card inside the 60s cap.

## Hook (~0–5s)
On screen: title card only.
Title: "add up odd numbers --\n1, 3, 5, 7...\nwhy a square?"
Teaser: "no calculator. just tiles."
Narration line: "add up odd numbers — one, three, five, seven. why's it a
square?"
(Plants the tile-building picture used from setup onward; plain question,
no jargon yet.)

## Setup (~5–14s)
On screen: one lone unit tile (blue square, ink outline) appears, labeled
"1 tile". Stage label: "building a square". Readout: "sum: 1". A moment
later a small label "square number" fades in beside it.
Move: `Create` one unit square, hold; `FadeIn` the "square number" label.
Caption 1: "start with\none tile."
Caption 2: "that's a\nsquare number."
Narration line 1: "start as small as it gets — one tile. that's a
square."
Narration line 2: "that's a square number: the tile count of any square."
(Earns "square number" here: the picture on screen — a tile patch shaped
like a square — plus the everyday act of building it, then the name, in
two short breaths instead of one long run-on. Used freely after this
beat.)

## Step 1 — wrap an L-shaped layer, MECHANISM (~14–28s)
On screen, in two sequential moves:
(a) two new tiles appear across the top of the lone tile (a new top row).
(b) one more tile appears down the right side, meeting the top row at the
corner — completing an L wrapped around two edges. The group solidifies
into one solid 2×2 square. Readout updates: "sum: 1+3 = 4". Side-length
label updates "1 → 2".
Move: `FadeIn` the 2-tile top row first, hold briefly; then `FadeIn` the
1 side tile, then both settle to the square's color as one solid block;
`Transform` the readout.
Caption 1: "wrap an L:\ntop row of 2."
Caption 2: "+1 tile: 3\ntotal -- 2x2 square."
Narration line 1 (with top row): "now wrap an L-shaped layer — a two-wide
top row first."
Narration line 2 (with side tile): "plus one tile down the side, closing
the corner."
Narration line 3: "two plus one is three — your next odd number."
Narration line 4: "that's your two-by-two square: four tiles."
(Mechanism beat: explicitly shows WHY it takes exactly 3 tiles — the new
top row matches the new side length, plus one extra tile below it — not
just that the total became 4. Walked slowly, one short line per
sub-action, matching the two drawable moves on screen instead of
cramming the whole explanation into one line.)

## Step 2 — same move, one size up (~28–33s)
On screen: five new tiles wrap the 2×2 square the same way (three tiles
across the new top row, two more down the new side), growing it into a
solid 3×3 square. Readout: "sum: 1+3+5 = 9". Side length "2 → 3".
Move: `FadeIn` the 5-tile L (same brief two-tone choreography as step 1,
faster), `Transform` readout.
Caption: "same move again:\n+5 tiles."
Narration line: "same move again — five tiles makes a three-by-three:
nine tiles."

## Step 3 — accelerate (~33–37s)
On screen: seven new tiles wrap the 3×3 square in one quick beat, growing
it into a solid 4×4 square — no color breakdown this time, just the L
appearing and settling. Readout: "sum: 1+3+5+7 = 16". Side length "3 → 4".
Move: `FadeIn` the 7-tile L as one fast group, `Transform` readout.
Caption: "again: +7 tiles\n→ 4x4."
Narration line: "keep going — seven tiles this time: a four-by-four,
sixteen tiles."

## Payoff (~37–49s)
On screen, in two moments:
(a) pull back to show all four squares built so far in a row (1×1, 2×2,
3×3, 4×4) with their tile counts underneath.
(b) a yellow ring circles a general label that appears beside them: "n
odd numbers → n x n square".
Move: `FadeIn` the row of four squares (LaggedStart) while the mechanism
lines play; `Create` the yellow ring around the general statement as the
short payoff line lands.
Caption 1: "each odd number\n= one more layer."
Caption 2: "n odd numbers\n= an n-by-n square."
Narration line 1: "each odd number is exactly enough to wrap one more
layer."
Narration line 2: "so however many layers you add, you get a square that
wide."
Narration line 3 (short, the payoff): "and that's why it's a square."
(The general rule is now two short breaths instead of one 46-word line,
and the actual payoff — "and that's why it's a square" — stands alone as
its own short punch instead of being tacked onto the end of a long
sentence.)

## Recap (~49–53s) → end_card
On screen: the growing-square sequence flashes once more, fast (1, 4, 9,
16 tiles in order), then the end card (~53–58s).
Caption: "1, 4, 9, 16...\nodd numbers, wrapped."
Narration line: "one, four, nine, sixteen — just odd numbers, wrapped."
`end_card("odd numbers wrap\ninto perfect squares.", kicker="one L-shaped
layer at a time")`

## Mandatory checks
- (a) Payoff fits in one sentence: yes, see above.
- (b) Every step names the thing that moves: step1 = "2 tiles fade in as
  a top row, then 1 more tile fades in down the side, closing the L; the
  group solidifies into a solid 2x2 square"; step2 = "5 tiles wrap the
  2x2 square into a solid 3x3 square"; step3 = "7 tiles wrap the 3x3
  square into a solid 4x4 square"; payoff = "the row of four built
  squares fades in, then a yellow ring circles the general n-by-n
  statement".
- (c) Mechanism beat: step 1 explicitly explains WHY it takes exactly 3
  tiles to grow from 1x1 to 2x2 (a new top row the length of the new
  side, plus one more tile below it) — now shown and narrated as two
  separate drawable actions instead of one crowded line, so the mechanism
  gets the most careful pacing in the video. Steps 2–3 reuse the same
  explained move at increasing speed, which is what lets the payoff
  generalize it to any n without re-deriving it.
- Earned term: "square number" is defined in the setup beat (picture: the
  tile patch shaped like a square; everyday act: building it; then the
  name) and used freely afterward. No second earned term was needed — "odd
  number", "square", and "L-shaped" are all things a 15-year-old already
  owns or can see directly on screen, so the budget of two is not spent in
  full.
- Pacing self-audit (rev 2): every narration line now runs 6–12 words
  against a 3.5–5s (or shorter, for the intentionally punchy lines) slot
  at ~2.5–2.7 words/second — no line exceeds ~5s of speech. Total across
  13 lines is ~124 words / ~53s of beat-timeline, leaving room for the
  end card before the 60s cap. The three lines the reviewer flagged
  (step-1 mechanism, setup's "square number" definition, and the payoff)
  are each now split into 2–4 short lines instead of one run-on
  sentence; step 2's and the hook's word counts were independently
  trimmed per the reviewer's general note.
