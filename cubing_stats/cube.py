"""
Draw what a scramble looks like - YOUR CODE GOES HERE.

Search this file for  ">>> YOUR CODE HERE".

Suggested approach:
  1. Represent the cube as 6 faces x 9 stickers, e.g.
        state = {"U": ["W"]*9, "D": ["Y"]*9, "F": ["G"]*9,
                 "B": ["B"]*9, "R": ["R"]*9, "L": ["O"]*9}
     (stickers numbered 0..8 left-to-right, top-to-bottom, looking at the face)
  2. Write apply_move(state, "R"), handling the suffixes ' and 2.
     A quarter turn = rotate that face's own 9 stickers + cycle 3 stickers
     on each of the 4 neighbouring faces.
  3. apply_scramble = split the string on spaces and apply each move.
  4. Draw the net (the usual cross layout):
              U
            L F R B
              D
     either as an SVG string or a matplotlib figure.
"""

from __future__ import annotations

SOLVED_COLOURS = {"U": "white", "D": "yellow", "F": "green", "B": "blue", "R": "red", "L": "orange"}


def apply_scramble(scramble: str) -> dict[str, list[str]]:
    """Return the cube state after applying the scramble to a solved cube."""
    # >>> YOUR CODE HERE
    raise NotImplementedError("cube.apply_scramble")


def draw_scramble(scramble: str):
    """Return a picture of the scrambled cube for the solve-details panel.
    The app accepts EITHER:
      * an SVG string ("<svg ...>...</svg>"), or
      * a matplotlib Figure.
    """
    # >>> YOUR CODE HERE
    raise NotImplementedError("cube.draw_scramble")
