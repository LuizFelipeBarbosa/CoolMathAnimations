"""The Fibonacci square tiling and its quarter-circle spiral.

Squares are laid down counter-clockwise — right, top, left, bottom — each one
filling the long side of the block built so far, so its side length is forced
to be the sum of the two before it. That is the Fibonacci rule, made of
geometry rather than arithmetic.

Each square carries one quarter-circle. Centering that arc on the corner given
below makes every arc start exactly where the previous one ended (verified:
zero gap), so the arcs join into a single continuous spiral.

All coordinates are in *tiling units* (one unit = the side of the first
square). Scale them to the screen at the call site.
"""

from math import radians

PHI = (1 + 5 ** 0.5) / 2      # 1.6180339887…

RIGHT, TOP, LEFT, BOTTOM = 0, 1, 2, 3

# Which corner of the square its quarter-circle is centred on, and the angle
# the arc starts at. The arc always sweeps +90 degrees (counter-clockwise).
_ARC = {
    RIGHT:  (lambda x, y, s: (x, y + s), 270),      # top-left corner
    TOP:    (lambda x, y, s: (x, y), 0),            # bottom-left
    LEFT:   (lambda x, y, s: (x + s, y), 90),       # bottom-right
    BOTTOM: (lambda x, y, s: (x + s, y + s), 180),  # top-right
}


def fib(n):
    """The first n Fibonacci numbers: 1, 1, 2, 3, 5, 8, …"""
    seq = [1, 1]
    while len(seq) < n:
        seq.append(seq[-1] + seq[-2])
    return seq[:n]


def tiling(fibs):
    """Lay the squares out.

    Returns (squares, box) where each square is (x, y, size, direction) with
    (x, y) its lower-left corner, and box is the bounding rectangle
    [x0, y0, x1, y1] of the whole tiling — which is itself a golden rectangle.
    """
    s0 = fibs[0]
    squares = [(0, 0, s0, BOTTOM)]     # the seed square arcs like a BOTTOM one
    box = [0, 0, s0, s0]

    for j, f in enumerate(fibs[1:]):
        d = j % 4
        x0, y0, x1, y1 = box
        if d == RIGHT:
            squares.append((x1, y0, f, d))
            box[2] = x1 + f
        elif d == TOP:
            squares.append((x0, y1, f, d))
            box[3] = y1 + f
        elif d == LEFT:
            squares.append((x0 - f, y0, f, d))
            box[0] = x0 - f
        else:
            squares.append((x0, y0 - f, f, d))
            box[1] = y0 - f
    return squares, box


def arc_of(square):
    """The quarter-circle for a square: (center, radius, start_angle_radians).
    Sweep is always +pi/2."""
    x, y, size, d = square
    corner, deg = _ARC[d]
    return corner(x, y, size), size, radians(deg)
