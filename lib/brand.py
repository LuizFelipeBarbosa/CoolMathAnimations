"""coolmathanimations brand tokens and marks.

MANDATORY: every scene draws its colors, fonts, and lockups from this module.
The source of truth is design.md at the repo root — if the two ever disagree,
design.md wins and this file must be fixed.
"""

from pathlib import Path

import manimpango
from manim import DOWN, LEFT, RIGHT, Circle, Text, VGroup

# ---- Color: paper (light) palette — the default everywhere ------------------
PAPER = "#F7F0DF"   # background
INK = "#201D17"     # text, dark surfaces
RED = "#DE3B25"     # left ring, accents
BLUE = "#2257C5"    # right ring, accents
YELLOW = "#F2B524"  # ONE small solid shape per composition, max
LINE = "#E3D8BD"    # hairlines, dividers

# ---- Color: chalkboard (dark) palette ---------------------------------------
CHALK_BG = "#151823"
CHALK_INK = "#EDEFF6"
CHALK_RED = "#FF6A52"
CHALK_BLUE = "#6C96F5"
CHALK_YELLOW = "#FFC94D"
CHALK_LINE = "#2B3040"

# ---- Typography -------------------------------------------------------------
# Archivo Black is the static 900-weight cut of Archivo (brand headline spec).
FONT_HEADLINE = "Archivo Black"
FONT_MONO = "Space Mono"

_FONT_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"
for _ttf in sorted(_FONT_DIR.glob("*.ttf")):
    manimpango.register_font(str(_ttf))


def headline(s, font_size=48, color=INK, **kwargs):
    """Brand headline: Archivo 900, always lowercase."""
    return Text(s.lower(), font=FONT_HEADLINE, font_size=font_size,
                color=color, **kwargs)


def subline(s, font_size=24, color=INK, **kwargs):
    """Letterspaced caps subline: Space Mono, caps, wide tracking."""
    return Text(" ".join(s.upper()), font=FONT_MONO, font_size=font_size,
                color=color, **kwargs)


def annotation(s, font_size=28, color=INK, **kwargs):
    """Regular annotation / readout: Space Mono, sentence case."""
    return Text(s, font=FONT_MONO, font_size=font_size, color=color, **kwargs)


def rings(height=1.0, stroke_width=8, left_color=RED, right_color=BLUE):
    """The bare rings: stroke-only, red left + blue right, overlapping so they
    read as oo / infinity / Venn. Never filled, never recolored (single-color
    ink or cream variants are allowed for watermarks only)."""
    r = height / 2
    left = Circle(radius=r, color=left_color, stroke_width=stroke_width)
    right = Circle(radius=r, color=right_color, stroke_width=stroke_width)
    left.move_to(LEFT * 0.6 * r)
    right.move_to(RIGHT * 0.6 * r)
    return VGroup(left, right)


def watermark(height=0.42, opacity=0.45, color=INK):
    """Corner watermark: bare rings, single color, ~50% opacity.
    Use color=INK on paper footage, color=PAPER on ink footage.

    NOTE: sets stroke opacity only — set_opacity() would fill the rings, which
    the brand guide forbids.
    """
    wm = rings(height=height, stroke_width=4, left_color=color,
               right_color=color)
    wm.set_stroke(opacity=opacity)
    return wm


def wordmark(font_size=96, ink=PAPER):
    """The c-rings-lmath lockup with the ANIMATIONS subline.
    Default colors are the reversed (paper-on-ink) end-card variant."""
    c = Text("c", font=FONT_HEADLINE, font_size=font_size, color=ink)
    rest = Text("lmath", font=FONT_HEADLINE, font_size=font_size, color=ink)
    oo = rings(height=c.height * 0.98, stroke_width=max(4, font_size // 14))
    oo.next_to(c, RIGHT, buff=0.12 * c.height)
    oo.match_y(c)
    rest.next_to(oo, RIGHT, buff=0.12 * c.height)
    rest.align_to(c, DOWN)
    word = VGroup(c, oo, rest)
    sub = subline("ANIMATIONS", font_size=font_size * 0.22, color=ink)
    sub.next_to(word, DOWN, buff=0.32 * c.height)
    return VGroup(word, sub)
