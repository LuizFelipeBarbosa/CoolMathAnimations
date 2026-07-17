"""BrandScene / BrandShortScene — the base classes every animation inherits.

They own the things that must not vary between videos: the paper background,
the corner watermark, the opening title card, the reversed end card, and the
safe placement zones for stage labels / readouts / captions.

Landscape (legacy, 16:9):

    class MyScene(BrandScene):
        def construct(self):
            self.title_card("what is a prime?", "a number with no factors")
            self.add_watermark()
            ...
            self.end_card("primes are the atoms\\nof arithmetic.")

Portrait short (9:16, the default for all NEW videos) — the scene FILE must
call `use_portrait()` at import time, right after the sys.path bootstrap:

    from lib.base import BrandShortScene, use_portrait
    use_portrait()

    class MyShort(BrandShortScene):
        ...
"""

import inspect
import json
from pathlib import Path

from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    FadeIn,
    FadeOut,
    FullScreenRectangle,
    Scene,
    VGroup,
    Write,
    config,
)

from lib.brand import (
    BLUE,
    INK,
    PAPER,
    RED,
    annotation,
    headline,
    subline,
    watermark,
    wordmark,
)

# ---- Safe layout zones, LANDSCAPE (frame 14.22 x 8.0: x ±7.1, y ±4.0) -------
# Anything placed outside these gets clipped — use the helpers below.
CAPTION_Y = 1.55      # one-line explanation of what is happening, above the art
TOP_CAPTION_Y = 3.3   # same, but for art that fills the frame
CAPTION_MAX_W = 12.6  # captions wider than this get shrunk to stay on-screen
CORNER_BUFF = 0.5

# ---- Portrait (9:16 shorts) frame ------------------------------------------
# Scene units: x ∈ ±4.0, y ∈ ±7.11 — same type/chart scale as landscape,
# just a taller, narrower canvas.
PORTRAIT_FRAME_W = 8.0
PORTRAIT_FRAME_H = 14.2222

# ---- Safe layout zones, PORTRAIT -------------------------------------------
# Shorts players overlay UI on the video: like/comment icons hug the RIGHT
# edge (lower half) and the title/handle covers the BOTTOM band. Everything
# that matters stays inside this box; in particular no meaningful content
# below y ≈ −5.2, and none in the right column (x > 3.2) once y < 0.
SHORT_SAFE_LEFT = -3.6
SHORT_SAFE_RIGHT = 3.2
SHORT_SAFE_TOP = 6.3
SHORT_SAFE_BOTTOM = -5.2

# Portrait stack, top to bottom: stage label block (top-left, from y=6.3),
# readout under it, caption band around y=3.3, art centered near y=−0.5.
# The caption band sits ≥0.5 units below a 3-line readout — captions run
# nearly full-width, so the two must be separated vertically, not by column.
SHORT_READOUT_TOP_Y = 5.1   # top edge of the readout block
SHORT_CAPTION_Y = 3.3       # caption center; art sits below, centered ≈ −0.5
SHORT_CAPTION_MAX_W = 7.2   # captions/titles wider than this get shrunk
SHORT_ART_CENTER_Y = -0.5

# Chart geometry for the portrait frame — pass these to PMFChart /
# ContinuousChart (they already take width/height/baseline/x_center args).
SHORT_CHART_WIDTH = 7.4
SHORT_CHART_BASELINE = -4.6
SHORT_CHART_HEIGHT = 3.6


def use_portrait():
    """Switch manim to the 9:16 shorts frame. Call at IMPORT TIME in the
    scene file, right after the sys.path bootstrap + imports — the CLI
    parses -ql/-qh before importing the scene module, so this override wins.

    Frame becomes 8.0 x 14.2222 scene units (x ±4.0, y ±7.11) and the pixel
    dimensions the quality preset chose are portrait-swapped:
    draft -ql → 480x854 @ 15fps, final -qh → 1080x1920 @ 60fps.
    """
    config.frame_height = PORTRAIT_FRAME_H
    config.frame_width = PORTRAIT_FRAME_W
    if config.pixel_width > config.pixel_height:
        config.pixel_width, config.pixel_height = (
            config.pixel_height, config.pixel_width)


def _wrap(text, max_chars):
    """Greedy word-wrap to max_chars per line; hand-placed newlines kept."""
    lines = []
    for raw in text.split("\n"):
        line = ""
        for word in raw.split():
            cand = f"{line} {word}".strip()
            if line and len(cand) > max_chars:
                lines.append(line)
                line = word
            else:
                line = cand
        lines.append(line)
    return "\n".join(lines)


class BrandScene(Scene):
    """Paper background + brand furniture. See design.md / CLAUDE.md."""

    def setup(self):
        super().setup()
        self.camera.background_color = PAPER

    def beat(self, label: str) -> None:
        """Record a named beat at the current scene time."""
        self._beats = getattr(self, "_beats", [])
        self._beats.append({"label": label, "t": round(self.time, 3)})

    def tear_down(self) -> None:
        """Write recorded beats beside the rendered movie."""
        beats = getattr(self, "_beats", [])
        if beats:
            file_writer = getattr(self.renderer, "file_writer", None)
            movie_file_path = getattr(file_writer, "movie_file_path", None)
            if movie_file_path:
                movie_dir = Path(movie_file_path).parent
            else:
                module_stem = Path(inspect.getfile(type(self))).stem
                movie_dir = (Path(config.media_dir) / "videos" / module_stem /
                             f"{config.pixel_height}p{int(config.frame_rate)}")
                movie_dir.mkdir(parents=True, exist_ok=True)

            path = movie_dir / "beats.json"
            sidecar = {
                "scene": type(self).__name__,
                "quality": movie_dir.name,
                "fps": float(config.frame_rate),
                "plays": getattr(self.renderer, "num_plays", None),
                "partial": (config.from_animation_number != 0 or
                            config.upto_animation_number not in
                            (-1, float("inf"))),
                "beats": beats,
                "end": round(self.time, 3),
            }
            path.write_text(json.dumps(sidecar, indent=2) + "\n")
            print(f"beats -> {path}")
        super().tear_down()

    # ---- Furniture ----------------------------------------------------------
    def add_watermark(self):
        """Bare rings, bottom-right. Call once, after the title card."""
        wm = watermark().to_corner(DOWN + RIGHT, buff=0.4)
        self.add(wm)
        return wm

    def title_card(self, title, sub=None, hold=1.3):
        """Opening: big lowercase headline, optional letterspaced subline."""
        t = headline(title, font_size=64, line_spacing=1.15)
        self.play(Write(t), run_time=1.4)
        mobs = [t]
        if sub:
            s = subline(sub, font_size=20)
            s.next_to(t, DOWN, buff=0.5)
            self.play(FadeIn(s, shift=UP * 0.2), run_time=0.9)
            mobs.append(s)
        self.wait(hold)
        self.play(*[FadeOut(m) for m in mobs], run_time=0.8)

    def end_card(self, recap, kicker=None, hold=2.5):
        """Closing: reversed (paper on ink) with the c∞lmath lockup.
        MANDATORY — every video ends with this."""
        bg = FullScreenRectangle(fill_color=INK, fill_opacity=1,
                                 stroke_width=0)
        text = headline(recap, font_size=46, color=PAPER, line_spacing=1.2)
        lock = wordmark(font_size=70)
        parts = [text]
        kick = None
        if kicker:
            kick = subline(kicker, font_size=20, color=RED)
            parts.append(kick)
        parts.append(lock)

        stack = VGroup(*parts).arrange(DOWN, buff=0.75).move_to(ORIGIN)
        lock.shift(DOWN * 0.25)  # a little extra air above the lockup

        self.play(FadeIn(bg), run_time=0.8)
        self.play(Write(text), run_time=1.5)
        if kick is not None:
            self.play(FadeIn(kick, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(lock, shift=UP * 0.2), run_time=1.0)
        self.wait(hold)

    # ---- Placement helpers (keep text inside the safe zones) ----------------
    def stage_label(self, name, limit=None):
        """Top-left: what the moving object currently IS (blue), and optionally
        what it is converging TO (red). Returns (stage, limit_label|None)."""
        stage = headline(name, font_size=34, color=BLUE)
        stage.to_corner(UP + LEFT, buff=CORNER_BUFF)
        if limit is None:
            return stage, None
        lim = annotation(f"→ {limit}", font_size=24, color=RED)
        lim.next_to(stage, DOWN, buff=0.25).align_to(stage, LEFT)
        return stage, lim

    def readout(self, text):
        """Top-right: the live parameter values. Multi-line is fine."""
        r = annotation(text, font_size=22, color=INK)
        r.to_corner(UP + RIGHT, buff=CORNER_BUFF).shift(DOWN * 0.15)
        return r

    def caption(self, text, y=CAPTION_Y):
        """Centred above the art: the sentence explaining the current move.
        Pass y=TOP_CAPTION_Y when the art fills the frame.

        Over-long captions are shrunk to fit rather than running off the edge
        of the frame — but a caption that trips this wants rewording, not
        rescaling. Keep them under ~55 characters.
        """
        c = annotation(text, font_size=24, color=INK)
        if c.width > CAPTION_MAX_W:
            c.scale_to_fit_width(CAPTION_MAX_W)
        c.move_to([0, y, 0])
        return c

    def note(self, text, under):
        """Small letterspaced note under a caption (e.g. 'mass functions
        merged'). Blue = payoff."""
        n = subline(text, font_size=16, color=BLUE)
        n.next_to(under, DOWN, buff=0.3)
        return n


class BrandShortScene(BrandScene):
    """BrandScene retuned for 9:16 phone-first shorts.

    The scene FILE must call `use_portrait()` at import time — this class
    only re-tunes the layout helpers for the portrait frame and the
    shorts-UI safe zones (SHORT_SAFE_*). Type runs bigger relative to the
    frame: a phone viewer must be able to read every word.

    Portrait stack (one column, top to bottom):
        stage label + limit   top-left, from y = SHORT_SAFE_TOP
        readout               under the stage block, left-aligned
        caption               y = SHORT_CAPTION_Y (3.3), ≤ ~28 chars/line
        art                   centered ≈ y = −0.5; charts on
                              baseline −4.6, height 3.6, width 7.4
        watermark             bottom-LEFT (bottom-right is shorts-UI)
    """

    def setup(self):
        super().setup()
        if config.frame_width > config.frame_height:
            raise RuntimeError(
                "BrandShortScene needs the portrait frame — call "
                "lib.base.use_portrait() at the top of the scene file, "
                "right after the sys.path bootstrap.")

    # ---- Furniture ----------------------------------------------------------
    def add_watermark(self):
        """Bare rings, bottom-LEFT in portrait (the bottom-right corner is
        covered by shorts-player UI). Call once, after the title card."""
        wm = watermark().to_corner(DOWN + LEFT, buff=0.4)
        self.add(wm)
        return wm

    def title_card(self, title, sub=None, hold=1.3):
        """Opening: big lowercase headline, wrapped for the 8-unit-wide
        frame (~14 chars/line at font 56). scale_to_fit_width is a safety
        net — reword rather than rely on it."""
        t = headline(_wrap(title, 14), font_size=56, line_spacing=1.12)
        if t.width > SHORT_CAPTION_MAX_W:
            t.scale_to_fit_width(SHORT_CAPTION_MAX_W)
        self.play(Write(t), run_time=1.4)
        mobs = [t]
        if sub:
            s = subline(sub, font_size=18)
            if s.width > SHORT_CAPTION_MAX_W:   # letterspacing runs wide
                s.scale_to_fit_width(SHORT_CAPTION_MAX_W)
            s.next_to(t, DOWN, buff=0.5)
            self.play(FadeIn(s, shift=UP * 0.2), run_time=0.9)
            mobs.append(s)
        self.wait(hold)
        self.play(*[FadeOut(m) for m in mobs], run_time=0.8)

    def end_card(self, recap, kicker=None, hold=2.5):
        """Closing: reversed (paper on ink) with the c∞lmath lockup.
        MANDATORY — every video ends with this. Recap wraps at ~22 chars
        per line for the 8-unit width."""
        bg = FullScreenRectangle(fill_color=INK, fill_opacity=1,
                                 stroke_width=0)
        text = headline(_wrap(recap, 22), font_size=40, color=PAPER,
                        line_spacing=1.2)
        if text.width > SHORT_CAPTION_MAX_W:
            text.scale_to_fit_width(SHORT_CAPTION_MAX_W)
        lock = wordmark(font_size=70)
        if lock.width > 6.4:
            lock.scale_to_fit_width(6.4)
        parts = [text]
        kick = None
        if kicker:
            kick = subline(kicker, font_size=18, color=RED)
            safe_kicker_w = 2 * min(-SHORT_SAFE_LEFT, SHORT_SAFE_RIGHT)
            if kick.width > safe_kicker_w:
                kick.scale_to_fit_width(safe_kicker_w)
            parts.append(kick)
        parts.append(lock)

        stack = VGroup(*parts).arrange(DOWN, buff=0.9).move_to(ORIGIN)
        lock.shift(DOWN * 0.3)  # a little extra air above the lockup

        self.play(FadeIn(bg), run_time=0.8)
        self.play(Write(text), run_time=1.5)
        if kick is not None:
            self.play(FadeIn(kick, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(lock, shift=UP * 0.2), run_time=1.0)
        self.wait(hold)

    # ---- Placement helpers (keep text inside the SHORT_SAFE_* zones) --------
    def stage_label(self, name, limit=None):
        """Top-left, stacked: what the moving object IS (blue) with the
        '→ limit' (red) directly under it. Returns (stage, limit|None)."""
        stage = headline(name, font_size=34, color=BLUE)
        stage.move_to([SHORT_SAFE_LEFT, SHORT_SAFE_TOP, 0],
                      aligned_edge=UP + LEFT)
        if limit is None:
            return stage, None
        lim = annotation(f"→ {limit}", font_size=24, color=RED)
        lim.next_to(stage, DOWN, buff=0.25).align_to(stage, LEFT)
        return stage, lim

    def readout(self, text):
        """Live parameter values — LEFT column, under the stage-label block
        (portrait has no horizontal room for a top-right readout).
        Multi-line is fine; anchored top-left so Transforms stay put."""
        r = annotation(text, font_size=22, color=INK)
        r.move_to([SHORT_SAFE_LEFT, SHORT_READOUT_TOP_Y, 0],
                  aligned_edge=UP + LEFT)
        return r

    def caption(self, text, y=SHORT_CAPTION_Y):
        """Centred explainer line, above the art (which sits low in
        portrait). Font 30 reads on a phone; ≤ ~28 characters per line
        renders full-size. Two lines are fine — break with \\n.

        Over-long captions are shrunk to fit rather than clipped — but a
        caption that trips this wants rewording, not rescaling.
        """
        c = annotation(text, font_size=30, color=INK, line_spacing=0.45)
        if c.width > SHORT_CAPTION_MAX_W:
            c.scale_to_fit_width(SHORT_CAPTION_MAX_W)
        c.move_to([0, y, 0])
        return c

    def note(self, text, under):
        """Small letterspaced note under a caption. Blue = payoff.
        Letterspacing runs ~2x wider than the raw text — keep it under
        ~22 characters."""
        n = subline(text, font_size=18, color=BLUE)
        if n.width > SHORT_CAPTION_MAX_W:
            n.scale_to_fit_width(SHORT_CAPTION_MAX_W)
        n.next_to(under, DOWN, buff=0.35)
        return n
