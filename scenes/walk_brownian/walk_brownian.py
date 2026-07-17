"""Random walk -> Brownian motion (Donsker's theorem, watched) — 9:16 short.

ONE fair coin decides everything. We flip it 16 times and draw the ±1 walk
step by step. Then the Donsker squeeze, shown as a literal on-screen
transformation: to fit 4x the flips in the same window, squeeze time by 4
and height by 2 (= √4) — the walk CONTINUES from the same flips
(walk_path(n, seed) shares one rng stream, so each stage is a genuine
prefix-refinement of the same coin sequence). The mechanism beat shows why
the height rate is √n and not n: dividing by n flattens the walk to a dead
line, dividing by √n keeps the wiggle filling the fixed red ±√t band.
Payoff: zoom in at 1024 flips — still jagged, at every scale.

Render:  tools/render.sh walk_brownian
Check:   uv run python tools/frames.py walk_brownian
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import numpy as np
from manim import (
    DOWN,
    UP,
    Circle,
    Create,
    DashedVMobject,
    Dot,
    FadeIn,
    FadeOut,
    Flash,
    LaggedStart,
    Line,
    Transform,
    VGroup,
    VMobject,
    rate_functions,
)

from lib.base import BrandShortScene, use_portrait
from lib.brand import BLUE, INK, RED, YELLOW, annotation
from lib.walks import walk_path

use_portrait()   # MUST run at import time, before the class body

# ---- The one underlying coin sequence ---------------------------------------
# walk_path(n, SEED) draws its flips from one shared rng stream, so
# walk_path(64, SEED)'s first 16 flips ARE walk_path(16, SEED)'s flips:
# every stage genuinely continues the same walk (verified numerically).
SEED = 42
STAGES = [16, 64, 256, 1024]
STROKE_W = {16: 5.0, 64: 4.0, 256: 3.2, 1024: 2.5}

# ---- Walk coords -> screen (portrait art region, below the caption band) ----
# Walk: t in [0, 1], x = S_k/√n. Seed 42 stays inside x ∈ [-0.6, +1.4] at
# every stage, so the path tops out at y ≈ +2.2 (caption band starts 3.8)
# and the red envelope bottoms out at y = -4.0 (safe bottom is -5.2).
X0, X_SPAN = -3.6, 6.8    # t = 0 .. 1, right edge at safe x = 3.2
Y0, Y_SCALE = -1.4, 2.6   # x = 0 baseline at y = -1.4
ENV_SAMPLES = 150


def to_screen(t, x):
    return np.array([X0 + X_SPAN * t, Y0 + Y_SCALE * x, 0.0])


def polyline(pts, color, width, opacity=1.0):
    vm = VMobject()
    vm.set_points_as_corners([to_screen(t, x) for t, x in pts])
    vm.set_stroke(color=color, width=width, opacity=opacity)
    return vm


# BEATS (cumulative, draft-verified against frames at 15fps):
#   0.0  title card (fades by 4.6)
#   4.6  setup: axis draws, then coin + rules caption (8.1)
#   8.7  flip 1, slow: T face 9.2, step 10.1, hold to 10.9
#  11.4  flips 2-3, medium (done 13.3)
#  13.8  flips 4-16, rapid rhythm (done 16.4, hold to 17.3)
#  17.9  squeeze #1 cap; squeeze 18.2-19.8; 48 more flips 20.8-22.4
#  23.8  mechanism a: red ±√t band 23.8-25.8, hold to 28.4
#  29.0  mechanism b: flatten (÷n) 29.4-30.5, flat to 32.1,
#        restore (÷√n) 33.2, hold to 34.8
#  35.3  squeeze #2 -> 256 flips (done 37.6)
#  39.3  squeeze #3 -> 1024 flips (done 40.7, hold to 42.1)
#  42.7  payoff: zoom 42.7-44.7, yellow flash 46.1, cap 46.7
#  49.0  end card; ends ~55.65
class WalkBrownian(BrandShortScene):
    def construct(self):
        # ---- data (one coin stream, four nested views) -------------------
        data = {n: walk_path(n, SEED) for n in STAGES}
        flips = np.diff(np.round(
            np.array([x for _, x in data[16]]) * np.sqrt(16))).astype(int)
        origin = to_screen(0, 0)

        # 1. HOOK ----------------------------------------------------------
        self.title_card("what shape do 1024 coin flips draw?",
                        "a random walk, up close", hold=1.5)
        self.add_watermark()

        # 2. SETUP — axis, then the coin, everything named before it moves -
        baseline = Line(to_screen(0, 0), to_screen(1, 0),
                        color=INK, stroke_width=3)
        ticks = VGroup(*[
            Line(to_screen(t, 0) + UP * 0.1, to_screen(t, 0) + DOWN * 0.1,
                 color=INK, stroke_width=3) for t in (0.0, 1.0)])
        time_lbl = annotation("time →", font_size=20)
        time_lbl.move_to([2.0, -1.82, 0])
        stage, limit_lbl = self.stage_label("random walk",
                                            limit="brownian motion")

        self.play(Create(baseline), FadeIn(ticks), FadeIn(time_lbl),
                  FadeIn(stage), FadeIn(limit_lbl), run_time=1.2,
                  rate_func=rate_functions.ease_out_cubic)
        self.wait(0.4)

        coin_ring = Circle(radius=0.36, color=INK, stroke_width=4)
        coin_ring.move_to([-2.8, 0.9, 0])
        face = annotation("?", font_size=30, color=INK)
        face.move_to(coin_ring.get_center())
        coin = VGroup(coin_ring, face)

        start = Dot(origin, color=BLUE, radius=0.07)
        cap = self.caption("one coin. heads: step up,\ntails: step down")
        self.play(FadeIn(coin, shift=DOWN * 0.3), FadeIn(start),
                  FadeIn(cap, shift=UP * 0.2), run_time=1.0,
                  rate_func=rate_functions.ease_out_cubic)
        self.wait(0.9)

        # 3. FLIPS — step one slow and complete, then accelerate -----------
        pts16 = data[16]
        segs = [Line(to_screen(*pts16[k]), to_screen(*pts16[k + 1]),
                     color=BLUE, stroke_width=STROKE_W[16])
                for k in range(16)]
        path = VGroup(start, *segs[:0])  # the anchor; grows flip by flip

        def face_for(k):
            f = annotation("H" if flips[k] > 0 else "T", font_size=30,
                           color=INK)
            f.move_to(coin_ring.get_center())
            return f

        # flip 1: coin result, then the step, then the count — three moments
        readout = self.readout("flips: 1")
        self.play(Transform(cap, self.caption(
            "flip one: tails —\nso, one step down")), run_time=0.6)
        self.play(Transform(face, face_for(0)), run_time=0.45,
                  rate_func=rate_functions.ease_out_cubic)
        self.play(Create(segs[0]), FadeIn(readout), run_time=0.9)
        path.add(segs[0])
        self.wait(0.8)

        # flips 2-3: medium speed
        self.play(Transform(cap, self.caption("flip two: heads — up")),
                  Transform(face, face_for(1)), run_time=0.5)
        self.play(Create(segs[1]),
                  Transform(readout, self.readout("flips: 2")), run_time=0.7)
        path.add(segs[1])
        self.wait(0.35)
        self.play(Transform(face, face_for(2)), Create(segs[2]),
                  Transform(readout, self.readout("flips: 3")), run_time=0.6)
        path.add(segs[2])
        self.wait(0.25)

        # flips 4-16: a quick rhythm
        dots_face = annotation("…", font_size=30, color=INK)
        dots_face.move_to(coin_ring.get_center())
        self.play(Transform(cap, self.caption("thirteen more flips, fast")),
                  Transform(face, dots_face), run_time=0.5)
        self.play(LaggedStart(*[Create(s) for s in segs[3:]],
                              lag_ratio=0.15),
                  Transform(readout, self.readout("flips: 16")),
                  run_time=2.6)
        path.add(*segs[3:])
        self.wait(0.9)

        # 4. THE SQUEEZE — Donsker scaling as a visible move ----------------
        # stage 16 -> 64: time /4, height /2 (= √4); same flips, continued.
        self.play(Transform(cap, self.caption(
            "to fit 64 flips:\ntime ÷4, height ÷2")),
                  FadeOut(coin, shift=DOWN * 0.3), run_time=0.6)
        self.wait(0.3)
        self.play(path.animate
                  .stretch(0.25, 0, about_point=origin)
                  .stretch(0.5, 1, about_point=origin)
                  .set_stroke(width=STROKE_W[64]),
                  Transform(readout, self.readout(
                      "flips: 16\nstep height ÷2")),
                  run_time=1.6, rate_func=rate_functions.ease_in_out_sine)
        self.wait(0.5)

        cont64 = polyline(data[64][16:], BLUE, STROKE_W[64])
        self.play(Transform(cap, self.caption(
            "the same coin keeps going")), run_time=0.5)
        self.play(Create(cont64, rate_func=rate_functions.linear),
                  Transform(readout, self.readout(
                      "flips: 64\nstep height ÷2")), run_time=1.6)
        path.add(cont64)
        self.wait(0.8)

        # 5. MECHANISM a — how far do walks drift? The fixed ±√t band ------
        env_ts = np.linspace(0, 1, ENV_SAMPLES)
        env = VGroup()
        for sign in (1, -1):
            vm = VMobject()
            vm.set_points_as_corners(
                [to_screen(t, sign * np.sqrt(t)) for t in env_ts])
            vm.set_stroke(color=RED, width=3)
            env.add(DashedVMobject(vm, num_dashes=60))
        env_lbl = annotation("typical drift ±√t", font_size=22, color=RED)
        env_lbl.move_to([1.5, -4.35, 0])

        self.play(Transform(cap, self.caption(
            "after n flips you drift\nabout √n from the start")),
                  run_time=0.6)
        self.play(Create(env), run_time=1.5)
        self.play(FadeIn(env_lbl, shift=UP * 0.2), run_time=0.5,
                  rate_func=rate_functions.ease_out_cubic)
        self.wait(2.6)

        # 5. MECHANISM b — why divide height by √n and not n ----------------
        # Current view is S_k/√64 = S_k/8. Dividing by n = 64 instead is an
        # extra factor of 8 flatter: the walk dies against the fixed band.
        self.play(Transform(cap, self.caption(
            "divide height by 64\ninstead? watch")), run_time=0.6)
        self.wait(0.4)
        self.play(path.animate.stretch(1 / 8, 1, about_point=origin),
                  run_time=1.1, rate_func=rate_functions.ease_in_out_sine)
        self.wait(1.6)
        self.play(Transform(cap, self.caption(
            "flat. only ÷√64 = ÷8\nkeeps the wiggle")),
                  path.animate.stretch(8, 1, about_point=origin),
                  run_time=1.1, rate_func=rate_functions.ease_in_out_sine)
        self.wait(1.6)

        # 6. MORE SQUEEZES — same move, accelerating ------------------------
        self.play(Transform(cap, self.caption(
            "same squeeze, again")), run_time=0.5)
        self.play(path.animate
                  .stretch(0.25, 0, about_point=origin)
                  .stretch(0.5, 1, about_point=origin)
                  .set_stroke(width=STROKE_W[256]),
                  Transform(readout, self.readout(
                      "flips: 64\nstep height ÷4")),
                  run_time=1.1, rate_func=rate_functions.ease_in_out_sine)
        cont256 = polyline(data[256][64:], BLUE, STROKE_W[256])
        self.play(Create(cont256, rate_func=rate_functions.linear),
                  Transform(readout, self.readout(
                      "flips: 256\nstep height ÷4")), run_time=1.2)
        path.add(cont256)
        self.wait(0.7)

        self.play(Transform(cap, self.caption(
            "1024 flips —\nthe wiggle stays the same")),
                  path.animate
                  .stretch(0.25, 0, about_point=origin)
                  .stretch(0.5, 1, about_point=origin)
                  .set_stroke(width=STROKE_W[1024]),
                  Transform(readout, self.readout(
                      "flips: 256\nstep height ÷8")),
                  run_time=1.0, rate_func=rate_functions.ease_in_out_sine)
        cont1024 = polyline(data[1024][256:], BLUE, STROKE_W[1024])
        self.play(Create(cont1024, rate_func=rate_functions.linear),
                  Transform(readout, self.readout(
                      "flips: 1024\nstep height ÷8")), run_time=1.4)
        path.add(cont1024)
        self.wait(1.4)

        # 7. PAYOFF — zoom in: still jagged ---------------------------------
        art = VGroup(baseline, ticks, env, path)
        k_zoom = int(0.68 * 1024)
        p_zoom = to_screen(*data[1024][k_zoom])
        c_zoom = np.array([0.0, -0.9, 0.0])

        self.play(Transform(cap, self.caption("zoom in: still jagged")),
                  FadeOut(time_lbl), FadeOut(env_lbl), run_time=0.6)
        self.play(art.animate.scale(2.0, about_point=p_zoom)
                  .shift(c_zoom - p_zoom),
                  run_time=2.0, rate_func=rate_functions.ease_in_out_sine)
        self.wait(0.5)
        # The single yellow accent of the video: the jag that won't smooth.
        self.play(Flash(c_zoom, color=YELLOW, line_length=0.35,
                        flash_radius=0.55), run_time=0.9)
        self.play(Transform(cap, self.caption("it never smooths out")),
                  run_time=0.6)
        self.wait(1.5)

        self.end_card("shrink the steps\nforever: the jiggle\n"
                      "never smooths out.",
                      kicker="walk → brownian motion", hold=3.5)
