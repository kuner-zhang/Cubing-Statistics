# Cubing Statistics

Upload a csTimer export (`.txt`) and explore your solves: averages, a zoomable time graph, a histogram, a sortable solve list, per-solve details with a picture of the scramble, and **subset tabs**. Select any group of solves and open them in a new tab that has all the same stats and graphs.

Built in Python with [Streamlit](https://streamlit.io) and [Plotly](https://plotly.com/python/).

## Running it

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (mac/linux: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py
```

It opens in your browser at http://localhost:8501. It loads `sample_data/sample.txt` until you upload your own export (csTimer → Export → "Export to file"). **Save a `.py` file and the page reloads with your changes.**

## What's done and what's yours

| File | Status | What it is |
|---|---|---|
| `cubing_stats/parser.py` | ✅ done | Reads the csTimer JSON into `Session` and `Solve` objects |
| `cubing_stats/selection.py` | ✅ done | Turns `"1-32, 40, 45-50"` into solve numbers |
| `app.py` | ✅ done | Page layout, upload, session picker, tabs, selection, click handling |
| `cubing_stats/stats.py` | 🛠️ **you** | All the numbers (`average_of` + `rolling_average` already done) |
| `cubing_stats/charts.py` | 🛠️ **you** | Time graph and histogram (Plotly figures) |
| `cubing_stats/cube.py` | ✅ done | Applies a scramble and draws the cube net (3x3: face, wide, slice moves and rotations) |

Every place for your code is marked with:

```python
# >>> YOUR CODE HERE
raise NotImplementedError(...)
```

Find them all with `grep -rn "YOUR CODE HERE" cubing_stats` (or Ctrl+Shift+F in VS Code). Until you write a function, the app shows a grey 🛠️ **TODO** box where its output will go, so you can do them one at a time and watch each piece appear. If your code throws an error, the traceback shows up in the page instead of crashing the app.

### Your functions, and where they show up

| Function | Shows up as |
|---|---|
| `stats.summary(solves)` → `dict` | Row of metric tiles at the top of each tab, and again for the current selection |
| `stats.best_averages_table(solves)` → `DataFrame` | "Best averages" table (ao5, ao12, ao25, …) |
| `stats.average_of(solves)` → `float` | ✅ done: one WCA-trimmed average (DNF = `inf`) |
| `stats.rolling_average(solves, n)` → `list` | ✅ done: the aoN at every solve (ao5/ao12 table columns, and use it for graph lines) |
| `stats.best_average(solves, n)` → `(avg, start#)` | Helper for the best averages table |
| `stats.solves_table(solves)` → `DataFrame` | Sortable solve list (a basic version already works, so extend it) |
| `stats.solve_details(solve, solves)` → `dict` | Extra lines in the "Solve details" panel |
| `charts.time_graph(solves, averages, show_pb)` → `go.Figure` | Main graph. **Trace 0 must be the single solves with x = solve number** so clicking and selecting work |
| `charts.histogram(solves, bin_width)` → `go.Figure` | Histogram. Bucket width comes from the sidebar slider |
| `cube.draw_scramble(scramble)` → SVG string | ✅ done: cube net in "Solve details" |

A suggested order is `best_average` → `summary` → `best_averages_table` → `time_graph` → `histogram` → `solve_details`.

## The data you get

```python
from cubing_stats.parser import load_file
sessions = load_file("sample_data/sample.txt")
solves = sessions[0].solves        # list[Solve], oldest first
s = solves[0]
s.number      # 1  (1-based, in order of when you did it)
s.seconds     # 9.631  (+2 included; DNF -> math.inf)
s.final_ms    # 9631
s.raw_ms      # time without the +2
s.is_dnf, s.is_plus2
s.scramble, s.comment
s.date        # datetime, local time
s.display()   # "9.631" / "12.345+" / "DNF(10.419)"
```

You can play with it outside the app: `python -m cubing_stats.parser sample_data/sample.txt`.

## How selection and subset tabs work (already wired up)

You can select solves in three ways, and they're combined:
1. **Graph:** use the box or lasso tool (top-right of the graph), or click a point.
2. **Solve table:** tick the rows.
3. **Text box:** type `1-32, 40, 45-50`.

Then **"Open selection in new tab"** creates a tab running the same `render_view` on just those solves. They're renumbered 1…n by solve time, so your functions don't need to handle subsets specially. You can make subsets of subsets too. Clicking a single solve fills in the "Solve details" panel.

## Deploying (free)

Push to GitHub, then go to [share.streamlit.io](https://share.streamlit.io), pick this repo, and set the main file to `app.py`.
