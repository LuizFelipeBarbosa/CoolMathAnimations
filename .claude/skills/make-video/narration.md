# Writing narration that sounds like a person, and lands on the beats

Read this at two moments: drafting the beat sheet (phase 1) and writing
`scenes/<stem>/<stem>.vo.txt` (phase 6). The primary author at both moments is
the `script-writer` agent; the producer reads this too — it applies
timing-only trims in phase 6 and writes the files itself when the writer
can't launch (SKILL.md's fallback).

## The engine, and what it means for the writing

Default synthesis is **ElevenLabs `eleven_v3`** — the expressive model. It
performs what you write: punctuation, ellipses, questions, and inline audio
tags all change the delivery. Two consequences:

1. **Each line is an independent take** (v3 has no cross-line prosody
   stitching), so every line must carry its own energy in its own words.
   A line that reads flat on paper WILL sound flat.
2. **You direct the performance in text.** An ellipsis is a held pause. A
   question mark is a real rising question. A short sentence after a long
   one is a punch. An audio tag sets the read of the whole line.

Fallback chain if v3 misbehaves: `--model eleven_multilingual_v2` (stable;
the script auto-stitches prosody across lines and strips tags), then
`--engine f5` (free, local). Write for v3; the fallbacks degrade gracefully.

## Sound like a person, not a caption

The old house style — terse declaratives that mirror the captions — is what
made the videos sound robotic. The caption compresses; the voice TALKS.

- **Contractions, always.** "it's", "that's", "you'll", "won't". A script
  with zero contractions is a written document, not speech.
- **Talk TO someone.** "you", "we", "watch this", "look at the gap".
  Second person, present tense.
- **Ask before you reveal.** A question before each payoff makes the viewer
  predict: "So where does it all end up?" … "Exactly one."
- **Connective tissue between beats.** Start lines with the words people
  actually use to chain thoughts: "So…", "Now…", "But here's the thing…",
  "And that's the trick —". Un-connected lines are what makes narration
  feel like a slideshow.
- **Vary the rhythm.** Long explaining sentence, then a three-word punch.
  The payoff line is always the shortest line in the script.
- **React to the math.** The narrator is allowed to find it cool: "which is
  kind of ridiculous", "and it never misses". One reaction per video, at
  the payoff, not sprinkled everywhere.

### Audio tags (v3 only — use sparingly)

A square-bracket tag at the start of a line colors the whole take:
`[curious]`, `[excited]`, `[warm]`, `[whispers]`. Budget: **2–3 tags per
video**, typically `[curious]` on the hook and `[excited]` (or `[whispers]`
for the conspiratorial read) on the payoff. Untagged lines read neutral —
that's fine for setup/step lines. Never tag every line; constant excitement
is its own kind of robotic. Tags are stripped automatically for v2/f5.

## Explain step by step — the narration IS the explanation

Captions name what's on screen; the voice explains **why** and connects
steps. Rules:

- **One line per beat, one thought per line**, matching the captions beat
  for beat — same skeleton, never the same words. If the caption says
  "each piece takes half of what's left", the voice says WHY that matters:
  "Half of what's left — so there's always a little room to spare."
- **Never say a term the video hasn't drawn yet.** If the word "histogram"
  hasn't got a picture on screen, the voice says "this pile of bars".
- **Walk the first step slowly, in full**; later repetitions get summary
  lines ("same move again — half of what's left").
- **Full sentences with terminal punctuation.** The engine paces off
  punctuation; fragments rush.
- **Spell everything the way it should SOUND** — this text is heard, never
  seen: phi → "fie", π → "pie", 34 → "thirty four", ≈ → "about",
  n=6 → "n equals six", 1/2 → "a half".

## Clear to a high-schooler — the reviewer's rubric

Every script is cold-read by the `script-reviewer` agent (fresh context, no
knowledge of the visuals) at two gates: the beat sheet (G0) and the final
`.vo.txt` before synthesis (phase 6). Write to survive that cold read:

- **No-gap chain.** Each line must follow from the ones before it; every step
  answers "why did that happen?", not just "what happened". A move that
  appears from nowhere is a gap even when it's mathematically correct — earn
  the move in plain words first, or describe what the viewer literally sees
  instead of the operation's name.
- **Jargon gate.** No term a high-school student wouldn't already have
  (logarithm, convolve, standardize, distribution, asymptote…) unless an
  earlier line has explained it in plain words. Same rule as "never say a
  term the video hasn't drawn yet", applied to the ears alone.

The reviewer enforces this whole file, not just this section. Its verdict is
`PASS` or `REVISE` with quoted lines and suggested rewrites; comprehension
gaps block, cosmetic nits don't.

## Timing mechanics

- ~10–14 words ≈ 4–5 seconds spoken. A 45–60s video wants **9–14 lines**.
  If a beat's gap is 3s, its line gets ~8 words.
- Cue each line ~0.3–0.5s AFTER its beat's visual lands — voice confirms
  what the eye already sees, not the reverse. That's what the offset in
  `@<label>+0.4` is for.
- Un-cued lines follow the previous line + 0.4s gap (`--gap` default);
  use them for two-sentence beats, `@` only at beat boundaries.
- Leave AIR. v3 takes breathe on their own, but the track still needs
  ≥0.5s of silence between beats and ≥1s before the video ends. Wall-to-
  wall talk exhausts the viewer; the music bed fills the gaps.

### Cues are labels, not seconds

The scene records its beats during render: every `self.beat("<label>")`
call lands in a `beats.json` sidecar next to the mp4, with the exact
scene-time it fired. Cue lines to those labels — `@payoff+0.4` means
"0.4s after the payoff beat fires" — and `tools/voiceover.py` resolves
them against the sidecar of the render it muxes onto.

Never write raw-second cues (`@27.5`) in new scripts. Draft (15fps) and
final (60fps) renders quantize animation times differently, so a second
count tuned on the draft drifts on the final; labels resolve correctly
against both. (Raw seconds remain supported for the pre-sidecar scripts.)

The convergence pass: after first synthesis
(`tools/voiceover.py <stem> --no-mux --strict`), read the printed timing
table and fix until `--strict` exits 0. Adjusting a label offset is free
(segments cache on text + engine + settings); rewording re-synthesizes
only that line; touching scene waits costs a draft re-render (which
rewrites beats.json — cues follow automatically). Never `--force` — it
re-bills every line for nothing.

## File format + worked example

`#` lines are comments; blanks ignored; `@<label>+<offset>` cues a line
relative to a beat recorded by the scene (`@<seconds>` still works for
legacy scripts). The register to aim for:

```
# Narration for half_series (52s portrait render).
# Cues are @<beat-label>+<offset>, resolved against the render's
# beats.json at mux time. Labels come from the scene's self.beat() calls.
# Un-cued lines follow on. Spell words the way they should SOUND
# (phi -> "fie"). [tags] color a v3 take — 2-3 per video.
@hook+0.6 [curious] Add a half, plus a quarter, plus an eighth... and keep going forever. What do you get?
@setup+0.5 Okay — this square is our whole world. Its area is exactly one.
@step1+0.4 First move: take half of it. That's this piece — one half.
Now here's the rule. Every new piece grabs half of whatever's left over.
@steps+0.4 So a quarter... then an eighth... then a sixteenth. Watch how they spiral in.
@payoff+0.4 And look at the gap that's left. It's always the exact size of the last piece you added.
Which means the leftover keeps halving. It never hits zero — but it gets smaller than anything.
@recap+0.4 [whispers] So the pieces fill the whole square.
A half, plus a quarter, plus an eighth, forever... is exactly one. No rounding. Exactly.
```

Note the shape: a real question in the hook, "okay / now / so / which
means" chaining the steps, the first step walked slowly, a whispered
payoff, and the recap line doing the full sum out loud. Read your script
aloud once before synthesizing — anywhere you stumble, the voice will too.
