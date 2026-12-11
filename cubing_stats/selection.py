"""
Turn a typed selection like "1-32, 40, 45-50" into solve numbers.

This file is DONE (it's plumbing for the subset tabs).
"""

from __future__ import annotations


def parse_selection(text: str, max_number: int) -> list[int]:
    """'1-5, 8, 10-12' -> [1, 2, 3, 4, 5, 8, 10, 11, 12]
    Numbers outside 1..max_number are dropped. Raises ValueError on bad input."""
    picked: set[int] = set()
    for part in text.replace(";", ",").split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = (int(x) for x in part.split("-", 1))
            if a > b:
                a, b = b, a
            picked.update(range(a, b + 1))
        else:
            picked.add(int(part))
    return sorted(n for n in picked if 1 <= n <= max_number)
