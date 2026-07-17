"""TEMPLATE — copy this to scenes/<your_topic>/<your_topic>.py and rewrite.

EVERY GENERATED VIDEO IS FOR TIKTOK/REELS/SHORTS: 9:16 portrait, phone-first,
under 60s. Subclass BrandShortScene and call use_portrait() at import time —
both are non-negotiable.

The beat structure every explainer in this repo follows:

    1. HOOK      title_card: the question, in plain words
    2. SETUP     draw the concrete anchor (real numbers); label everything
    3. STEPS x2-4  one drawable change per step — step one slow and
                 complete, then accelerate; one step shows the MECHANISM
    4. PAYOFF    the fact lands (one yellow emphasis), recap, end_card

Keep it 45-60 seconds — explain step by step, don't compress. One idea per
video. Motion rules (morph don't hard-cut, cross-fade captions in one
play(), keep an anchor across beats): .claude/skills/make-video/animation.md

PORTRAIT ZONES (frame 8.0 x 14.22, x ±4.0, y ±7.11) — one column:

    y  +6.3   stage label (top-left) + red "→ limit" under it
    y  +5.1   readout block (left-aligned, under the stage label)
    y  +3.3   caption — ≤ ~28 chars/line, two lines fine (air below
              the readout is deliberate — don't move captions up)
    y  −0.5   art center; charts: baseline −4.6, height 3.6, width 7.4
    y  −5.2   SAFE BOTTOM — nothing that matters below this (shorts UI)
    x  +3.2   SAFE RIGHT — no content right of this once y < 0 (icons)

Render:  tools/render.sh _template          (draft, 480x854@15)
Check:   uv run python tools/frames.py _template
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from manim import DOWN, UP, Circle, Create, FadeIn, FadeOut, Write

from lib.base import SHORT_ART_CENTER_Y, BrandShortScene, use_portrait
from lib.brand import BLUE, RED, YELLOW, annotation, headline

use_portrait()   # MUST run at import time, before the class body

# Put the numbers that define the animation up here, named — not buried
# in the body as magic constants.
RADIUS = 1.2


class TemplateScene(BrandShortScene):
    def construct(self):
        # 1. HOOK — the question, asked in words a 12-year-old would use.
        self.beat("hook")
        self.title_card("your question here?", "a one-line teaser")
        self.add_watermark()

        # 2. SETUP — draw the concrete anchor and label it. Blue = the
        #    thing that moves. Art lives low in portrait, centered ≈ −0.5.
        #    Introduce, hold, label, hold — nothing moves until the viewer
        #    can name everything on screen.
        self.beat("setup")
        thing = Circle(radius=RADIUS, color=BLUE, stroke_width=7)
        thing.move_to([0, SHORT_ART_CENTER_Y, 0])
        label = annotation("what this is", font_size=28, color=RED)
        label.next_to(thing, DOWN, buff=0.35)
        cap = self.caption("here's our object —\nit stands for one thing")
        self.play(Create(thing), run_time=1.2)
        self.play(FadeIn(label, shift=UP * 0.2), FadeIn(cap), run_time=0.7)
        self.wait(1.0)

        # 3. STEPS — one drawable change per step; caption announces the
        #    move FIRST, in the same play() the old caption fades out
        #    (never two calls — that flashes a blank caption frame).
        #    Step one runs slow; later steps accelerate.
        self.beat("step1")
        cap2 = self.caption("step one: grow it —\nslowly, watch the edge")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        # Retire labels the art is about to grow over — don't let them clash.
        self.play(thing.animate.scale(1.6), FadeOut(label, shift=DOWN * 0.2),
                  run_time=2.0)
        self.wait(0.8)

        # 4. PAYOFF — the fact lands on the anchor; ONE yellow emphasis
        #    (Indicate/Flash), a note states it, then the mandatory end card.
        self.beat("payoff")
        note = self.note("and there it is", cap)
        self.play(FadeIn(note), run_time=0.6)
        self.wait(1.2)

        self.beat("end")
        self.end_card("the surprising fact,\nin two short lines.",
                      kicker="optional subline")
