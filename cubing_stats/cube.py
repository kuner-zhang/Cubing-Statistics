"""
Work out what a 3x3 scramble looks like and draw it as a net:

          U
        L F R B
          D

How it works
------------
Every sticker has a position (x, y, z), each -1, 0 or 1, and a direction it
faces (its "normal"). Axes: x points to R, y points to U, z points to F.
A move like R rotates every sticker with x == 1 by 90 degrees around the
x axis, so there are no per-face sticker cycles to write by hand.

Supported moves: U D L R F B, wide moves (Rw / r), slices (M E S) and
rotations (x y z), each with ' or 2 (or 3). Anything else is ignored.

Orientation is the WCA one csTimer uses: white on top, green in front.
"""

from __future__ import annotations

import re

SOLVED_COLOURS = {"U": "white", "D": "yellow", "F": "green", "B": "blue", "R": "red", "L": "orange"}

# Exact colours used in the picture
HEX = {"white": "#ffffff", "yellow": "#ffd500", "green": "#009b48",
       "blue": "#0046ad", "red": "#b71234", "orange": "#ff5800"}

# Outward direction of each face
FACE_NORMAL = {"U": (0, 1, 0), "D": (0, -1, 0), "R": (1, 0, 0),
               "L": (-1, 0, 0), "F": (0, 0, 1), "B": (0, 0, -1)}

# move letter -> (axis the turn is clockwise around, layers it turns).
# Layers are values of (position . axis): 1 = the outer face, 0 = the middle.
MOVES = {
    **{f: (FACE_NORMAL[f], {1}) for f in "UDRLFB"},           # face turns
    **{f.lower(): (FACE_NORMAL[f], {1, 0}) for f in "UDRLFB"},  # wide (r = Rw)
    "M": (FACE_NORMAL["L"], {0}), "E": (FACE_NORMAL["D"], {0}), "S": (FACE_NORMAL["F"], {0}),
    "x": (FACE_NORMAL["R"], {1, 0, -1}), "y": (FACE_NORMAL["U"], {1, 0, -1}),
    "z": (FACE_NORMAL["F"], {1, 0, -1}),
}

MOVE_RE = re.compile(r"^([UDRLFBudrlfbMESxyz])(w?)(\d*)('?)$")


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _turn(v, n):
    """Rotate vector v a quarter turn clockwise, looking at the cube from the
    n side (i.e. -90 degrees about n): v' = -(n x v) + n (n . v)."""
    c, d = _cross(n, v), _dot(n, v)
    return (-c[0] + n[0] * d, -c[1] + n[1] * d, -c[2] + n[2] * d)


def _solved():
    """List of stickers: [position, normal, colour]."""
    stickers = []
    for face, n in FACE_NORMAL.items():
        free = [i for i in range(3) if n[i] == 0]
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                # position: 1 along the normal, a/b along the other two axes
                pos = list(n)
                pos[free[0]], pos[free[1]] = a, b
                stickers.append([tuple(pos), n, SOLVED_COLOURS[face]])
    return stickers


def _apply_move(stickers, token: str):
    m = MOVE_RE.match(token)
    if not m:
        return  # unknown token: skip it rather than crash
    letter, wide, count, prime = m.groups()
    if wide:
        letter = letter.lower()
    axis, layers = MOVES[letter]
    turns = (int(count) if count else 1) * (3 if prime else 1) % 4
    for _ in range(turns):
        for s in stickers:
            if _dot(s[0], axis) in layers:
                s[0], s[1] = _turn(s[0], axis), _turn(s[1], axis)


# Where each sticker goes in its face's 3x3 grid, as seen in the net:
# face -> function(position) -> (row, col)
_GRID = {
    "U": lambda p: (p[2] + 1, p[0] + 1),       # back edge at the top
    "D": lambda p: (1 - p[2], p[0] + 1),       # front edge at the top
    "F": lambda p: (1 - p[1], p[0] + 1),
    "B": lambda p: (1 - p[1], 1 - p[0]),
    "R": lambda p: (1 - p[1], 1 - p[2]),
    "L": lambda p: (1 - p[1], p[2] + 1),
}


def apply_scramble(scramble: str) -> dict[str, list[str]]:
    """Cube state after the scramble: {face: 9 colour names}, each face read
    left-to-right, top-to-bottom as it appears in the net."""
    stickers = _solved()
    for token in scramble.split():
        _apply_move(stickers, token)

    state = {f: [""] * 9 for f in FACE_NORMAL}
    for pos, normal, colour in stickers:
        face = next(f for f, n in FACE_NORMAL.items() if n == normal)
        r, c = _GRID[face](pos)
        state[face][r * 3 + c] = colour
    return state


# Top-left corner of each face in the net, in units of one face
_NET_POS = {"U": (1, 0), "L": (0, 1), "F": (1, 1), "R": (2, 1), "B": (3, 1), "D": (1, 2)}


def draw_scramble(scramble: str, sticker: int = 22) -> str:
    """SVG of the scrambled cube's net. `sticker` = sticker size in pixels."""
    state = apply_scramble(scramble)
    gap = 4                                   # space between faces
    face_px = 3 * sticker + gap
    w, h = 4 * face_px + gap, 3 * face_px + gap

    rects = []
    for face, (fx, fy) in _NET_POS.items():
        x0, y0 = gap + fx * face_px, gap + fy * face_px
        for i, colour in enumerate(state[face]):
            r, c = divmod(i, 3)
            rects.append(
                f'<rect x="{x0 + c * sticker}" y="{y0 + r * sticker}" width="{sticker}" '
                f'height="{sticker}" rx="2" fill="{HEX[colour]}" stroke="#1a1a1a" stroke-width="1.5"/>'
            )
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}">{"".join(rects)}</svg>')
