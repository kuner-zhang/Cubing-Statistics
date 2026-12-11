"""
Statistics - YOUR CODE GOES HERE.

Every function below is a stub. Search this file for  ">>> YOUR CODE HERE".
Until you implement a function it raises NotImplementedError, and the app
shows a grey "TODO" box in the place where its output will appear.

Useful things on a Solve (see parser.py):
    s.number     1-based, chronological
    s.final_ms   official time in ms (+2 included), math.inf for DNF
    s.seconds    same in seconds
    s.is_dnf, s.is_plus2, s.raw_ms, s.penalty
    s.scramble, s.comment, s.timestamp, s.date (datetime)
    s.display()  '9.631' / '12.345+' / 'DNF(10.419)'

WCA / csTimer averaging rules (for reference):
    aoN: drop the best ceil(N*0.05) and worst ceil(N*0.05) times, mean the rest
         (ao5 -> drop 1 each side, ao12 -> 1 each side, ao100 -> 5 each side).
    DNFs count as the worst times. If there are more DNFs than get dropped,
    the whole average is DNF (return math.inf).
    moN (e.g. mo3): plain mean, any DNF -> DNF.
"""

from __future__ import annotations

import math

import pandas as pd

from .parser import Solve


# The averages shown in the "best averages" table. Edit freely.
AVERAGE_SIZES = [5, 12, 25, 50, 100, 200, 500, 1000]


def average_of(solves: list[Solve]) -> float:
    """Trimmed average (in seconds) of exactly these solves, WCA style.
    Return math.inf for a DNF average."""
    times = sorted(s.final_ms for s in solves)        # DNFs (inf) end up last
    n = len(times)
    if n == 0:
        return math.inf
    trim = math.ceil(n * 0.05) if n >= 3 else 0       # ao5/ao12 -> 1 each side
    kept = times[trim:n - trim]
    if math.inf in kept:                              # more DNFs than were dropped
        return math.inf
    return sum(kept) / len(kept) / 1000


def rolling_average(solves: list[Solve], n: int) -> list[float | None]:
    """aoN ending at every solve. Same length as `solves`; the first n-1
    entries are None (not enough solves yet). Used for the ao5/ao12 lines."""
    return [None if i + 1 < n else average_of(solves[i + 1 - n:i + 1])
            for i in range(len(solves))]


def best_average(solves: list[Solve], n: int) -> tuple[float, int] | None:
    """Best aoN in the list -> (average_seconds, number_of_first_solve_in_it).
    None if there are fewer than n solves."""
    # >>> YOUR CODE HERE
    raise NotImplementedError("stats.best_average")


def summary(solves: list[Solve]) -> dict[str, object]:
    """Headline numbers for the top of a tab. Whatever you put in this dict is
    shown as a row of metric tiles, e.g.
        {"Solves": 412, "Best": "7.93", "Mean": "10.21", "Median": ..., "Std dev": ..., "DNFs": 3}
    """
    # >>> YOUR CODE HERE
    raise NotImplementedError("stats.summary")


def best_averages_table(solves: list[Solve]) -> pd.DataFrame:
    """Table of best + current average for each size in AVERAGE_SIZES, e.g.
        columns: Average | Best | Best starts at solve # | Current
    """
    # >>> YOUR CODE HERE
    raise NotImplementedError("stats.best_averages_table")


def solves_table(solves: list[Solve]) -> pd.DataFrame:
    """The sortable solve list. Streamlit lets you sort by clicking a column
    header, so you just return a DataFrame.

    STARTER VERSION (works already) - extend it! Ideas: 'PB?' flag,
    time since previous solve, rank.
    Keep a column called '#' holding solve.number - the app uses it to know
    which rows you ticked.

    Keep time columns as numbers in seconds (math.inf = DNF, None = blank) so
    sorting works; the app formats them (3 decimals, '+' on +2 solves in the
    Time column, 'DNF' for inf).
    """
    # >>> YOUR CODE HERE (extend the starter below)
    return pd.DataFrame(
        {
            "#": [s.number for s in solves],
            "Time": [s.seconds for s in solves],
            "ao5": rolling_average(solves, 5),
            "ao12": rolling_average(solves, 12),
            "Scramble": [s.scramble for s in solves],
            "Date": [s.date for s in solves],
            "Comment": [s.comment for s in solves],
        }
    )


def solve_details(solve: Solve, solves: list[Solve]) -> dict[str, object]:
    """Extra info shown when you click a solve (time, date and scramble are
    already shown by the app). Ideas: ao5/ao12 ending here, rank among all
    solves, percentile, was it a PB, time since previous solve, comment.
    Return {label: value}."""
    # >>> YOUR CODE HERE
    raise NotImplementedError("stats.solve_details")
