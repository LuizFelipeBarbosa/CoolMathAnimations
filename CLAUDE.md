# cool-algorithm-visuals

Short (45–60s) Manim explainer videos of cool math facts, for school, on the
**coolmathanimations** channel — published as TikTok / Instagram Reels /
YouTube Shorts.

**EVERY GENERATED VIDEO IS FOR TIKTOK/REELS/SHORTS**: 9:16 portrait,
1080×1920, phone-first, under 60 seconds. Subclass `BrandShortScene` and call
`use_portrait()` at import time — no exceptions for new videos. `BrandScene`
(16:9 landscape) exists only so the three pre-shorts scenes still render;
never use it for anything new.

## Layout

```
design.md            THE BRAND GUIDE — binding on all visual output
lib/brand.py         colors, fonts, rings, wordmark  (mirrors design.md)
lib/base.py          BrandScene (legacy 16:9) + BrandShortScene (9:16 shorts),
                     use_portrait(), safe layout zones, title/end cards
lib/charts.py        PMFChart: bar charts with a convergence outline
lib/pmf.py           hypergeometric / binomial / poisson / normal
lib/fibonacci.py     Fibonacci square tiling + its continuous quarter-arc spiral
lib/osm.py           lower-NYC street network (cached in cache/osm/)
lib/pathfind.py      the four search algorithms of the pathfinding series
scenes/<topic>/      ONE FOLDER PER ANIMATION, filenames keep the stem:
                     <topic>.py scene + <topic>.beats.md beat sheet +
                     <topic>.vo.txt narration
scenes/_template/    _template.py — copy this to start a new animation
tools/render.sh      tools/render.sh <scene> [draft|final]
tools/frames.py      pull stills out of a render to check layout
tools/voiceover.py   synthesize narration (Luiz's cloned voice) + mux onto
                     render; --music ducks a bed from media/music/<stem>.mp3
tools/music.py       generate this video's music bed with Google Lyria 3
                     (fixed chip-funk base prompt + per-video --flavor;
                     needs GEMINI_API_KEY)
tools/register.py    validate + copy a finished video into media/final/
tests/               numeric verification gates (verify_lib, verify_pathfind)
assets/voice/        F5-TTS reference: ref.wav + its exact transcript ref.txt
assets/fonts/        Archivo Black + Space Mono (registered by lib.brand)
cache/               regenerable data caches (OSM graphml; gitignored)
media/               renders (gitignored-scale output; don't hand-edit)
```

# HOW TO CREATE A NEW ANIMATION

Follow this every time. Do not improvise a new structure.

### 1. Scaffold
Make `scenes/<topic>/` and copy `scenes/_template/_template.py` to
`scenes/<topic>/<topic>.py` (the folder holds the scene plus its
`.beats.md` / `.vo.txt` sidecars; filenames keep the stem so manim's
output dirs stay unique). The scene class MUST
subclass `BrandShortScene` (`tools/render.sh` discovers the class by looking
for that base, or legacy `BrandScene`). Scene files start with the two-line
`sys.path` bootstrap so `from lib... import` works — keep it — and MUST call
`use_portrait()` right after the imports, at module level: it flips manim's
frame and pixel dimensions to portrait before the scene is instantiated
(BrandShortScene raises at setup if you forget).

### 2. Write the math first, separately
Before animating, verify the numbers in a throwaway `uv run python -` snippet:
print the values you are about to plot and confirm they do what you claim.
An animation of a wrong limit is worse than no animation. Reusable math goes
in `lib/` (e.g. `lib/pmf.py`), not inline in the scene.

### 3. Structure: hook → setup → steps → payoff, one idea
1. **Hook** — `self.title_card(question, teaser)`. Ask it in plain words.
2. **Setup** — draw the concrete anchor (one specific instance with real
   numbers — THIS square, THESE 12 tickets), label every object, hold.
3. **Steps ×2–4** — change ONE drawable thing per step, with
   `self.caption()` naming the move and `self.readout()` showing live
   values. Walk step one slowly and completely, then accelerate. At least
   one step shows the MECHANISM (why it works), not just the outcome.
4. **Payoff** — the fact lands on the anchor (one yellow emphasis), a
   recap beat states it in general, then `self.end_card(recap)` (mandatory).

Aim for 45–60s — use the room to explain step by step; never compress the
explanation to run shorter. 60s is the hard platform cutoff. One idea per
video. If it needs two ideas, make two videos.

**Motion:** morph, don't hard-cut — `ReplacementTransform`/`FadeTransform`
between related objects, captions/readouts cross-fade in ONE `play()` call,
one anchor object survives every beat boundary, entrances directional
(`FadeIn(m, shift=...)`, never bare `add()` mid-scene), group reveals via
`LaggedStart`. Full motion rules: `.claude/skills/make-video/animation.md`.

### 4. Use the layout helpers, never raw coordinates for text
`self.stage_label()` (top-left), `self.readout()` (under the stage label in
portrait; top-right in legacy landscape), `self.caption()` (above the art),
`self.note()` (under a caption). They exist because text placed by hand ends
up clipped off the frame or buried under the shorts-player UI.

Portrait stack (top to bottom, one column): stage label from y = +6.3,
readout under it, caption at y ≈ +3.3 (leave clear air under the readout —
never nudge a caption back up toward it), art centered ≈ y = −0.5; charts take
`width=SHORT_CHART_WIDTH (7.4), baseline=SHORT_CHART_BASELINE (−4.6),
height=SHORT_CHART_HEIGHT (3.6)` from `lib.base`.

### 5. Verify by LOOKING at it — required, not optional
```sh
tools/render.sh <topic>                        # draft: 480×854@15 (portrait)
uv run python tools/frames.py <topic> --beats --guides   # labeled stills,
                                               # safe zone drawn in red
```
(`--beats` pulls every beat boundary ±0.4s from the `beats.json` the render
wrote — the scene's `self.beat("<label>")` calls record it; `--guides`
draws the safe-zone box.) Then actually Read those PNGs. A clean render
means nothing: text overlaps, clipped captions, and hidden mobjects only
show up in the image. Fix, re-render, re-check. Only when the stills are
right:
```sh
tools/render.sh <topic> final    # 1080p60; prints duration, exits 3 if >60s
                                 # (opens the file only on a TTY / with "open")
```

### 6. Voiceover (optional but standard for uploads)
Write `scenes/<topic>/<topic>.vo.txt` — one narration line per row, plain words,
matching the captions beat for beat. Before synthesizing, the script must
pass the `script-reviewer` agent (cold-read clarity gate — a high-schooler
must be able to follow the words alone; rubric in
`.claude/skills/make-video/narration.md`):
`claude --agent script-reviewer --allowedTools "Read Glob Grep" -p
"Checkpoint: FINAL_SCRIPT. Topic: <topic>. Review scenes/<stem>/<stem>.vo.txt."` Prefix a line with `@<label>+<offset>`
(e.g. `@payoff+0.4` — a beat label from the scene's `self.beat()` calls,
resolved against the render's `beats.json` at mux time; raw `@<seconds>`
still works for legacy scripts) to cue it to a moment in the video;
un-cued lines follow the previous one. Then:
```sh
tools/voiceover.py <topic> --strict   # synthesize + mux -> <Scene>_vo.mp4
                                      # (exit 2 on any timing warning)
```
It speaks in Luiz's cloned voice — default engine is the ElevenLabs API on
the expressive `eleven_v3` model (performs punctuation and inline `[tags]`;
write narration conversationally — contractions, questions, connective
tissue — per `.claude/skills/make-video/narration.md`; credentials in
`.env`/`assets/voice/elevenlabs.json`; costs credits per character, so don't
`--force` casually); `--model eleven_multilingual_v2` is the stable
ElevenLabs fallback and `--engine f5` is the free offline fallback
(local F5-TTS, reference in `assets/voice/ref.wav` + `ref.txt`). Segments cache in
`media/vo/<topic>/` (only edited lines re-synthesize; cache keys include the
engine, so the two never collide), prints a timing table, and muxes onto the
newest render without re-encoding video. LISTEN to the result — check the
timing table against the video's beats and adjust `@` cues (or scene waits)
until narration lands on the right beat. Requires Homebrew ffmpeg; f5 also
needs the `f5-tts` uv tool (both installed on this machine).
Give it full sentences with punctuation — it paces off punctuation.

### 7. Register it
```sh
tools/register.py <topic> --desc "One-sentence description"
```
It validates the newest `<Scene>_vo.mp4` (1080×1920, one audio stream,
≤60s), copies it into `media/final/` — every done video lives there
(copy, not move; the pipeline keeps muxing against `media/videos/`) —
and prints the `README_ROW:` line. Add that row to the table in
`README.md`. (`--precheck` mode does the stem collision check before you
start; `--allow-no-vo` registers a silent final render.)

# REQUESTING VIDEOS: ONE OR MANY (the fleet workflow)

**Every video request goes through a `video-producer` agent**
(`.claude/agents/video-producer.md`, Sonnet 5) — one agent per topic,
including single-topic requests. The main session ORCHESTRATES; it does
not produce. Custom Lyria music (topic-tailored `--flavor`) and ElevenLabs
voiceover are required parts of every produced video. Inside each
producer, the scripts (beat sheet + narration) are authored by the
headless `script-writer` agent and gated by `script-reviewer` — the
script comes first and the visuals are built from it (see SKILL.md
phases 1, 3, 6).

Orchestrator procedure:
1. Parse the request into a topic list; derive a snake_case stem for each
   up front and collision-check the whole set (`tools/register.py <stem>
   --precheck` covers `scenes/<stem>/` + the README table) AND against each
   other. Agents never rename stems.
2. Launch one `video-producer` agent per topic with: the topic, the
   assigned stem, and any per-topic constraints. **≤4 concurrent** —
   manim renders are CPU-heavy (verified on this machine). Batch and
   refill as agents return; don't fire everything at once.
3. QA each returned video before trusting the report: `ffprobe` the
   `_vo.mp4` (1080×1920, one audio stream, 45–60s) and pull 2–3 stills
   with `tools/frames.py` — LOOK at them (end card last, safe zones,
   brand). Confirm the agent copied it into `media/final/` (every done
   video lives there); copy it yourself if missing.
4. Register ALL returned `README_ROW` lines in ONE README.md edit at the
   end. Agents never touch README — concurrent edits conflict.
5. Deliver one summary: per-video status/path/duration, aggregated
   deviations, and a single listen reminder for the batch.

Costs per video: 1 Lyria clip + ~700–1000 ElevenLabs characters, plus four
cheap headless sessions — two `script-writer` (authors the beat sheet and
final script) and two `script-reviewer` (gates them — SKILL.md G0/G4),
more if a revise loop runs; a fleet of N multiplies all of it. Failures degrade per the skill's ladder, never
silently. A failed topic gets ONE relaunch with the failure context, then
goes to the human. A too-big topic is narrowed by the skill's G0 gate —
surface the narrowing in the summary rather than pre-splitting, unless the
user asked for a series.

## MANDATORY: brand compliance

All visual output MUST follow `design.md`. Non-negotiable:

- Import every color, font, and mark from `lib/brand.py`. NEVER use Manim's
  built-in colors (`BLUE`, `WHITE`, `YELLOW`, …) or a hardcoded hex in a scene.
  If a token is missing, add it to `lib/brand.py` matching `design.md`.
- Paper `#F7F0DF` background by default (BrandScene sets it); the Chalkboard
  palette for dark compositions; reversed paper-on-ink for the end card. One
  background color per composition.
- Yellow is seasoning: at most ONE small solid yellow shape per composition.
- Rings are stroke-only, red left + blue right — never filled, never recolored
  (single-color ink/cream variants allowed for watermarks only). Never fake the
  ∞ with a font glyph; use `brand.rings()`.
- Type: headlines Archivo Black, lowercase (`brand.headline()`); labels and
  readouts Space Mono (`brand.annotation()` / `brand.subline()`). No others.
- No gradients, no drop shadows, no rounded-corner cards, no emoji.
- Every video ends with `self.end_card(...)` carrying the c∞lmath lockup.

## Visual conventions (keep them consistent across videos)

- **Blue** = the object that moves / the current thing.
- **Red** = the target, the limit, the answer, the thing being measured.
- **Yellow** = the single accent marking the one point that matters.
- **Ink** = axes, ticks, neutral labels. **Line** = ghosts, traces, hairlines.
- Convergence idiom: draw the limit as a stroke-only red outline, the moving
  distribution as narrower solid blue bars, and `self.bring_to_front(outline)`
  so the bars visibly fill INTO it. See
  `scenes/three_distributions/three_distributions.py`.

## Gotchas that have already bitten us

- **No LaTeX on this machine.** Use `Text` with unicode (π, λ, ≈, →), never
  `MathTex`/`Tex` — they will fail to render.
- `set_opacity()` on the rings FILLS them (a brand violation). Use
  `set_stroke(opacity=…)`.
- Rebuilding a `Text` every frame (via `always_redraw`) is slow — Pango
  re-shapes it each time. Animate values in discrete stages and `Transform`
  the readout at stage boundaries instead.
- `Transform(a, b)` between two `VGroup`s needs the same submobject count and
  order. `PMFChart` guarantees this; keep it that way.
- **Portrait frame (every generated video)** is 8.0 × 14.22 units (x ±4.0,
  y ±7.11). TikTok, Reels, and Shorts all draw UI ON TOP of the video: keep
  everything that matters inside x ∈ [−3.6, +3.2] and y ∈ [−5.2, +6.3] (the
  `SHORT_SAFE_*` constants in `lib/base.py`) — that box clears all three
  players; no meaningful content below y ≈ −5.2 (caption/handle band) or in
  the right column x > 3.2 once y < 0 (like/comment/share icons). Watermark
  goes bottom-LEFT (`BrandShortScene.add_watermark()` does this).
- Captions go ABOVE the art, not below it — in both formats.
- Long captions run off BOTH edges of the frame. `self.caption()` shrinks
  them to fit, but that is a safety net, not a licence. In portrait keep
  captions ≤ ~28 characters per line (break with `\n`, two lines are fine)
  and they read full-size on a phone. Clarity first: plain words, one
  thought per caption. (Legacy landscape: ≤ ~55 characters.)
- Portrait `readout()` lives in the LEFT column under the stage label —
  there is no horizontal room for a top-right readout in an 8-unit frame.
  Keep readout lines short (≤ ~26 mono chars).
- **Legacy landscape frame** (existing `BrandScene` scenes only) is
  14.22 × 8.0 units (x ±7.1, y ±4.0); below y ≈ −3.6 is off-screen.
