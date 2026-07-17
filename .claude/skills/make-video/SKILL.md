---
name: make-video
description: >
  Produce one complete c∞lmath short end-to-end from a topic question,
  unattended and script-first: beat sheet (authored by the script-writer
  agent, gated by script-reviewer) → verified math → portrait Manim scene
  built FROM the beat sheet → draft render → frame-QA loop → narration
  (script-writer again) + timing pass → final render → Lyria music bed
  → ElevenLabs voiceover → muxed <Scene>_vo.mp4 → README row. Paid steps
  (ElevenLabs, Lyria) run by default; on failure they fall back or are
  skipped WITH a report, never silently. Use when the user asks to make,
  create, or produce a new video/short/animation explaining a concept.
  args: the concept, plus optional constraints (length, style, music
  flavor, "skip music", "use f5").
argument-hint: <topic question, e.g. "why does the birthday paradox work?">
---

# make-video — the full production pipeline

CLAUDE.md owns the craft (brand rules, layout helpers, safe zones, gotchas).
This skill owns the orchestration — sequencing, quality gates, iteration
caps, failure policy — plus two craft references of its own:
[animation.md](animation.md) (motion, transitions, step-by-step staging)
and [narration.md](narration.md) (humanlike voice writing + timing). Where
CLAUDE.md and this file seem to disagree on craft, CLAUDE.md wins.

## Contract

- Input: ONE concept. Output: one finished `<Scene>_vo.mp4` (**target
  45–60s**, hard cap 60s — the platform limit), plus `scenes/<stem>/<stem>.py`,
  `scenes/<stem>/<stem>.beats.md`, `scenes/<stem>/<stem>.vo.txt`, `media/music/<stem>.mp3`,
  a README row, and a final report.
- One idea per video — but explained STEP BY STEP, anchored in one
  concrete instance with real numbers. Don't compress the explanation to
  hit a shorter runtime; use the room. If the concept needs two ideas,
  pick the better half and say so in the report.
- Run unattended: never stop to ask questions mid-pipeline. Make the call,
  log it, keep moving. Halt only on the hard stops in the failure policy.
- Every deviation (skipped music, engine fallback, residual layout issue)
  MUST appear in the final report. Silent degradation is the one forbidden
  failure mode.

## Preflight

1. Derive a snake_case `<stem>` from the topic (e.g. `birthday_paradox`).
   Collision-check it: `tools/register.py <stem> --precheck` (exit 0 = free).
2. Check paid-step feasibility now (informational — missing keys select
   fallbacks later, they don't stop the run): `GEMINI_API_KEY` in `.env`
   for music; `assets/voice/elevenlabs.json` or `.env` ElevenLabs keys for VO.

## Fleet mode (running as the `video-producer` subagent)

When a `<stem>` is pre-assigned by the orchestrator, three overrides apply
(everything else is identical):
1. Use the assigned stem verbatim. Still collision-check it; on collision,
   abort with a `FAILED: stem collision` report instead of renaming — the
   orchestrator dedupes.
2. Phase 8 music is REQUIRED — no skipping by preference, always a
   topic-tailored `--flavor`. The failure ladder is unchanged.
3. Phase 10: do NOT edit README.md — still run `tools/register.py` (it
   only copies to `media/final/` and prints; it never edits README), and
   emit its printed `README_ROW:` line verbatim in the final report; the
   orchestrator registers all rows in one edit.

## Pipeline spine

| # | Phase | Command | Gate |
|---|---|---|---|
| 1 | Concept → beat sheet | `script-writer` agent writes `scenes/<stem>/<stem>.beats.md`; script review | G0 |
| 2 | Verify the math | `uv run python -` snippet | G1 hard |
| 3 | Write the scene FROM the beat sheet | `mkdir scenes/<stem> && cp scenes/_template/_template.py scenes/<stem>/<stem>.py` | — |
| 4 | Draft render | `tools/render.sh <stem>` | G2 hard |
| 5 | Frame QA loop | `uv run python tools/frames.py <stem> --beats --guides` + Read PNGs | G3 hard |
| 6 | Narration + timing pass | `script-writer` agent writes `.vo.txt`; script review; `tools/voiceover.py <stem> --no-mux --strict` | G4 |
| 7 | Final render | `tools/render.sh <stem> final` | G5 hard |
| 8 | Music bed | `tools/music.py <stem> --flavor "..."` — may start in the background any time after G3 passes | soft |
| 9 | VO + mux | `tools/voiceover.py <stem> --music --strict` | G6 |
| 10 | Register + report | `tools/register.py <stem> --desc "..."`; append its row to README (fleet: report row, don't edit) | G7 |

Deliberate reorder vs CLAUDE.md's manual steps: the **timing pass (6) runs
against the draft, before the final render (7)**. VO segments cache per
line and a draft re-render is cheap — so if narration forces a scene
`wait()` change, it costs a draft re-render, not a 1080p60 one. The final
render then happens exactly once, and step 9 is a cache-hit + mux. Note
the draft and final do NOT share exact beat times (manim quantizes every
play/wait to the frame rate — 15fps vs 60fps drifts by up to a few tenths
over a full short); that's why narration cues are symbolic `@<label>`
references, resolved by `tools/voiceover.py` against the `beats.json`
sidecar of whichever render it muxes onto — never hand-baked seconds.

## Phase details

### 1. Concept → beat sheet (G0)
**The script comes first; the visuals are built from it.** The beat sheet
is the single source of truth for what the video shows, says, and captions
— and it is AUTHORED by the dedicated `script-writer` agent (the
high-school-clarity specialist: its definition ladder replaces or plainly
defines every technical term before use). Invoke it headlessly:
```sh
claude --agent script-writer --allowedTools "Read Write Edit Glob Grep" -p \
  "Deliverable: BEAT_SHEET. Topic: <topic>. Stem: <stem>.
   Constraints: <per-video constraints, or 'none'>."
```
It writes `scenes/<stem>/<stem>.beats.md` — a file, so the script reviewer can
cold-read it. The structure is **hook / setup / steps ×2–4 / payoff /
recap** — per beat: what's on screen, the one narration line, estimated
seconds. Narration and captions are the same skeleton (see
[narration.md](narration.md)); the hook is a question a 15-year-old would
stop scrolling for.

Beat-sheet rules the writer follows (the anti-abstraction gate — check its
output against them before accepting):
- **Pick the concrete anchor first**: one specific instance with real
  numbers (12 tickets 3 winners, THIS square, THESE streets) that survives
  the whole video. Every beat acts on the anchor.
- **Each step is one drawable action** — "halve the remaining strip",
  "slide the histogram to zero" — not a statement. If you can't say what
  moves, it's not a step.
- At least one step shows the **mechanism** (why the fact is true), not
  just the outcome.
- If the writer's report flags `NARROWING` (topic needs more than two
  defined terms → too big for one short), accept the narrower concept and
  surface the narrowing in your final report.

Then the **script review** — fresh eyes on the explanation chain, from a
reviewer that has never seen the writer's reasoning or your visuals:
```sh
claude --agent script-reviewer --allowedTools "Read Glob Grep" -p \
  "Checkpoint: BEAT_SHEET. Topic: <topic>. Review scenes/<stem>/<stem>.beats.md."
```
`VERDICT: REVISE` → re-invoke the `script-writer` with the reviewer's
findings verbatim ("Deliverable: BEAT_SHEET revision. ... Reviewer
findings: <numbered issues>"); the writer treats no-gap and jargon
findings as binding. Cap 3 writer↔reviewer cycles — a gap caught here is
free; the same gap at phase 6 costs a scene change.

Writer fallback: if `claude --agent script-writer` fails to launch, retry
once; else write the beat sheet yourself following the rules above and
narration.md, and report the fallback — never skip the phase, never let
the writer kill the run.

**G0: (a) the payoff fits in one sentence; (b) every step names the thing
that moves; (c) reviewer PASS on the beat sheet. Fail (a) or (b) → narrow
the concept now, not after 40 minutes of rendering.**

### 2. Verify the math (G1 — hard)
State the expected values BEFORE running, then print them with a throwaway
`uv run python -` snippet. **Pass: the printed numbers match the claim the
payoff makes.** Fail: fix the math or the concept; write no scene code
until green. Reusable math goes in `lib/` (pattern: `lib/pmf.py`), not
inline in the scene.

### 3. Write the scene FROM the beat sheet
`mkdir scenes/<stem> && cp scenes/_template/_template.py scenes/<stem>/<stem>.py`. **The reviewed beat sheet is
the scene's specification** — translate it, don't reinvent it:
- one beat = one block of `construct()`, in beat-sheet order;
- every caption is that beat's narration line condensed to caption length
  (≤ ~28 chars/line) — same skeleton, same defined-term vocabulary, never
  a term the script didn't earn;
- the drawable action each step names is exactly what animates;
- the anchor the sheet picked is the object that survives every beat.

If a beat proves undrawable or layout-infeasible, change the SCENE'S
implementation freely — but if that forces a change to the explanation
chain (a step added/removed/reordered, a different mechanism shown),
update `scenes/<stem>/<stem>.beats.md` to match, re-run the G0 script review on
the updated sheet, and record the deviation in the final report. Script
and visuals must never drift apart silently.

Keep the sys.path bootstrap and
module-level `use_portrait()`. Follow CLAUDE.md (layout helpers, brand
compliance, gotchas — LaTeX is not installed, `Text` + unicode only) and
**[animation.md](animation.md)** for motion: morph don't hard-cut, one
anchor object across every beat boundary, cross-fade captions in a single
`play()`, first step slow then accelerate, ≤2 emphasis effects saved for
the payoff. Open every beat block with a **`self.beat("<label>")`** call
(the template shows the pattern: `hook`, `setup`, `step1`, …, `payoff`,
`end` — lowercase snake, one per beat-sheet beat). Rendering then writes
ground-truth beat timestamps to a `beats.json` sidecar next to the mp4 —
no hand-estimated ledger, no title/end-card guesswork; narration cues
(phase 6) and motion QA (phase 5) both read it.

### 4–5. Draft render + frame QA loop (G2, G3 — hard)
```sh
tools/render.sh <stem>                             # draft 480×854@15
uv run python tools/frames.py <stem> --guides      # 7 stills, safe zone drawn
```
**G2:** render exits 0 and its log shows `beats -> .../beats.json`. On
error, check CLAUDE.md "Gotchas" first (MathTex, `set_opacity` on rings,
`always_redraw` Text, Transform submobject counts). Cap 5 fix attempts →
hard stop + report.

**G3 — the vision gate. READ every PNG.** Per-frame checklist:
- nothing meaningful outside the safe zone x∈[−3.6, 3.2], y∈[−5.2, 6.3]
  (`--guides` draws that box in red on each still — check nothing that
  matters touches or crosses the line)
- no text overlap, nothing clipped at a frame edge
- captions above the art, ≤2 lines, legible at phone scale
- brand: paper background, stroke-only rings, no Manim default colors
- last frame = the end card

Then the **motion QA** from [animation.md](animation.md):
```sh
uv run python tools/frames.py <stem> --beats --guides
```
pulls every beat boundary ±0.4s automatically from `beats.json` (frames
print labeled `[hook] ...`, `[setup] ...`; the tool refuses a stale or
partial sidecar — re-render, never hand-edit it). Check an anchor
persists across each boundary, no blank-caption flash, no mid-`Transform`
overlap. Fix → re-render → re-extract → re-read; **never exit the loop on
a fixed-but-unverified frame.** Cap 5 cycles; past that, hard stop before
spending money and report the residual issues.

After the last clean draft, enforce **45–60s** (the duration `frames.py`
prints, which must match the sidecar's `end`) here, before anything paid;
trim or extend waits if needed (then re-verify).

### 6. Narration + timing pass (G4)
The narration is AUTHORED by the `script-writer` agent against the beat
map the draft render recorded — read `beats.json` (next to the draft mp4)
and pass its labels + times in the prompt; the writer stops rather than
guess timings without one:
```sh
claude --agent script-writer --allowedTools "Read Write Edit Glob Grep" -p \
  "Deliverable: FINAL_SCRIPT. Topic: <topic>. Stem: <stem>.
   Beat map (label → draft seconds): <from the draft's beats.json>.
   Constraints: <per-video constraints, or 'none'>."
```
It writes `scenes/<stem>/<stem>.vo.txt` per [narration.md](narration.md): one
`@<label>+<offset>` cue per beat (e.g. `@payoff+0.4` — symbolic labels,
NEVER raw seconds; voiceover.py resolves them against the beats.json of
whichever render it muxes, so cues survive the draft→final timing drift),
conversational register (contractions, questions, connective tissue),
2–3 v3 audio tags, phonetic spellings, full punctuated sentences — the
same skeleton as the beat sheet, never the same words. (Same fallback as
phase 1: retry once, else write it yourself and report.)

Then the **script review**, BEFORE the first synthesis — rewording is free
until ElevenLabs has billed a line:
```sh
claude --agent script-reviewer --allowedTools "Read Glob Grep" -p \
  "Checkpoint: FINAL_SCRIPT. Topic: <topic>. Review scenes/<stem>/<stem>.vo.txt.
   The scene is already rendered: prefer wording-only rewrites that keep
   each line's spoken length similar; anything marked [needs scene change]
   costs a draft re-render, take it only for a real comprehension gap."
```
`VERDICT: REVISE` → re-invoke the `script-writer` with the reviewer's
findings verbatim; cap 3 writer↔reviewer cycles. Division of labor from
here on: COMPREHENSION changes (a gap, an unearned term, a rewritten
explanation) go through the writer; TIMING-ONLY trims during G4 below
(cutting a filler word, tightening a line that overruns its beat) you make
yourself — they must not change what the line claims or introduce any new
term. First synthesis:
```sh
tools/voiceover.py <stem> --no-mux --strict
```
**G4 — exit code 0.** `--strict` machine-checks the timing table: no cue
overlaps, narration doesn't outrun the video, and it ends ≥1s before video
end (exit 2 + printed `WARNING:` lines otherwise). Also sanity-read the
table: each cued line should start ≈ its beat and end before the next
beat's cue. Fix in cost order:
1. adjust `@<label>` offsets (free — segments cache on text),
2. trim/reword a line (re-synthesizes only that line),
3. add/cut a scene `wait()` (draft re-render refreshes beats.json; redo
   step 5's duration check — last resort, but this is exactly why the
   timing pass precedes the final render). Never pass `--force`; the
   cache keys on text.

### 7. Final render (G5 — hard)
```sh
tools/render.sh <stem> final             # 1080×1920@60
```
The script prints the rendered path + duration and **exits 3 if over the
60s platform cap** (cut waits, re-render). Target 45–60s. It opens a
player only on a TTY (or with a third arg `open`) — unattended runs stay
headless. The final render also rewrites `beats.json` next to the final
mp4, which is what phase 9's label cues resolve against.

### 8. Music bed (soft gate)
Write a one-sentence `--flavor` — this video's twist on the fixed chip-funk
base in `tools/music.py` (mood of the concept: mysterious, triumphant,
bouncy…). Then:
```sh
tools/music.py <stem> --flavor "..."     # → media/music/<stem>.mp3
```
The flavor depends only on the topic, so this MAY be launched in the
background as soon as G3 passes (paid steps are unlocked from there) —
the Lyria latency then overlaps phases 6–7 instead of extending the run.
Failure is non-fatal: retry once on a transient API error; on missing
`GEMINI_API_KEY` or repeated failure, skip music, run step 9 without
`--music`, and put the exact recovery command in the report
(`tools/music.py <stem> --flavor "..." &&
tools/voiceover.py <stem> --music`).

### 9. Voiceover + mux (G6)
```sh
tools/voiceover.py <stem> --music --strict   # drop --music if step 8 failed
```
Segments are cache hits from step 6; this run resolves the `@<label>` cues
against the FINAL render's beats.json and muxes onto it (it picks the
newest best-quality render) with the bed ducked under speech.
**G6:** exit code 0 (`--strict` re-checks the timing against the final
render; a stale/partial sidecar is refused — re-render, don't hand-edit).
Validation of the muxed file happens in phase 10 via `tools/register.py`.
ElevenLabs failure ladder: retry once on 5xx →
`--model eleven_multilingual_v2` (stable model, auto prosody-stitching) →
`--engine f5` (free, local; caches don't collide) — report whichever swap
happened. Everything dead: ship the final render without VO, still
register it, report prominently.

### 10. Register + report (G7)
```sh
tools/register.py <stem> --desc "One-sentence description"
```
One command does the finish line: finds the newest `<Scene>_vo.mp4`
(quality-dir agnostic), ffprobe-validates it (1080×1920, one audio
stream, ≤60s hard — exit 3 over cap; 45–60s warned), copies it into
`media/final/` (copy, not move — pipeline paths stay intact), and prints
the ready-to-paste `README_ROW:` line with the duration filled in. (If VO
was skipped per the failure ladder, add `--allow-no-vo` to register the
plain final render instead.)

Append the printed row to the README.md table (fleet: report it, don't
edit). Then the **final report** to the user:
- path of `<Scene>_vo.mp4` + duration
- the beat table (beat → time → narration line)
- paid actions taken (ElevenLabs characters synthesized, Lyria calls)
- **Deviations:** anything skipped, fallen back, or residual — or "none"
- the listen reminder: timing was verified numerically, but a human must
  LISTEN before uploading — v3 takes vary in energy, and pacing and
  pronunciation can't be read. Re-roll a single weak line by rewording it
  slightly, or `--seed <other>` for a different take (re-bills every line,
  so prefer rewording).

## Failure policy

Degrade loudly, never silently. Only the core deliverable halts the run.

| Failure | Behavior |
|---|---|
| Draft/final render error | Fix + retry ≤5 (gotchas first), then hard stop + report |
| Frame QA won't converge | ≤5 cycles, then hard stop BEFORE paid steps + report |
| Writer↔reviewer loop won't converge (either checkpoint) | ≤3 cycles, then proceed with the best version; reviewer's residual objections go verbatim into the report's deviations |
| Headless `claude --agent script-writer` fails to launch | Retry once; else write the script yourself per SKILL.md phase rules + narration.md and report the fallback — never skip the phase silently, never let it kill the run |
| Headless `claude --agent script-reviewer` fails to launch | Retry once; else self-review against narration.md's rubric and report the fallback — never skip review silently, never let it kill the run |
| `music.py` fails | Retry once if transient; else skip music, report recovery command |
| ElevenLabs v3 fails | Retry once on 5xx → `--model eleven_multilingual_v2` → `--engine f5`; report the swap |
| Both TTS engines fail | Ship without VO, still register (`--allow-no-vo`), report prominently |
| `--strict` timing gate fails (exit 2) | Gate failure — fix label offsets/text/waits; never ship with it |
| Stale or partial `beats.json` refused | Re-render the scene (that rewrites the sidecar); NEVER hand-edit it |
| ffmpeg/ffprobe missing | Fatal — environment problem, report immediately |
