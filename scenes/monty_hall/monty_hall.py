"""The Monty Hall problem — why switching wins 2/3 of the time (9:16 short).

Concrete anchor: THREE doors, ONE car, TWO goats. You pick door 1. The host
(who KNOWS where the car is) always opens a goat door among the two he
didn't give you. In THIS instance the car is behind door 3, so once you've
picked door 1 the host has no choice at all — door 2 is the only goat door
he's allowed to open. That forced move is the whole mechanism: the 2/3
chance "the car is in one of the other two doors" doesn't vanish when he
opens one of them — it collapses onto whichever one he leaves closed.

Mechanism beat: since you always pick door 1, there are exactly three
equally likely worlds for where the car actually is. Walk all three and see
what "always switch" does in each:

    car @ 1 -> host opens 2 (or 3) -> switch lands on a goat  -> LOSE
    car @ 2 -> host is FORCED to open 3 -> switch lands on car -> WIN
    car @ 3 -> host is FORCED to open 2 -> switch lands on car -> WIN   (our anchor)

Two worlds out of three, switching wins. Staying only wins the one world
where your first guess was already right (1/3).

Math check (uv run python -, no libraries beyond stdlib):
    Fix pick = door 1 (symmetric in the other two by relabeling).
    For each car in {1,2,3}, host opens a door != pick, != car (if two
    candidates, split the weight evenly), switch = the one remaining door.

    car=1 host=2 switch->3 switch_win=False stay_win=True
    car=1 host=3 switch->2 switch_win=False stay_win=True
    car=2 host=3 switch->2 switch_win=True  stay_win=False   (forced host move)
    car=3 host=2 switch->3 switch_win=True  stay_win=False   (forced host move)

    P(switch wins) = 2/3 = 0.6667   P(stay wins) = 1/3 = 0.3333
    200,000-trial Monte Carlo (random car, random pick, random legal host
    reveal): switch win rate 0.6659, stay win rate 0.3341 -- matches.

Render:  tools/render.sh monty_hall          (draft, 480x854@15)
Check:   uv run python tools/frames.py monty_hall

# BEATS (cumulative seconds, draft-verified against media/frames/MontyHall,
# draft duration 50.8s):
#   0.0   title card: "should you switch?"
#   5.3   setup: 3 closed doors, you pick door 1
#  14.5   step 1 (slow): host is forced to open door 2 -- a goat
#  17.5   step 2: the offer -- stick with 1, or switch to 3?
#  20.7   mechanism: 3 equally likely worlds for the car, switch in each
#  28.8   mechanism recap: 2 of 3 worlds win by switching
#  35.4   payoff: bars, stay 1/3 vs switch 2/3, yellow accent on switch
#  40.6   recap line
#  43.4   end card; ends ~50.8
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Cross,
    CurvedArrow,
    FadeIn,
    FadeOut,
    Flash,
    LaggedStart,
    Rectangle,
    Square,
    VGroup,
    rate_functions,
)

from lib.base import BrandShortScene, use_portrait
from lib.brand import BLUE, INK, LINE, RED, YELLOW, annotation, headline

use_portrait()   # MUST run at import time, before the class body

# ---- The anchor instance ----------------------------------------------------
DOOR_W, DOOR_H = 1.6, 2.6
DOOR_XS = [-2.1, 0.0, 2.1]
DOOR_Y = -0.35

PICK = 1
CAR = 3          # the anchor's true placement
HOST_OPENS = 2   # forced: only door != PICK and != CAR
SWITCH_TO = 3

# The three equally likely worlds (pick is always door 1 by symmetry).
CASES = [
    dict(car=1, host=2, target=3, win=False),
    dict(car=2, host=3, target=2, win=True),
    dict(car=3, host=2, target=3, win=True),   # == our anchor
]


def make_door(number, content_text, content_color):
    """A closed door: content hidden behind an opaque face. Returns
    (door_group, face) -- FadeOut(face) reveals the content underneath."""
    panel = Rectangle(width=DOOR_W, height=DOOR_H, fill_color=LINE,
                       fill_opacity=1, stroke_color=INK, stroke_width=3)
    num = headline(str(number), font_size=40, color=INK)
    num.move_to(panel.get_center())
    face = VGroup(panel, num)
    content = annotation(content_text, font_size=24, color=content_color)
    content.move_to(panel.get_center())
    door = VGroup(content, face)
    return door, face


def mini_row(car, host, target, size=0.6, gap=0.16):
    """One compact door-triad for the mechanism beat: red = car, cross =
    host's forced-open door, blue ring = the door you'd switch to."""
    cells = []
    for i in (1, 2, 3):
        sq = Square(side_length=size, stroke_color=INK, stroke_width=2,
                    fill_color=(RED if i == car else LINE),
                    fill_opacity=(1.0 if i == car else 0.35))
        num = annotation(str(i), font_size=13, color=INK)
        num.move_to(sq.get_center())
        cell = VGroup(sq, num)
        if i == host:
            cell.add(Cross(sq, stroke_color=INK, stroke_width=3,
                            scale_factor=0.55))
        if i == target:
            ring = Square(side_length=size * 1.35, stroke_color=BLUE,
                          stroke_width=4, fill_opacity=0)
            ring.move_to(sq.get_center())
            cell.add(ring)
        cells.append(cell)
    return VGroup(*cells).arrange(RIGHT, buff=gap)


class MontyHall(BrandShortScene):
    def construct(self):
        # 1. HOOK
        self.title_card("should you\nswitch?", "3 doors. 1 car. 2 goats.",
                        hold=1.6)
        self.add_watermark()

        # 2. SETUP -- the anchor: three closed doors, one pick.
        stage, _ = self.stage_label("the deal")
        cap = self.caption("pick a door.\none hides a car.")
        self.play(FadeIn(stage), FadeIn(cap), run_time=0.6)

        specs = [(1, "GOAT", INK), (2, "GOAT", INK), (3, "CAR", RED)]
        doors, faces = [], []
        for (num, txt, col), x in zip(specs, DOOR_XS):
            door, face = make_door(num, txt, col)
            door.move_to([x, DOOR_Y, 0])
            doors.append(door)
            faces.append(face)
        doors_group = VGroup(*doors)
        self.play(LaggedStart(*[FadeIn(d, shift=UP * 0.3) for d in doors],
                              lag_ratio=0.15), run_time=1.2,
                  rate_func=rate_functions.ease_out_cubic)
        self.wait(1.0)

        pick_ring = Rectangle(width=DOOR_W + 0.16, height=DOOR_H + 0.16,
                              stroke_color=BLUE, stroke_width=6,
                              fill_opacity=0)
        pick_ring.move_to(doors[0].get_center())
        pick_label = annotation("you pick\ndoor 1", font_size=22,
                                color=BLUE)
        pick_label.next_to(doors[0], DOWN, buff=0.35)
        self.play(FadeIn(pick_ring), FadeIn(pick_label, shift=UP * 0.2),
                  run_time=0.8)
        self.wait(1.8)

        # 3a. STEP 1 (slow, complete) -- the host is FORCED to open door 2.
        cap2 = self.caption("the host knows\nwhere the car is")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(1.3)

        cap2 = self.caption("he can't open your\ndoor, or the car")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(1.3)

        cap2 = self.caption("so door 2 is the\nONLY one he can open")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.play(FadeOut(faces[1], shift=UP * 0.4), run_time=1.1)
        self.wait(1.9)

        # 3b. STEP 2 -- the offer.
        cap2 = self.caption("stick with 1...\nor switch to 3?")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        switch_arc = CurvedArrow(doors[0].get_top() + UP * 0.15,
                                 doors[2].get_top() + UP * 0.15,
                                 color=BLUE, stroke_width=5)
        switch_lbl = annotation("switch?", font_size=20, color=BLUE)
        switch_lbl.next_to(switch_arc, UP, buff=0.12)
        self.play(FadeIn(switch_arc), FadeIn(switch_lbl, shift=DOWN * 0.15),
                  run_time=0.8)
        self.wait(1.8)

        # 4. MECHANISM -- the anchor recedes; the 3 equally likely worlds
        #    take its place. Row 3 (car @ 3) IS the case we just watched.
        anchor_bits = VGroup(doors_group, pick_ring, pick_label,
                             switch_arc, switch_lbl)
        cap2 = self.caption("why does switching\nwin more often?")

        rows = [mini_row(**{k: v for k, v in c.items() if k != "win"})
                for c in CASES]
        row_stack = VGroup(*rows).arrange(DOWN, buff=0.62)
        row_stack.move_to([0.15, -0.6, 0])
        row3 = rows[2]   # already positioned by the arrange() call above

        self.play(FadeOut(cap), FadeIn(cap2),
                  FadeOut(anchor_bits, shift=DOWN * 0.3),
                  FadeIn(row3, shift=DOWN * 0.3), run_time=1.0)
        cap = cap2
        self.wait(1.1)

        left_lbls, right_lbls = [], []
        for row, c in zip(rows, CASES):
            ll = annotation(f"car: {c['car']}", font_size=15, color=INK)
            ll.next_to(row, LEFT, buff=0.28)
            rl = annotation("WIN" if c["win"] else "LOSE", font_size=16,
                           color=(BLUE if c["win"] else INK))
            rl.next_to(row, RIGHT, buff=0.28)
            left_lbls.append(ll)
            right_lbls.append(rl)

        self.play(FadeIn(left_lbls[2], shift=RIGHT * 0.15),
                  FadeIn(right_lbls[2], shift=LEFT * 0.15), run_time=0.6)
        self.wait(1.2)

        self.play(
            LaggedStart(
                FadeIn(VGroup(rows[0], left_lbls[0], right_lbls[0]),
                       shift=DOWN * 0.25),
                FadeIn(VGroup(rows[1], left_lbls[1], right_lbls[1]),
                       shift=DOWN * 0.25),
                lag_ratio=0.4),
            run_time=1.6)
        self.wait(2.6)

        # 5. MECHANISM RECAP -- tally the three worlds.
        cap2 = self.caption("2 worlds out of 3,\nswitching wins")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(2.0)

        cap2 = self.caption("staying only wins\nif you guessed right")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        self.wait(2.3)

        # 6. PAYOFF -- collapse the tally into the general fact: bars.
        mech_group = VGroup(row_stack, *left_lbls, *right_lbls)
        cap2 = self.caption("switch: 2/3.\nstay: 1/3.")
        self.play(FadeOut(cap), FadeIn(cap2),
                  FadeOut(mech_group, shift=UP * 0.3), run_time=0.8)
        cap = cap2
        self.wait(0.3)

        bar_w = 1.3
        base_y = -1.4
        stay_h, switch_h = 1.3, 2.6
        stay_bar = Rectangle(width=bar_w, height=stay_h, fill_color=INK,
                             fill_opacity=0.7, stroke_width=0)
        stay_bar.move_to([-1.3, base_y + stay_h / 2, 0])
        switch_bar = Rectangle(width=bar_w, height=switch_h,
                               fill_color=BLUE, fill_opacity=1,
                               stroke_width=0)
        switch_bar.move_to([1.3, base_y + switch_h / 2, 0])
        stay_lbl = annotation("stay\n1/3", font_size=20, color=INK)
        stay_lbl.next_to(stay_bar, DOWN, buff=0.3)
        switch_lbl2 = annotation("switch\n2/3", font_size=20, color=BLUE)
        switch_lbl2.next_to(switch_bar, DOWN, buff=0.3)

        self.play(FadeIn(stay_bar, shift=UP * 0.3),
                  FadeIn(stay_lbl, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(switch_bar, shift=UP * 0.3),
                  FadeIn(switch_lbl2, shift=UP * 0.2), run_time=0.9)
        self.wait(0.8)
        self.play(Flash(switch_bar.get_top(), color=YELLOW, flash_radius=0.5,
                        line_length=0.3), run_time=0.8)
        self.wait(2.0)

        # 7. RECAP.
        cap2 = self.caption("switching doubles\nyour odds")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        self.wait(2.2)

        self.end_card("switching wins\ntwice as often.",
                      kicker="2/3 vs 1/3", hold=3.4)
