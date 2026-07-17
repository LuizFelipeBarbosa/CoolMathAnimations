"""PMFChart — a discrete bar chart for probability mass functions.

The convergence idiom this repo uses: the LIMIT distribution is drawn as a
stroke-only red outline, the MOVING distribution as solid blue bars that are
narrower, and the outline is kept on top (`scene.bring_to_front`). The bars
then visibly fill into the outline and lock when the two distributions merge.

Bar VGroups built from the same chart always have one rectangle per k in the
same order, so `Transform(old_bars, new_bars)` morphs them smoothly.
"""

from math import ceil, floor

import numpy as np
from manim import DOWN, VGroup, Line, Rectangle, VMobject

from lib.brand import BLUE, INK, RED, annotation, subline


class PMFChart:
    """A bar chart over an integer support.

    Args:
        ks: the support, e.g. range(0, 13).
        y_max: probability that should fill the chart's height. Bars taller
            than this overflow, so set it at or above the largest PMF value
            any frame will show.
        height / baseline / width: screen geometry.
    """

    def __init__(self, ks, y_max=0.40, height=4.0, baseline=-2.75,
                 width=9.4, x_center=0.0):
        self.ks = list(ks)
        n = max(len(self.ks) - 1, 1)
        self.dx = width / n
        self.x0 = x_center - width / 2
        self.baseline = baseline
        self.scale_y = height / y_max
        self.outline_w = self.dx * 0.77
        self.solid_w = self.dx * 0.59

    # ---- geometry -----------------------------------------------------------
    def x_at(self, i):
        """Screen x of the i-th bar (i indexes into ks, not the k value)."""
        return self.x0 + i * self.dx

    def _rect(self, i, p, width, **style):
        h = max(p * self.scale_y, 0.004)   # zero-prob bars stay non-degenerate
        r = Rectangle(width=width, height=h, **style)
        r.move_to([self.x_at(i), self.baseline + h / 2, 0])
        return r

    # ---- parts --------------------------------------------------------------
    def axis(self, label=None, tick_font=18):
        """Baseline, the k tick labels, and an optional axis caption."""
        line = Line([self.x_at(0) - self.dx * 0.7, self.baseline, 0],
                    [self.x_at(len(self.ks) - 1) + self.dx * 0.7,
                     self.baseline, 0],
                    color=INK, stroke_width=3)
        ticks = VGroup()
        for i, k in enumerate(self.ks):
            t = annotation(str(k), font_size=tick_font, color=INK)
            t.move_to([self.x_at(i), self.baseline - 0.28, 0])
            ticks.add(t)
        parts = VGroup(line, ticks)
        if label:
            cap = subline(label, font_size=15)
            cap.next_to(line, DOWN, buff=0.6)
            parts.add(cap)
        return parts

    def solid_bars(self, probs, color=BLUE):
        """The moving distribution: flat filled bars, thin ink stroke."""
        return VGroup(*[
            self._rect(i, p, self.solid_w, fill_color=color, fill_opacity=1.0,
                       stroke_color=INK, stroke_width=1.5)
            for i, p in enumerate(probs)
        ])

    def outline_bars(self, probs, color=RED):
        """The limiting distribution: stroke-only frames to converge into."""
        return VGroup(*[
            self._rect(i, p, self.outline_w, fill_opacity=0.0,
                       stroke_color=color, stroke_width=4)
            for i, p in enumerate(probs)
        ])

    def marker(self, i, color, size=0.12):
        """A small solid square on the axis — the brand's one yellow accent
        per composition (e.g. marking a mean)."""
        m = Rectangle(width=size, height=size, fill_color=color,
                      fill_opacity=1, stroke_width=0)
        m.move_to([self.x_at(i), self.baseline, 0])
        return m


class ContinuousChart:
    """A density chart over a real interval — PMFChart's continuous sibling.

    Owns the linear real-x → screen map: every part is placed through
    x_of / y_of, so bars, curves, and markers line up by construction.
    Bar VGroups built with the same number of centers (or bins) always have
    that many rectangles in order, so `Transform(old, new)` morphs smoothly.

    Args:
        x_min, x_max: the real interval shown.
        y_max: density that should fill the chart's height.
        height / baseline / width / x_center: screen geometry.
    """

    def __init__(self, x_min, x_max, y_max, height=4.0, baseline=-2.75,
                 width=9.4, x_center=0.0):
        self.x_min = x_min
        self.x_max = x_max
        self.scale_x = width / (x_max - x_min)
        self.x_left = x_center - width / 2
        self.baseline = baseline
        self.scale_y = height / y_max

    # ---- geometry -----------------------------------------------------------
    def x_of(self, x):
        """Screen x of the real value x."""
        return self.x_left + (x - self.x_min) * self.scale_x

    def y_of(self, y):
        """Screen y of the density/level y."""
        return self.baseline + y * self.scale_y

    def _rect(self, center, w, d, **style):
        h = max(d * self.scale_y, 0.004)   # zero-density bars stay visible
        r = Rectangle(width=w * self.scale_x, height=h, **style)
        r.move_to([self.x_of(center), self.baseline + h / 2, 0])
        return r

    # ---- parts --------------------------------------------------------------
    def axis(self, label=None, ticks=None, tick_font=18):
        """Baseline, tick labels at the given real xs (default: the integers
        in [x_min, x_max]), and an optional axis caption."""
        if ticks is None:
            ticks = range(ceil(self.x_min), floor(self.x_max) + 1)
        line = Line([self.x_of(self.x_min) - 0.35, self.baseline, 0],
                    [self.x_of(self.x_max) + 0.35, self.baseline, 0],
                    color=INK, stroke_width=3)
        tick_labels = VGroup()
        for t in ticks:
            lbl = annotation(f"{t:g}", font_size=tick_font, color=INK)
            lbl.move_to([self.x_of(t), self.baseline - 0.28, 0])
            tick_labels.add(lbl)
        parts = VGroup(line, tick_labels)
        if label:
            cap = subline(label, font_size=15)
            cap.next_to(line, DOWN, buff=0.6)
            parts.add(cap)
        return parts

    def bars_at(self, centers, width, densities, color=BLUE):
        """The moving distribution: solid bars, one per center, all `width`
        wide in real units."""
        return VGroup(*[
            self._rect(c, width, d, fill_color=color, fill_opacity=1.0,
                       stroke_color=INK, stroke_width=1.5)
            for c, d in zip(centers, densities)
        ])

    def hist_bars(self, densities, color=BLUE):
        """len(densities) equal touching bins spanning [x_min, x_max]. Bins
        thinner than 0.1 screen units drop the ink stroke — thin bars turn
        to mud with strokes."""
        w = (self.x_max - self.x_min) / len(densities)
        sw = 1.5 if w * self.scale_x >= 0.1 else 0
        return VGroup(*[
            self._rect(self.x_min + (i + 0.5) * w, w, d, fill_color=color,
                       fill_opacity=1.0, stroke_color=INK, stroke_width=sw)
            for i, d in enumerate(densities)
        ])

    def outline_bars_at(self, centers, width, densities, color=RED):
        """The limiting distribution: stroke-only frames to converge into."""
        return VGroup(*[
            self._rect(c, width, d, fill_opacity=0.0,
                       stroke_color=color, stroke_width=4)
            for c, d in zip(centers, densities)
        ])

    def curve(self, xs, ys, color=RED, stroke_width=4):
        """Stroke-only polyline through the (x, y) points — limit curves,
        CDFs, and eCDF staircases (an ecdf evaluated on a fixed fine grid,
        ~300 points, reads as a staircase)."""
        v = VMobject(stroke_color=color, stroke_width=stroke_width,
                     fill_opacity=0.0)
        v.set_points_as_corners(
            [[self.x_of(x), self.y_of(y), 0] for x, y in zip(xs, ys)])
        return v

    def marker(self, x, color, size=0.12):
        """A small solid square on the axis at real x."""
        m = Rectangle(width=size, height=size, fill_color=color,
                      fill_opacity=1, stroke_width=0)
        m.move_to([self.x_of(x), self.baseline, 0])
        return m
