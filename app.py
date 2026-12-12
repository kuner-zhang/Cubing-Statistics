"""
Cubing Statistics - Streamlit app.

Run with:   streamlit run app.py

This file is the app "shell" (layout, upload, tabs, selection, clicks) and is
already working. The actual stats / graphs / cube drawing live in
cubing_stats/stats.py, charts.py and cube.py - that's where you write code.
Anything you haven't implemented yet shows up as a grey TODO box.
"""

from __future__ import annotations

import math
from pathlib import Path

import pandas as pd
import streamlit as st

from cubing_stats import charts, cube, stats
from cubing_stats.parser import Solve, parse_cstimer, renumber
from cubing_stats.selection import parse_selection

SAMPLE_FILE = Path(__file__).parent / "sample_data" / "sample.txt"

st.set_page_config(page_title="Cubing Statistics", layout="wide")


# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------
def todo(fn, *args, **kwargs):
    """Call one of your functions; if it isn't written yet, show a TODO box
    instead of crashing. Other errors are shown with their traceback."""
    try:
        return fn(*args, **kwargs)
    except NotImplementedError as e:
        st.info(f"TODO: implement `{e}` (cubing_stats/{str(e).split('.')[0]}.py)", icon="🛠️")
    except Exception as e:  # noqa: BLE001 - show your bugs in the page
        st.exception(e)
    return None


STRIPE = "background-color: rgba(128, 128, 128, 0.12)"  # alternate-row shade


def fmt_time(v):
    """seconds -> '9.631'; inf -> 'DNF'; None/NaN -> blank."""
    if v is None or pd.isna(v):
        return ""
    if v == math.inf:
        return "DNF"
    return f"{v:.3f}"


def styled_table(df, by_number):
    """Display formatting for the solve table. The underlying numbers stay
    numeric, so clicking a column header still sorts by value.
      * every other row shaded so adjacent rows are easy to tell apart
        (the shade belongs to the row, so it moves with it when you sort)
      * float columns: 3 decimals, inf -> 'DNF'
      * Time column: '+' after +2 solves
    """
    def row_style(row):
        pos = df.index.get_loc(row.name)
        return [STRIPE if pos % 2 else ""] * len(row)

    floats = list(df.select_dtypes("number").columns.drop("#", errors="ignore"))
    sty = df.style.apply(row_style, axis=1).format(fmt_time, subset=floats)
    if "Time" in df.columns:
        plus2 = [i for i, n in df["#"].items() if by_number[int(n)].is_plus2]
        if plus2:
            sty = sty.format(lambda v: fmt_time(v) + "+", subset=pd.IndexSlice[plus2, "Time"])
    return sty


def show_picture(pic):
    if pic is None:
        return
    if isinstance(pic, str):
        # st.image, not st.html: st.html's sanitiser strips out <svg> drawings
        st.image(pic)
    else:  # matplotlib figure
        st.pyplot(pic)


# ----------------------------------------------------------------------------
# sidebar: data + options
# ----------------------------------------------------------------------------
with st.sidebar:
    st.header("Data")
    upload = st.file_uploader("csTimer export (.txt)", type=["txt", "json"])
    if upload is not None:
        text, source = upload.getvalue().decode("utf-8"), upload.name
    elif SAMPLE_FILE.exists():
        text, source = SAMPLE_FILE.read_text(encoding="utf-8"), "sample"
        st.caption("Showing sample data - upload your own export above.")
    else:
        st.stop()

    try:
        sessions = parse_cstimer(text)
    except Exception as e:  # noqa: BLE001
        st.error(f"Couldn't read that file: {e}")
        st.stop()
    sessions = [s for s in sessions if s.solves]
    if not sessions:
        st.warning("No solves in that file.")
        st.stop()

    session = st.selectbox(
        "Session",
        sessions,
        format_func=lambda s: f"{s.name} ({len(s.solves)} solves)",
    )

    st.header("Graph")
    avg_lines = st.multiselect("Average lines", [5, 12, 25, 50, 100, 200, 500, 1000], default=[5, 12],
                               format_func=lambda n: f"ao{n}")
    show_pb = st.checkbox("PB progression line", value=True)

    st.header("Histogram")
    bin_width = st.select_slider("Bucket width (s)", [0.1, 0.25, 0.5, 1.0, 2.0, 5.0], value=0.5)


# Reset subset tabs whenever a different file/session is loaded.
data_id = (source, session.key, len(session.solves))
if st.session_state.get("data_id") != data_id:
    st.session_state.data_id = data_id
    st.session_state.subsets = []      # list of dicts: {"id", "name", "solves"}
    st.session_state.next_id = 1


# ----------------------------------------------------------------------------
# one analysis view (used for the full session AND every subset tab)
# ----------------------------------------------------------------------------
def render_view(solves: list[Solve], key: str):
    by_number = {s.number: s for s in solves}

    # --- headline numbers ---------------------------------------------------
    summ = todo(stats.summary, solves)
    if summ:
        cols = st.columns(min(len(summ), 8))
        for i, (label, value) in enumerate(summ.items()):
            cols[i % len(cols)].metric(label, value)

    left, right = st.columns([3, 2])

    # --- time graph (click a point = details, box/lasso = select) -----------
    picked_graph: list[int] = []
    with left:
        st.subheader("Times")
        fig = todo(charts.time_graph, solves, avg_lines, show_pb)
        if fig is not None:
            event = st.plotly_chart(fig, key=f"{key}_graph", on_select="rerun",
                                    selection_mode=("points", "box", "lasso"),
                                    width="stretch")
            points = event.selection.points if event else []
            picked_graph = sorted({int(p["x"]) for p in points if p.get("curve_number") == 0})
            st.caption("Drag to zoom · double-click to reset · click a solve for details · "
                       "use the box/lasso tool (top-right of the graph) to select solves")

    with right:
        st.subheader("Best averages")
        df = todo(stats.best_averages_table, solves)
        if df is not None:
            st.dataframe(df, hide_index=True, width="stretch")

        st.subheader("Histogram")
        hist = todo(charts.histogram, solves, bin_width)
        if hist is not None:
            st.plotly_chart(hist, key=f"{key}_hist", width="stretch")

    # --- solve list (sortable, tick rows to select) -------------------------
    st.subheader("Solves")
    st.caption("Click a column header to sort · tick rows to select them")
    picked_table: list[int] = []
    table = todo(stats.solves_table, solves)
    if table is not None:
        # newest solve at the top (averages were already worked out oldest-first)
        table = table.iloc[::-1].reset_index(drop=True)
        tevent = st.dataframe(styled_table(table, by_number), key=f"{key}_table", on_select="rerun",
                              selection_mode="multi-row", hide_index=True,
                              width="stretch", height=350)
        rows = tevent.selection.rows if tevent else []
        picked_table = [int(table["#"].iloc[r]) for r in rows]

    # --- selection -----------------------------------------------------------
    st.subheader("Selection")
    typed = st.text_input("Type solve numbers (e.g. `1-32, 40, 45-50`) - combined with whatever "
                          "you selected in the graph and table", key=f"{key}_typed")
    try:
        picked_typed = parse_selection(typed, len(solves)) if typed else []
    except ValueError:
        st.error("Couldn't understand that - use numbers, commas and dashes like 1-32, 40")
        picked_typed = []

    selected = sorted(set(picked_graph) | set(picked_table) | set(picked_typed))
    subset = [by_number[n] for n in selected if n in by_number]

    if subset:
        st.write(f"**{len(subset)} solves selected**")
        sub_summ = todo(stats.summary, subset)
        if sub_summ:
            cols = st.columns(min(len(sub_summ), 8))
            for i, (label, value) in enumerate(sub_summ.items()):
                cols[i % len(cols)].metric(label, value)

        c1, c2 = st.columns([3, 1])
        name = c1.text_input("New tab name", value=f"Subset {st.session_state.next_id}",
                             key=f"{key}_newname")
        if c2.button("Open selection in new tab", key=f"{key}_open", type="primary"):
            st.session_state.subsets.append(
                {"id": st.session_state.next_id, "name": name, "solves": renumber(subset)}
            )
            st.session_state.next_id += 1
            st.rerun()
    else:
        st.caption("Nothing selected yet.")

    # --- solve details -------------------------------------------------------
    st.subheader("Solve details")
    default = selected[0] if len(selected) == 1 else 1
    n = st.number_input("Solve #", 1, len(solves), value=default, key=f"{key}_detail_{default}")
    s = by_number[int(n)]
    d1, d2 = st.columns([2, 1])
    with d1:
        st.markdown(f"### {s.display()}")
        st.write(f"**Date:** {s.date:%A %d %B %Y, %H:%M:%S}")
        st.code(s.scramble, language=None)
        if s.comment:
            st.write(f"**Comment:** {s.comment}")
        extra = todo(stats.solve_details, s, solves)
        if extra:
            for label, value in extra.items():
                st.write(f"**{label}:** {value}")
    with d2:
        show_picture(todo(cube.draw_scramble, s.scramble))


# ----------------------------------------------------------------------------
# tabs: full session + one per subset
# ----------------------------------------------------------------------------
st.title("Cubing Statistics")

subsets = st.session_state.subsets
tabs = st.tabs([f"{session.name} (all {len(session.solves)})"]
               + [f"{sub['name']} ({len(sub['solves'])})" for sub in subsets])

with tabs[0]:
    render_view(session.solves, key="main")

for tab, sub in zip(tabs[1:], subsets):
    with tab:
        if st.button("Close this tab", key=f"close_{sub['id']}"):
            st.session_state.subsets = [x for x in subsets if x["id"] != sub["id"]]
            st.rerun()
        render_view(sub["solves"], key=f"sub{sub['id']}")
