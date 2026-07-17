"""The Fibonacci golden spiral — 9:16 short (reworked, step-by-step cut).

One concrete build: squares with sides 1, 1, 2, 3, 5, 8, 13, 21 tile a
rectangle. The camera starts zoomed in on the two unit squares, walks the
FIRST addition slowly — the next square must fill the whole top edge, so its
side is FORCED to be 1 + 1 — then accelerates, zooming out as the block
grows. Quarter-circles trace into one continuous spiral (with a zoom-in on
the joints to show WHY it's continuous), neighbor ratios close in on phi,
and the finished 34 x 21 rectangle is golden.

Render:  tools/render.sh golden_spiral final
Check:   uv run python tools/frames.py golden_spiral
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import numpy as np
from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    PI,
    RIGHT,
    UP,
    Arc,
    Circumscribe,
    Create,
    DashedVMobject,
    FadeIn,
    FadeOut,
    GrowFromEdge,
    LaggedStart,
    Line,
    Rectangle,
    Square,
    Succession,
    Transform,
    VGroup,
    rate_functions,
)

from lib.base import BrandShortScene, use_portrait
from lib.brand import BLUE, INK, LINE, RED, YELLOW, annotation
from lib.fibonacci import PHI, arc_of, fib, tiling

use_portrait()   # MUST run at import time, before the class body

FIBS = fib(8)                     # 1 1 2 3 5 8 13 21  ->  a 34 x 21 rectangle

# The "camera": everything lives in tiling units and is mapped to screen by
# (scale s, offset o). Each stage re-fits the growing bounding box into the
# art region below, so early squares render LARGE and the view zooms out.
REG_W, REG_H = 7.2, 7.0           # art region for the growing stages
REG_C = np.array([0.0, -1.1, 0.0])
SCALE_CAP = 1.28                  # early stages: don't blow tiny boxes up past this
ART_BOTTOM = -4.7                 # final framing: pin the 34x21 block down here

# Which of the new square's edges touches the block, per lib direction const.
GROW_EDGE = {0: LEFT, 1: DOWN, 2: RIGHT, 3: UP}

# Ratio column: above the final (low, wide) framing of the art.
ROW_X, ROW_TOP, ROW_STEP = -3.6, 2.9, 0.45

# BEATS (cumulative; DRAFT-VERIFIED against extracted frames, 56.7s total):
#    0.0  title card ("what do these numbers draw?")
#    4.5  setup: two unit squares, big, labeled
#    9.4  step 1 (mechanism): edge segments ~11.6, readout 1+1=2 ~13.5,
#         square grows 14.4-15.7
#   17.5  step 2: same move on the left -> 1+2=3
#   21.2  steps 3-6: accelerating wrap, zooming out (5, 8, 13, 21)
#   28.7  spiral: dim squares, trace quarter-circles (arcs 30.0-33.4)
#   34.4  joints: zoom in — every turn starts where the last one ends
#   39.5  ratios: 8/5, 13/8, 21/13 close in (rows 40.3-42.2)
#   43.1  payoff: 34x21 ~43.9, 34/21 row ~45.5, phi ~46.5, yellow ~47.5
#   50.2  end card; ends 56.7


class GoldenSpiral(BrandShortScene):
    def construct(self):
        squares, final_box = tiling(FIBS)
        boxes = [tiling(FIBS[:k])[1] for k in range(1, len(FIBS) + 1)]

        self.art = VGroup()               # faces + arcs: the anchor object
        self.add(self.art)
        self.labels = []                  # side numbers, counter-scaled per re-fit
        self.s, self.o = self._fit(boxes[1])

        self.title_card("what do these\nnumbers draw?",
                        " ".join(str(f) for f in FIBS) + " …")
        self.add_watermark()

        # ---- setup: two unit squares, LARGE ---------------------------------
        stage, lim = self.stage_label("fibonacci squares",
                                      limit="φ = 1.618…")
        cap = self.caption("two tiny squares,\nside 1 and side 1")
        self.play(FadeIn(stage), FadeIn(lim), FadeIn(cap, shift=UP * 0.2),
                  run_time=0.8)
        self.wait(0.3)

        f0 = self._face(squares[0])
        n0 = self._label(squares[0])
        self.read = self.readout("side: 1")
        self.play(Create(f0), FadeIn(n0), FadeIn(self.read), run_time=1.2)
        self._adopt(f0)
        self.wait(0.5)

        f1 = self._face(squares[1])
        n1 = self._label(squares[1])
        self.play(Create(f1), FadeIn(n1),
                  Transform(self.read, self.readout("sides: 1, 1")),
                  run_time=1.0)
        self._adopt(f1)
        self.wait(0.9)

        # ---- step 1, slow (THE MECHANISM): the next square must fill the ----
        # ---- whole top edge, so its side is forced to be 1 + 1 --------------
        cap = self._recaption(cap, "the next square must\nfill the whole top edge")
        self.play(*self._refit(*self._fit(boxes[2])), run_time=0.9)
        self.wait(0.4)

        segs, seg_lbls = [], []
        for x in (0, 1):                  # the edge is two unit tops: 1 + 1
            seg = Line(self.to_screen(x, 1), self.to_screen(x + 1, 1),
                       color=RED, stroke_width=6)
            lbl = annotation("1", color=RED, font_size=26)
            lbl.move_to(seg.get_center() + UP * 0.34)
            segs.append(seg)
            seg_lbls.append(lbl)
        self.play(LaggedStart(Create(segs[0]), FadeIn(seg_lbls[0]),
                              Create(segs[1]), FadeIn(seg_lbls[1]),
                              lag_ratio=0.35), run_time=1.2)
        self.wait(0.8)

        # labels retire BEFORE the square grows over them
        self.play(Transform(self.read, self.readout("1 + 1 = 2")),
                  FadeOut(seg_lbls[0], shift=DOWN * 0.2),
                  FadeOut(seg_lbls[1], shift=DOWN * 0.2), run_time=0.7)
        self.wait(0.5)

        f2 = self._face(squares[2])
        n2 = self._label(squares[2])
        self.play(GrowFromEdge(f2, DOWN), FadeIn(n2), run_time=1.3,
                  rate_func=rate_functions.ease_out_cubic)
        self._adopt(f2)
        self.play(FadeOut(segs[0]), FadeOut(segs[1]), run_time=0.4)
        self.wait(1.2)

        # ---- step 2, medium: same move on the left --------------------------
        cap = self._recaption(cap, "same move on the left:\n1 + 2 = 3")
        self.play(*self._refit(*self._fit(boxes[3])),
                  Transform(self.read, self.readout("1 + 2 = 3")),
                  run_time=0.8)
        f3 = self._face(squares[3])
        n3 = self._label(squares[3])
        self.play(GrowFromEdge(f3, RIGHT), FadeIn(n3), run_time=1.1,
                  rate_func=rate_functions.ease_out_cubic)
        self._adopt(f3)
        self.wait(0.9)

        # ---- steps 3-6, accelerating: wrap around, zoom out -----------------
        cap = self._recaption(cap, "keep wrapping around:\neach side = the two before")
        for i, (rt_fit, rt_grow) in zip(range(4, 8),
                                        [(0.8, 0.9), (0.7, 0.7),
                                         (0.6, 0.6), (0.55, 0.55)]):
            if i == 7:                    # last fit = final framing, pinned low
                s2 = REG_W / (final_box[2] - final_box[0])
                fit = (s2, self._offset_for(final_box, s2, np.array(
                    [0.0, ART_BOTTOM + (final_box[3] - final_box[1]) * s2 / 2,
                     0.0])))
            else:
                fit = self._fit(boxes[i])
            rule = f"{FIBS[i - 2]} + {FIBS[i - 1]} = {FIBS[i]}"
            self.play(*self._refit(*fit),
                      Transform(self.read, self.readout(rule)),
                      run_time=rt_fit)
            face = self._face(squares[i])
            num = self._label(squares[i])
            self.play(GrowFromEdge(face, GROW_EDGE[squares[i][3]]),
                      FadeIn(num), run_time=rt_grow,
                      rate_func=rate_functions.ease_out_cubic)
            self._adopt(face)
        self.wait(1.0)
        s_fin, o_fin = self.s, self.o

        # ---- spiral: dim the squares, trace the quarter-circles -------------
        cap = self._recaption(cap, "one quarter circle\nin each square")
        self.play(*[f.animate.set_stroke(color=LINE, width=3)
                    for f in self.art],
                  *[l["mob"].animate.set_opacity(0.35)
                    for l in self.labels if l["alive"]],
                  run_time=0.7)
        self.wait(0.3)

        arcs = []
        for sq in squares:
            (cx, cy), r, theta = arc_of(sq)
            arcs.append(Arc(radius=r * self.s, start_angle=theta,
                            angle=PI / 2, arc_center=self.to_screen(cx, cy),
                            color=RED, stroke_width=6))
        total, weights = 3.4, [np.sqrt(a.radius) for a in arcs]
        times = [total * w / sum(weights) for w in weights]
        self.play(Succession(*[Create(a, rate_func=rate_functions.linear)
                               for a in arcs]), run_time=total)
        for a in arcs:
            self._adopt(a)
        self.wait(0.7)

        # ---- joints: zoom in — the curve has no seams ------------------------
        cap = self._recaption(cap, "every turn starts where\nthe last one ends")
        zoom = self._fit((-0.2, -0.5, 2.6, 2.3), w=5.4, h=5.4,
                         center=np.array([0.0, -1.0, 0.0]), cap=99.0)
        fades = [FadeOut(l["mob"]) for l in self.labels if l["alive"]]
        for l in self.labels:
            l["alive"] = False
        self.play(*self._refit(*zoom, move_labels=False), *fades,
                  run_time=1.5)
        self.wait(1.3)
        self.play(*self._refit(s_fin, o_fin), run_time=1.2)
        self.wait(0.4)

        # ---- ratios: neighbours close in on phi ------------------------------
        cap = self._recaption(cap, "divide each side\nby the one before")
        rows = []
        for k, i in enumerate((-3, -2, -1)):
            a, b = FIBS[i], FIBS[i - 1]
            row = annotation(f"{f'{a}/{b}':<5} = {a / b:.3f}",
                             font_size=21, color=INK)
            row.move_to([ROW_X, ROW_TOP - ROW_STEP * k, 0],
                        aligned_edge=LEFT)
            rows.append(row)
            self.play(FadeIn(row, shift=UP * 0.2),
                      run_time=0.55 if k == 0 else 0.5,
                      rate_func=rate_functions.ease_out_cubic)
            self.wait(0.25 if k == 0 else 0.2)
        self.wait(0.8)

        # ---- payoff: the whole rectangle is golden ---------------------------
        w_r = final_box[2] - final_box[0]
        h_r = final_box[3] - final_box[1]
        cap = self._recaption(cap, f"{w_r} × {h_r} —\na golden rectangle")
        golden = DashedVMobject(
            Rectangle(width=w_r * self.s, height=h_r * self.s,
                      color=INK, stroke_width=4),
            num_dashes=60,
        )
        golden.move_to(self.to_screen((final_box[0] + final_box[2]) / 2,
                                      (final_box[1] + final_box[3]) / 2))
        dims = annotation(f"{w_r} × {h_r}", font_size=22, color=INK)
        dims.next_to(golden, DOWN, buff=0.15)
        self.play(Create(golden), FadeIn(dims),
                  Transform(self.read,
                            self.readout(f"{FIBS[-2]} + {FIBS[-1]} = {w_r}")),
                  run_time=1.3)

        last = annotation(f"{f'{w_r}/{h_r}':<5} = {w_r / h_r:.3f}",
                          font_size=21, color=BLUE)
        last.move_to([ROW_X, ROW_TOP - ROW_STEP * 3, 0], aligned_edge=LEFT)
        self.play(FadeIn(last, shift=UP * 0.2), run_time=0.6,
                  rate_func=rate_functions.ease_out_cubic)
        self.wait(0.3)

        rule = Line([ROW_X, 0, 0], [ROW_X + 2.2, 0, 0], color=LINE,
                    stroke_width=2)
        rule.next_to(last, DOWN, buff=0.18).align_to(last, LEFT)
        phi_row = annotation(f"φ = {PHI:.5f}…", font_size=22, color=RED)
        phi_row.next_to(rule, DOWN, buff=0.18).align_to(last, LEFT)
        self.play(Create(rule), FadeIn(phi_row, shift=UP * 0.2), run_time=0.8)
        self.wait(0.4)

        # the ONE yellow emphasis of the video
        self.play(Circumscribe(phi_row, color=YELLOW, stroke_width=5),
                  run_time=1.1)
        self.wait(1.6)

        self.end_card("add the last two,\nforever. the shape\nis golden.",
                      kicker=" ".join(str(f) for f in FIBS) + " …", hold=3.0)

    # ---- the tiling-units "camera" ------------------------------------------
    def to_screen(self, x, y):
        return self.s * np.array([x, y, 0.0]) + self.o

    def _fit(self, box, w=REG_W, h=REG_H, center=REG_C, cap=SCALE_CAP):
        """Scale + offset that fits `box` (tiling units) into the region."""
        x0, y0, x1, y1 = box
        s = min(w / (x1 - x0), h / (y1 - y0), cap)
        return s, self._offset_for(box, s, center)

    @staticmethod
    def _offset_for(box, s, center):
        x0, y0, x1, y1 = box
        return center - s * np.array([(x0 + x1) / 2, (y0 + y1) / 2, 0.0])

    def _refit(self, s2, o2, move_labels=True):
        """Animations that move the whole build to a new (scale, offset).
        Labels counter-scale toward a readable height and retire (fade)
        once their square gets too small to hold them."""
        k = s2 / self.s
        d = o2 - k * self.o
        anims = [self.art.animate.scale(k, about_point=ORIGIN).shift(d)]
        if move_labels:
            for lab in self.labels:
                if not lab["alive"]:
                    continue
                m = lab["mob"]
                pos = s2 * np.array([lab["cx"], lab["cy"], 0.0]) + o2
                side_px = s2 * lab["side"]
                if side_px < 0.36:        # square too small for a number
                    anims.append(m.animate.scale(max(k, 0.2))
                                 .move_to(pos).set_opacity(0))
                    lab["alive"] = False
                else:
                    f = self._label_h(side_px) / m.height
                    anims.append(m.animate.scale(f).move_to(pos))
        self.s, self.o = s2, o2
        return anims

    @staticmethod
    def _label_h(side_px):
        return float(np.clip(0.42 * side_px, 0.18, 0.55))

    def _face(self, sq):
        x, y, side, _ = sq
        f = Square(side_length=side * self.s, color=BLUE, stroke_width=4)
        f.move_to(self.to_screen(x + side / 2, y + side / 2))
        return f

    def _label(self, sq):
        x, y, side, _ = sq
        num = annotation(str(side), color=INK, font_size=36)
        num.scale_to_fit_height(self._label_h(self.s * side))
        num.move_to(self.to_screen(x + side / 2, y + side / 2))
        self.labels.append(dict(mob=num, cx=x + side / 2, cy=y + side / 2,
                                side=side, alive=True))
        return num

    def _adopt(self, mob):
        """Migrate a played-in mobject into the anchor group so re-fits
        and zooms carry it along (without double-rendering)."""
        self.remove(mob)
        self.art.add(mob)

    def _recaption(self, old, text):
        """Cross-fade the caption in ONE play call (no blank-caption frame)."""
        new = self.caption(text)
        self.play(FadeOut(old), FadeIn(new), run_time=0.7)
        return new
