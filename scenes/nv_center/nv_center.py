"""NV centres in diamond — 9:16 short.

One concrete anchor: a 5x5 2D grid of carbon atoms (a deliberate cartoon
flattening of diamond's structure — CLAUDE.md sanctions a flat lattice, no
3D). ONE atom becomes nitrogen (a hollow ring labeled N), its ONE neighbor
is pulled out into a vacancy (a dashed ring) that traps an electron with a
spin — introduced via the hook's own "tiny compass needle" metaphor so
"spin" is never unexplained jargon. That N + vacancy + electron trio gets
boxed as the NV centre and becomes the sole anchor for the rest of the
video: we zoom into it, show green light in bouncing back red two ways —
a quick bright path vs a slow dark detour — then a magnet nudges the spin
and visibly swaps which path lights up. The brightness swap IS the
mechanism that makes it a room-temperature magnetic-field sensor.

Beat sheet: scenes/nv_center/nv_center.beats.md (script-reviewer PASS, rev 2).

# BEATS (cumulative; draft-verified 2026-07-14 against frames + narration
# timing table, 54.7s):
#   0.0  title card: "why does a flaw act like a compass?"
#   4.5  setup: 5x5 carbon lattice draws in, labeled
#   9.9  step 1: one atom -> nitrogen ring "N" (transform lands 11.5)
#  13.7  step 2: neighbor -> vacancy (14.8); electron + spin arrow (17.4);
#        flip demo 18.1-21.4; NV box forms 22.6
#  27.4  step 3: zoom into NV box (extra hold added so this starts AFTER
#        the "NV centre" narration line finishes); green light in (30.6);
#        quick-bright path (32.4) vs slow-dim detour (35.5) -- the
#        light-readout mechanism
#  37.2  step 4: magnet arrow (38.2); spin flip + brightness swap (40.9) --
#        the field-sensor mechanism
#  42.6  payoff: yellow Circumscribe accent on the NV site (42.6-43.9)
#  45.5  recap -> end card (extended hold=5.0 to cover the longer recap
#        line); ends ~54.7
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    Arrow,
    Circle,
    Circumscribe,
    Create,
    CurvedArrow,
    DashedVMobject,
    Dot,
    FadeIn,
    FadeOut,
    Flash,
    GrowArrow,
    GrowFromCenter,
    LaggedStart,
    Line,
    Rectangle,
    ReplacementTransform,
    Rotate,
    Transform,
    VGroup,
    rate_functions,
)

from lib.base import SHORT_ART_CENTER_Y, BrandShortScene, use_portrait
from lib.brand import BLUE, INK, RED, YELLOW, annotation

use_portrait()   # MUST run at import time, before the class body

# ---- the lattice geometry --------------------------------------------------
COLS, ROWS = 5, 5
SPACING = 0.85
LATTICE_Y = SHORT_ART_CENTER_Y - 0.2   # a touch below true center: leaves
                                       # air above for the caption band
N_SITE = (2, 2)          # the atom that becomes nitrogen
VAC_SITE = (3, 2)        # its immediate neighbor -> the vacancy


def grid_pos(c, r):
    x = (c - (COLS - 1) / 2) * SPACING
    y = LATTICE_Y + (r - (ROWS - 1) / 2) * SPACING
    return [x, y, 0]


class NvCenter(BrandShortScene):
    def construct(self):
        # 1. HOOK ------------------------------------------------------------
        self.title_card("why does a\nflaw act like\na compass?",
                        "one atom, lit with light", hold=1.4)
        self.add_watermark()

        # 2. SETUP — the 2D carbon lattice, all atoms identical ---------------
        stage, _ = self.stage_label("carbon lattice")

        bonds = VGroup()
        for r in range(ROWS):
            for c in range(COLS - 1):
                bonds.add(Line(grid_pos(c, r), grid_pos(c + 1, r),
                               color=INK, stroke_width=2))
        for c in range(COLS):
            for r in range(ROWS - 1):
                bonds.add(Line(grid_pos(c, r), grid_pos(c, r + 1),
                               color=INK, stroke_width=2))

        atoms = {}
        for c in range(COLS):
            for r in range(ROWS):
                atoms[(c, r)] = Dot(grid_pos(c, r), radius=0.11,
                                    color=INK, fill_opacity=1.0)
        dots = VGroup(*atoms.values())

        cap = self.caption("this is diamond --\njust carbon atoms\nin a grid")
        self.play(FadeIn(stage), FadeIn(cap, shift=UP * 0.2), run_time=0.7)
        self.play(Create(bonds), run_time=1.1)
        self.play(LaggedStart(*[GrowFromCenter(d) for d in dots.submobjects],
                              lag_ratio=0.04),
                  run_time=1.6, rate_func=rate_functions.ease_out_cubic)
        self.wait(1.4)

        # 3. STEP 1 — swap ONE atom for nitrogen ------------------------------
        cap2 = self.caption("swap one carbon\nfor a nitrogen atom")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(0.3)

        n_dot = atoms[N_SITE]
        n_ring = Circle(radius=0.19, stroke_width=5, color=INK)
        n_ring.move_to(grid_pos(*N_SITE))
        n_label = annotation("N", font_size=22, color=INK)
        n_label.move_to(grid_pos(*N_SITE))
        self.play(ReplacementTransform(n_dot, n_ring),
                  FadeIn(n_label, shift=UP * 0.1), run_time=1.3)
        self.wait(1.3)

        # 4. STEP 2 — pull out the neighbor -> vacancy traps an electron -----
        cap3 = self.caption("next door, pull out\none atom -- a gap")
        self.play(FadeOut(cap), FadeIn(cap3), run_time=0.6)
        cap = cap3
        self.wait(0.3)

        vac_dot = atoms[VAC_SITE]
        vac_ring = DashedVMobject(
            Circle(radius=0.19, stroke_width=3, color=INK), num_dashes=10)
        vac_ring.move_to(grid_pos(*VAC_SITE))
        self.play(FadeOut(vac_dot, shift=UP * 0.3), Create(vac_ring),
                  run_time=1.1)
        self.wait(0.9)

        cap4 = self.caption("that gap traps an\nelectron's spin")
        self.play(FadeOut(cap), FadeIn(cap4), run_time=0.6)
        cap = cap4

        electron = Dot(grid_pos(*VAC_SITE), radius=0.13, color=BLUE,
                       fill_opacity=1.0)
        spin_arrow = Arrow(start=[0, -0.16, 0], end=[0, 0.16, 0],
                           color=BLUE, stroke_width=4, buff=0)
        spin_arrow.next_to(electron, UP, buff=0.14)
        read = self.readout("spin: up")
        self.play(GrowFromCenter(electron), GrowArrow(spin_arrow),
                  FadeIn(read), run_time=1.1)
        self.wait(0.7)
        # "it points one of two ways" -- SEEN, not just said: one flip.
        pivot = spin_arrow.get_center()
        self.play(Rotate(spin_arrow, PI, about_point=pivot),
                  run_time=0.9, rate_func=rate_functions.ease_in_out_sine)
        self.wait(0.6)
        self.play(Rotate(spin_arrow, PI, about_point=pivot),
                  Transform(read, self.readout("spin: up")),
                  run_time=0.9, rate_func=rate_functions.ease_in_out_sine)
        self.wait(0.9)

        # box the trio as ONE unit -- the anchor for the rest of the video
        nv_box = Rectangle(
            width=abs(grid_pos(*VAC_SITE)[0] - grid_pos(*N_SITE)[0]) + 0.7,
            height=0.9, color=INK, stroke_width=3)
        nv_box.move_to([(grid_pos(*N_SITE)[0] + grid_pos(*VAC_SITE)[0]) / 2,
                        grid_pos(*N_SITE)[1], 0])
        stage2, _ = self.stage_label("the NV centre")
        cap5 = self.caption("together, that's\nthe NV centre")
        self.play(Create(nv_box), Transform(stage, stage2),
                  FadeOut(cap), FadeIn(cap5), run_time=1.2)
        cap = cap5
        self.wait(4.8)

        # 5. STEP 3 — zoom in: green light in, two ways back ------------------
        rest = VGroup(bonds, *[d for pos, d in atoms.items()
                               if pos not in (N_SITE, VAC_SITE)])
        nv_local = VGroup(nv_box, n_ring, n_label, vac_ring, electron,
                          spin_arrow)

        cap6 = self.caption("green light in --\nwatch the way back")
        self.play(FadeOut(rest), FadeOut(cap),
                  nv_local.animate.scale(2.1).move_to([0, -0.2, 0]),
                  FadeIn(cap6), run_time=1.5)
        cap = cap6
        self.wait(0.8)

        green_arrow = Arrow(start=nv_box.get_top() + UP * 1.3,
                            end=nv_box.get_top() + UP * 0.15,
                            color=INK, stroke_width=5, buff=0)
        green_label = annotation("green light in", font_size=20, color=INK)
        green_label.next_to(green_arrow, UP, buff=0.15)
        self.play(GrowArrow(green_arrow), FadeIn(green_label, shift=DOWN * 0.1),
                  run_time=0.9)
        self.wait(0.7)

        photon_a = Dot(radius=0.17, color=RED, fill_opacity=1.0)
        photon_a.move_to(nv_box.get_bottom() + DOWN * 1.6 + LEFT * 1.3)
        photon_b = Dot(radius=0.1, color=RED, fill_opacity=0.45)
        photon_b.move_to(nv_box.get_bottom() + DOWN * 1.6 + RIGHT * 1.3)

        path_a = CurvedArrow(nv_box.get_bottom(), photon_a.get_center(),
                             angle=-PI / 3, color=INK, stroke_width=3)
        path_b = CurvedArrow(nv_box.get_bottom(), photon_b.get_center(),
                             angle=-PI * 1.05, color=INK, stroke_width=3)
        lbl_a = annotation("quick", font_size=18, color=INK)
        lbl_a.next_to(photon_a, DOWN, buff=0.15)
        lbl_b = annotation("detour", font_size=18, color=INK)
        lbl_b.next_to(photon_b, DOWN, buff=0.15)

        # quick path: fast create, bright flash -- this fires often.
        self.play(Create(path_a), run_time=0.6)
        self.play(Flash(photon_a.get_center(), color=RED, flash_radius=0.4),
                  FadeIn(photon_a), FadeIn(lbl_a), run_time=0.5)
        self.wait(0.7)

        cap7 = self.caption("one way takes a\nquick detour first")
        self.play(FadeOut(cap), FadeIn(cap7), run_time=0.6)
        cap = cap7
        # dark detour: slow create -- the SAME window of time buys fewer
        # of these, so on average this path glows dimmer.
        self.play(Create(path_b), run_time=1.3)
        self.play(Flash(photon_b.get_center(), color=RED, flash_radius=0.22),
                  FadeIn(photon_b), FadeIn(lbl_b), run_time=0.5)
        self.wait(1.1)

        # 6. STEP 4 — a magnet nudges the needle -------------------------------
        cap8 = self.caption("a magnet nearby\ncan nudge that needle")
        self.play(FadeOut(cap), FadeIn(cap8), run_time=0.6)
        cap = cap8

        magnet_arrow = Arrow(start=nv_box.get_left() + LEFT * 1.6,
                             end=nv_box.get_left() + LEFT * 0.15,
                             color=INK, stroke_width=5, buff=0)
        magnet_label = annotation("magnetic field", font_size=18, color=INK)
        magnet_label.next_to(magnet_arrow, DOWN, buff=0.15)
        self.play(GrowArrow(magnet_arrow),
                  FadeIn(magnet_label, shift=RIGHT * 0.1), run_time=1.0)
        self.wait(0.8)

        cap9 = self.caption("nudge the spin,\nnudge the glow")
        self.play(FadeOut(cap), FadeIn(cap9), run_time=0.6)
        cap = cap9
        self.play(Rotate(spin_arrow, PI, about_point=spin_arrow.get_center()),
                  Transform(read, self.readout("spin: down")),
                  photon_a.animate.set_opacity(0.3),
                  photon_b.animate.set_opacity(1.0).scale(1.5),
                  run_time=1.3, rate_func=rate_functions.ease_in_out_sine)
        self.wait(1.1)

        # 7. PAYOFF ------------------------------------------------------------
        cap10 = self.caption("so the glow\nbrightness tells\nyou the field")
        self.play(FadeOut(cap), FadeIn(cap10), run_time=0.6)
        cap = cap10
        self.play(Circumscribe(nv_box, color=YELLOW, stroke_width=5),
                  run_time=1.3)
        self.wait(1.6)

        self.end_card("one swapped atom,\nread by light.",
                      kicker="a room-temp sensor, one atom wide", hold=5.0)
