"""
Charts - YOUR CODE GOES HERE.

Build Plotly figures (https://plotly.com/python/). Plotly gives you zoom
(drag a box), pan, double-click-to-reset and hover for free.

Search this file for  ">>> YOUR CODE HERE".
"""

from __future__ import annotations

import plotly.graph_objects as go

from .parser import Solve


def time_graph(solves: list[Solve], averages: list[int], show_pb: bool) -> go.Figure:
    """Solve number (x) vs time in seconds (y).

    averages: the aoN lines the user ticked in the sidebar, e.g. [5, 12, 100]
              -> use stats.rolling_average(solves, n) for each.
    show_pb:  whether to draw the PB-progression line.

    IMPORTANT (so clicking / box-selecting solves works):
      * The FIRST trace you add must be the individual solves, with
        x = solve.number. The app reads the x of selected points in trace 0.
      * Use mode="markers" or "lines+markers" for it (points must be clickable).
      * DNFs have seconds == inf - leave them out of trace 0 or plot them
        separately (e.g. as red x's at the top) in a LATER trace.

    Nice extras: fig.update_layout(dragmode="zoom") , rangeslider on the x axis
    (fig.update_xaxes(rangeslider_visible=True)), hovertemplate showing the date.
    """
    # >>> YOUR CODE HERE
    raise NotImplementedError("charts.time_graph")


def histogram(solves: list[Solve], bin_width: float) -> go.Figure:
    """Histogram of (non-DNF) solve times with buckets `bin_width` seconds wide.
    Hint: go.Histogram(x=..., xbins=dict(start=..., end=..., size=bin_width))."""
    # >>> YOUR CODE HERE
    raise NotImplementedError("charts.histogram")
