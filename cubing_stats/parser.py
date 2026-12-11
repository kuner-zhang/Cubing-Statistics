"""
Parse a csTimer export (.txt, a single line of JSON) into Python objects.

This file is DONE - you shouldn't need to edit it. It gives you:

    Solve    - one solve (time, penalty, scramble, comment, date, number)
    Session  - one csTimer session (name + list of Solves)
    parse_cstimer(text) -> list[Session]

csTimer format reminder - each solve is:
    [[penalty, time_ms, ...splits], "scramble", "comment", unix_timestamp]
    penalty: 0 = OK, 2000 = +2, -1 = DNF
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field, replace
from datetime import datetime


PENALTY_OK = 0
PENALTY_PLUS2 = 2000
PENALTY_DNF = -1


@dataclass(frozen=True)
class Solve:
    number: int            # 1-based position, ordered by timestamp (1 = oldest)
    raw_ms: int            # time as measured, WITHOUT any +2
    penalty: int           # 0, 2000 (+2) or -1 (DNF)
    scramble: str
    comment: str
    timestamp: int         # unix seconds
    splits_ms: tuple = field(default_factory=tuple)  # multi-phase splits, usually empty

    # ---- handy derived values -------------------------------------------------
    @property
    def is_dnf(self) -> bool:
        return self.penalty == PENALTY_DNF

    @property
    def is_plus2(self) -> bool:
        return self.penalty == PENALTY_PLUS2

    @property
    def final_ms(self) -> float:
        """Official time in ms (+2 included). DNF -> math.inf, so it sorts last
        and makes min() / sorting just work."""
        if self.is_dnf:
            return math.inf
        return self.raw_ms + (PENALTY_PLUS2 if self.is_plus2 else 0)

    @property
    def seconds(self) -> float:
        """Official time in seconds (DNF -> math.inf)."""
        return self.final_ms / 1000

    @property
    def date(self) -> datetime:
        """Local date/time the solve was done."""
        return datetime.fromtimestamp(self.timestamp)

    def display(self) -> str:
        """e.g. '9.631', '12.345+', 'DNF(10.419)'"""
        base = f"{self.raw_ms / 1000:.3f}"
        if self.is_dnf:
            return f"DNF({base})"
        if self.is_plus2:
            return f"{(self.raw_ms + PENALTY_PLUS2) / 1000:.3f}+"
        return base


@dataclass
class Session:
    key: str               # e.g. "session1"
    name: str              # e.g. "3x3" (from properties.sessionData, falls back to key)
    solves: list[Solve]


def renumber(solves: list[Solve]) -> list[Solve]:
    """Sort solves by timestamp and number them 1..n.
    Used both when parsing and when you make a subset (so a subset of
    solves #4, #9, #30 becomes #1, #2, #3 in its own tab)."""
    ordered = sorted(solves, key=lambda s: (s.timestamp, s.number))
    return [replace(s, number=i) for i, s in enumerate(ordered, start=1)]


def _parse_solve(raw, fallback_number: int) -> Solve:
    times = raw[0]
    penalty, raw_ms = int(times[0]), int(times[1])
    splits = tuple(int(x) for x in times[2:])
    scramble = raw[1] if len(raw) > 1 else ""
    comment = raw[2] if len(raw) > 2 else ""
    timestamp = int(raw[3]) if len(raw) > 3 else 0
    return Solve(fallback_number, raw_ms, penalty, scramble, comment, timestamp, splits)


def _session_names(data: dict) -> dict[str, str]:
    """properties.sessionData is a *string* of JSON: {"1": {"name": "3x3", ...}}"""
    try:
        sd = data.get("properties", {}).get("sessionData", "{}")
        if isinstance(sd, str):
            sd = json.loads(sd)
        return {f"session{k}": str(v.get("name", f"session{k}")) for k, v in sd.items()}
    except (ValueError, AttributeError):
        return {}


def parse_cstimer(text: str) -> list[Session]:
    """Parse the full contents of a csTimer export file."""
    data = json.loads(text)
    names = _session_names(data)

    sessions = []
    for key, value in data.items():
        if not key.startswith("session") or not isinstance(value, list):
            continue
        solves = [_parse_solve(raw, i) for i, raw in enumerate(value, start=1)]
        sessions.append(Session(key, names.get(key, key), renumber(solves)))

    # session1, session2, ..., session10 (numeric, not alphabetical)
    sessions.sort(key=lambda s: int(s.key[len("session"):]) if s.key[7:].isdigit() else 10**9)
    return sessions


def load_file(path: str) -> list[Session]:
    with open(path, encoding="utf-8") as f:
        return parse_cstimer(f.read())


if __name__ == "__main__":
    # quick check:  python -m cubing_stats.parser sample_data/sample.txt
    import sys

    for sess in load_file(sys.argv[1]):
        print(f"{sess.key} ({sess.name}): {len(sess.solves)} solves")
        for s in sess.solves[:5]:
            print(f"  #{s.number:<4} {s.display():>14}  {s.date:%Y-%m-%d %H:%M}  {s.scramble}")
