# Animation craft — motion, transitions, and step-by-step staging

Read this before writing `construct()` (phase 3). CLAUDE.md owns brand and
layout; this file owns HOW THINGS MOVE. The failure modes it exists to
kill: pop-in/pop-out slideshows, two unrelated things moving at once,
abstract objects nobody introduced, and beats that hard-cut between
unrelated pictures.

## Concrete before general — the anti-abstraction rules

1. **Anchor the video in ONE concrete instance with real numbers.** Not
   "a distribution" — 12 tickets, 3 winners. Not "a square of area 1" —
   this square, watch me halve it. The general statement appears only at
   the payoff, after the instance has done the work.
2. **Introduce every object before using it.** Draw it, hold, label it,
   hold again (~0.8s). Two labeled objects on screen before anything moves.
   If a viewer can't name everything on screen, the next step is noise.
3. **Do step one SLOWLY and completely** — show the action, the result,
   and the updated readout as three separate moments. Then accelerate:
   steps two and three at medium speed, the rest as a quick rhythm.
   `run_times = [2.0, 1.2, 0.9, 0.6, 0.5, ...]` is the shape.
4. **One change per play() — and say it first.** Caption (and narration)
   announce the move, THEN the move happens. Never change the art and the
   framing text in the same instant a new concept lands.
5. **Show the mechanism, not just the outcome.** "It converges" is an
   outcome. The step that EXPLAINS (the gap equals the last piece; the
   recentering that pins the bell) gets its own beat with the yellow
   accent on the one thing that matters.

## Transitions — nothing pops, nothing hard-cuts

- **Morph related things; never delete-and-redraw.** If the new picture is
  a version of the old one, `ReplacementTransform` / `TransformMatchingShapes`
  / `FadeTransform` it. `PMFChart` keeps submobject counts stable exactly
  so `Transform` works — use it.
- **Captions cross-fade in place**: `self.play(FadeOut(old), FadeIn(new))`
  in ONE play call, not two (two calls = a blank-caption flash frame).
  Same for readouts.
- **Entrances have direction.** `FadeIn(m, shift=UP*0.3)` from where it
  conceptually comes from; `Create()`/`Write()` for things being
  constructed; `GrowFromCenter`/`GrowFromEdge` for things that appear at a
  place. Bare `self.add()` mid-scene is a pop — only legal for the
  watermark.
- **Exits have purpose.** Retired objects fade toward where their
  information goes (`FadeOut(label, shift=DOWN*0.3)`) or shrink into the
  object that absorbed them. Retire labels BEFORE the art grows over them.
- **Keep an anchor across beats.** At least one object survives every beat
  boundary (the square, the map, the axes) — usually moving/scaling to its
  next role (`anchor.animate.scale(0.6).to_edge(...)`). A frame where
  everything is new is a hard cut; the only allowed hard cuts are the
  title card and the end card.
- **Groups stagger.** Many similar things enter with
  `LaggedStart(*[FadeIn(b, shift=UP*0.2) for b in bars], lag_ratio=0.08)`,
  never simultaneously — simultaneous group pops read as a slide change.

## Pacing and emphasis

- **Rate functions are the difference between animation and motion.**
  Default `smooth` is fine for moves; use `rate_functions.ease_out_cubic`
  for entrances (fast arrival, soft landing), `ease_in_out_sine` for
  back-and-forth, `there_and_back` for a nudge. Never `linear` except for
  rolling/tracing where constant speed IS the point.
- **Hold after every new idea.** ≥0.8s after a label lands, ≥1.2s after
  the payoff. The viewer reads at phone speed; motion during reading is
  lost.
- **Emphasize ONE thing at the payoff** — `Indicate`, `Flash`, or
  `Circumscribe` on the object that carries the fact, in yellow (that's
  the one yellow accent). Emphasis loses all meaning if used before the
  payoff; ≤2 emphasis effects per video.
- **Zoom, don't teleport.** To inspect a detail, scale-and-shift the whole
  art group toward it (`self.play(art.animate.scale(1.8).move_to(...))`),
  hold, then return. Portrait has vertical room — use it.
- **Numbers count up, they don't jump**, when the count IS the story:
  discrete stages with a `Transform`ed readout per stage (never
  `always_redraw` Text — see gotchas). The rhythm of updates carries the
  acceleration.

## Beat-boundary QA (feeds phase 5)

Pull every beat boundary ±0.4s in one shot from the render's recorded
beats (`uv run python tools/frames.py <stem> --beats --guides` — the
frames print labeled by beat; requires the scene's `self.beat()` calls).
Check:
- something persists across the boundary (the anchor),
- no frame where a caption is missing (cross-fade done in one play call),
- mid-transform frames don't overlap text with art,
- the emphasized object at the payoff is the ONLY thing moving then.
