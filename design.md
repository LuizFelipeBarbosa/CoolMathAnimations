# coolmathanimations — Brand Guide

Playful Bauhaus-inspired identity for a math animation channel: paper, ink, and a primary triad. Geometry *is* the brand — every mark is built from circles, rectangles, and triangles.

---

## Logo

**Primary lockup — the "c∞lmath" wordmark.**
The double-o in *cool* is replaced by two overlapping rings (red + blue), reading simultaneously as "oo", the infinity symbol, and a Venn diagram. "ANIMATIONS" sits below as a letterspaced monospace subline.

| Variant | Use |
|---|---|
| Primary (ink on paper) | Default everywhere |
| Reversed (paper on ink) | Dark surfaces, video end-cards |
| Avatar `c∞l` | Profile pictures — short form only |
| Bare rings | Watermark, favicon, sizes below 64px |

**Rules**
- Rings are always red (left) + blue (right), stroke-only, never filled.
- Don't rebuild the ∞ with a font glyph at display sizes — use the ring artwork.
- Clear space: one ring-diameter on all sides.
- Below 64px, drop text and use bare rings.

## Color

| Token | Hex | Role |
|---|---|---|
| Paper | `#F7F0DF` | Background |
| Ink | `#201D17` | Text, dark surfaces |
| Red | `#DE3B25` | Left ring, accents |
| Blue | `#2257C5` | Right ring, accents |
| Yellow | `#F2B524` | Small punctuation shapes only |
| Line | `#E3D8BD` | Hairlines, dividers |

**Chalkboard (dark mode)**: bg `#151823`, ink `#EDEFF6`, red `#FF6A52`, blue `#6C96F5`, yellow `#FFC94D`, line `#2B3040`.

Yellow is seasoning, not a main course — one small solid shape per composition.

## Typography

| Role | Font | Spec |
|---|---|---|
| Brand / headlines | **Archivo** (Google Fonts, variable) | Weight 900, width ~112%, letter-spacing −0.02em, lowercase |
| Labels / sublines | **Space Mono** | Caps, letter-spacing 0.5em for sublines; regular for annotations |

## Shape language

Outlined circle, outlined triangle (play button), small solid yellow dot, thin sine wave. Shapes bleed off edges at large scale; strokes are thick and flat — no gradients, no shadows, no rounded-corner cards.

## Vertical format (9:16 — every generated video: TikTok / Reels / Shorts)

The channel is phone-first: every video is published as a TikTok, an
Instagram Reel, and a YouTube Short — one 1080×1920 portrait render serves
all three, kept under 60 seconds. Everything above — colors, yellow budget,
ring rules, type, no gradients — applies unchanged. The canvas and
composition change:

**Canvas.** 9:16 portrait; in Manim scene units the frame is 8.0 wide ×
14.22 tall (x ±4.0, y ±7.11). One background color per composition, as ever.

**Safe zones.** TikTok, Reels, and Shorts players all overlay UI on the
video; the box below is conservative enough to clear all three. Keep all
text and critical content inside x ∈ [−3.6, +3.2] and y ∈ [−5.2, +6.3]:

- bottom band (y < −5.2): title, handle, audio row — nothing that matters here
- right column (x > 3.2, y < 0): like/comment/share icons
- watermark: bare rings, bottom-LEFT (bottom-right belongs to player UI)

**One-column composition, top to bottom:**

| Band | Content |
|---|---|
| top (y +6.3 … +4.5) | stage label + red "→ limit", readout under them |
| caption (y ≈ +3.8) | the explainer line, ≤ ~28 chars/line, 1–2 lines |
| middle (y ≈ −0.5) | the art — big, centered; charts sit on baseline −4.6 |
| payoff | end card: full-screen ink, recap + c∞lmath lockup |

**Phone-first type scale.** Type runs bigger relative to the frame than in
landscape — every word must read on a phone held at arm's length: titles
Archivo Black ~56 (≤ ~14 chars/line), captions Space Mono ~30, readouts ~22,
notes (letterspaced) ~18, end-card recap ~40. Never letterspace anything you
expect to run wider than the safe column.

## Platform assets (`export/`)

| File | Size | Notes |
|---|---|---|
| `avatar-800x800.png` | 800×800 | Dark avatar — YouTube / TikTok / X profile |
| `avatar-light-800x800.png` | 800×800 | Light alternative |
| `youtube-banner-2560x1440.png` | 2560×1440 | Keep essentials inside centered 1546×423 safe area |
| `x-header-1500x500.png` | 1500×500 | Avatar overlaps bottom-left ~200px — keep it clear |
| `watermark-rings-cream.png` | 640×400, transparent | Video corner watermark at ~50% opacity |
| `watermark-rings-ink.png` | 640×400, transparent | Same, for light footage |

Regenerate assets: `tools/export-rig.html`. Design sources: `Brand Final.dc.html` (approved set), `Brand Explorations.dc.html` (directions 1a–1e).

## Don'ts

- Don't fill the rings or recolor them.
- Don't set the wordmark in any other font or weight.
- Don't add gradients, drop shadows, or emoji.
- Don't use more than one background color per composition (paper *or* ink, plus shapes).
