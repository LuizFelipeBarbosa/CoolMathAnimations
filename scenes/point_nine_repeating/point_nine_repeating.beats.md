# point_nine_repeating — beat sheet

**Topic:** Why 0.999… exactly equals 1 — not approximately, not "in the
limit as a fuzzy idea", but exactly the same number.

**Payoff in one sentence:** the gap between 0.999… and 1 shrinks past every
positive number you could name, and the only number that isn't negative
but is still that small is 0 — so the gap IS 0, and 0.999… IS 1.

**Concrete anchor:** one bar (a rectangle, red outline) that stands for the
number 1. A blue fill grows across it from the left as we write more 9s;
a dashed outline marks the still-empty gap at the right end. The bar and
its gap survive every beat.

**Script review history (beat sheet, G0): 3 cycles used (cap reached).**
Cycle 1 REVISE → fixed (step 4 narration earned the algebra move; payoff
register). Cycle 2 REVISE → fixed (planted "the nines never stop" in the
hook + setup so later finite digits read as "one round of an endless
process", gave step 2 its own hook line, spelled step 3's mechanism as a
full sentence). Cycle 3 REVISE, residual notes folded in below (introduce
"x" before using it in step 4; several lines were too long for their
window — rewritten shorter here; step 1 needed its own spoken WHY-a-tenth
line). Not re-invoked a 4th time per the 3-cycle cap; these fixes are
applied directly below. Final narration will get its own G4 review before
synthesis.

## Hook (~0-4.5s)
On screen: title card only.
Title: "zero point nine,\nnines forever —\nequal to 1?" Teaser: "not almost.
exactly."
Narration: "zero point nine, with nines that never stop... does that
really equal one?"
Plants "forever" up front so every later beat — which can only ever DRAW
a few digits — reads as one round of a process that never ends.

## Setup (~4.5-11s)
On screen: draw the red-outlined bar, labeled "this bar is the number 1".
Stage label (top-left): blue "0.9…" with red "→ 1" under it — the object
that moves vs. the target.
Move: `Create(bar)`, hold. Nothing else moves yet — one anchor, one label,
both on screen before step 1 starts.
Narration: "this bar is the number one. and the nines never stop — no
matter how far you go, there's always another one."

## Step 1 — slow, complete (~11-20s)
Move: fill 90% of the bar blue (GrowFromEdge from the left). Dashed ink
outline appears over the remaining 10% marking the gap. Readout: "value
0.9 / gap 0.1". Three separate held moments: fill lands, readout appears,
then the caption changes — each holds ~0.8s+.
Caption: "point nine — how\nfar is that from 1?" then "one slice left,\nout of ten."
Narration: "point nine already fills nine of the ten equal slices. one
slice — one tenth of the bar — is still empty."

## Step 2 — medium (~20-25.5s)
Move: add another 9 (fills 90% of what remained), total 0.99, dashed gap
shrinks to 1% of the bar. Readout updates. Stage label blue text
transforms "0.9…" → "0.99…".
Caption: "add another 9 —\nthe gap shrinks by 10x."
Narration: "add one more nine, and the gap shrinks again — ten times
smaller. why ten? watch."

## Step 3 — MECHANISM (~25.5-33s)
Move: add a third 9, total 0.999, gap shrinks to 0.1% of the bar (now
visually tiny). Zoom the whole bar group toward the gap (scale + shift)
to show it's still there, just tiny, then return to normal scale.
Caption: "every new 9 eats\n9/10 of what's left."
Narration: "here's why. each new nine eats nine tenths of whatever gap
is left. that's what divides it by ten — every time, forever."
Readout updates to "value 0.999 / gap 0.001".

## Step 4 — the algebra check (~33-42s)
On screen: switch briefly to a small stack of text lines (no bar) showing
the classic move: "x = 0.999…" → "10x = 9.999…" → "10x − x = 9" → "x = 1".
Caption: "a second check:\nx = 0.999…"
Narration (introduces x before using it, per review): "here's a second
check. call the repeating number x. times ten, subtract the original —
the nines cancel, leaving nine equals nine x. so x is exactly one."
This is a SECOND, independent confirmation — not the mechanism (that was
step 3's shrinking gap) — kept short so the vanishing-gap idea stays the
star.

## Payoff (~42-53s)
Move: back on the bar/gap anchor. The dashed gap — now representing a
number smaller than 0.1, 0.01, 0.001, and every positive number you could
ever name — is emphasized (yellow flash) and then vanishes (the fill
completes to the full red outline, gap disappears).
Caption: "smaller than every\npositive number? that's 0."
Narration (two lines — long explainer, then the short punch, per the
"vary rhythm" rule): "the gap keeps shrinking, and it can never flip
negative — it drops below every positive number you could ever name."
then "the only number that small? zero." then "so the gap is zero."
Stage label: red "→ 1" and blue "0.999…" merge/overlap — same object now.

## Recap (~53-58s)
Caption: "so 0.999… and 1\nare the same number." Readout: "gap = 0".
Narration: "so zero point nine repeating, and one, are the same number.
no rounding. exactly."
Then `end_card("0.999… equals 1 —\nnot almost. exactly.", kicker="the gap is zero")`.

## Mandatory checks
- (a) payoff fits in one sentence: yes, see above.
- (b) every step names the thing that moves: step1 = "fill grows to 90%,
  gap outline appears"; step2 = "fill grows to 99%, gap outline shrinks";
  step3 = "fill grows to 99.9%, gap outline shrinks again, camera zooms
  on it"; step4 = "algebra lines appear/transform in sequence"; payoff =
  "gap outline flashes yellow and vanishes".
- (c) mechanism beat: step 3 explicitly explains WHY (each new 9 eats
  9/10 of the remaining gap, not just states that it shrinks).
