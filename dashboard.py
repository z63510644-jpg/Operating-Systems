"""
dashboard.py
------------
Builds output/dashboard.html: one HTML file, no dependencies, no server.

The page is a small program. It opens with an empty table, the user types a
process list (arrival and burst) and a Round Robin quantum, and the page
calculates FCFS, SJN and Round Robin in the browser and draws

    * the per process table: start, completion, turnaround, waiting, response
    * the averages of every algorithm
    * the comparison bar chart of average waiting and turnaround time
    * the Gantt chart of every algorithm

This file only writes the page: the CSS, the HTML, and three scripts that are
kept in their own files so they can be read on their own:

    scheduler.js  the three algorithms, the same rules as scheduler.py
    page.js       the input table, the checks and the drawing
    examples.py   the two sample workloads, loaded by the "Load example" buttons

Nothing is calculated here, so the page stays useful when the processes change.
The command line still prints and saves the same numbers from scheduler.py.
"""

import json
import pathlib

import examples

HERE = pathlib.Path(__file__).resolve().parent


def examples_json():
    """The two sample workloads, as the JavaScript on the page wants them."""
    data = {}
    for key, example in examples.EXAMPLES.items():
        data[key] = {
            "title": example["title"],
            "description": example["description"],
            "processes": [
                {"name": p.name, "arrival": p.arrival, "burst": p.burst}
                for p in example["processes"]
            ],
        }
    return json.dumps(data, indent=2)


CSS = """
:root { --ink:#1F2937; --muted:#6B7280; --line:#E5E7EB; --bg:#F4F6F9; --card:#FFFFFF; --accent:#3B6FB6; }
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--ink); font-size:15px; line-height:1.5;
       font-family:-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif; }
.wrap { width:min(1080px,94vw); margin:0 auto; }
header { background:linear-gradient(120deg,#1F2937 0%,#2C4A6E 100%); color:#FFF; padding:28px 0 24px; }
header h1 { margin:0 0 6px; font-size:26px; }
header .sub { margin:0; color:#C7D2E0; max-width:820px; }
main { padding:10px 0 30px; }
h2 { font-size:20px; margin:0 0 4px; }
h3 { margin:18px 0 10px; font-size:15px; }
.desc { color:var(--muted); margin:6px 0 14px; max-width:820px; }
.card { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:18px 20px;
        margin-top:14px; box-shadow:0 1px 2px rgba(16,24,40,0.04); }
.card.warning { border-color:#F2C1BC; background:#FEF4F3; }
.card.warning h2 { color:#9B2C22; }
.card.warning ul { margin:0 0 10px; padding-left:22px; }
.card.warning li { margin:3px 0; }
.card.empty { border-style:dashed; background:#FBFCFE; }
header .meta { margin:10px 0 0; color:#9FB0C4; font-size:12.5px; }
.controls { display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin:0 0 14px; }
.controls .field { display:flex; align-items:center; gap:8px; font-size:13px; color:var(--muted);
                   background:#F7F9FC; border:1px solid var(--line); border-radius:8px; padding:6px 10px; }
.controls .field input { width:64px; font:inherit; font-size:14px; color:var(--ink); text-align:center;
                         border:1px solid var(--line); border-radius:6px; padding:4px 6px; background:#FFF; }
.controls .spacer { flex:1 1 auto; }
button { font:inherit; font-size:14px; cursor:pointer; border-radius:8px; padding:7px 13px;
         border:1px solid var(--line); background:#FFF; color:var(--ink); }
button:hover { border-color:#C7D2E0; background:#F7F9FC; }
button.primary { background:var(--accent); border-color:var(--accent); color:#FFF; font-weight:600; }
button.primary:hover { background:#2F5E9E; border-color:#2F5E9E; }
table { width:100%; border-collapse:collapse; font-size:13px; font-variant-numeric:tabular-nums; }
th, td { padding:6px 7px; text-align:right; border-bottom:1px solid var(--line); }
th:first-child, td:first-child { text-align:left; }
thead th { color:var(--muted); font-weight:600; font-size:12px; text-transform:uppercase; letter-spacing:0.3px; }
tfoot td { font-weight:700; border-bottom:none; }
.tablewrap { overflow-x:auto; }
table.input { font-size:14px; }
table.input td { padding:4px 6px; }
table.input th { text-align:left; }
table.input th:nth-child(1) { width:34px; }
table.input th:nth-child(2) { width:34%; }
table.input th:nth-child(3) { width:22%; }
table.input th:nth-child(4) { width:22%; }
table.input th:nth-child(5) { width:44px; }
table.input td.idx { color:var(--muted); font-size:13px; }
table.input input { width:100%; font:inherit; font-size:14px; color:var(--ink); border:1px solid var(--line);
                    border-radius:6px; padding:6px 8px; background:#FFF; font-variant-numeric:tabular-nums; }
table.input input:focus { outline:2px solid #BBD0EA; border-color:var(--accent); }
table.input button.remove { border:none; background:none; color:var(--muted); font-size:18px; line-height:1;
                            padding:2px 8px; border-radius:6px; }
table.input button.remove:hover { background:#FEF4F3; color:#9B2C22; }
.chartwrap { overflow-x:auto; }
.chart { width:100%; min-width:520px; height:auto; display:block; }
.grid { stroke:#E9EDF2; stroke-width:1; }
.axis { stroke:#C9D1DA; stroke-width:1; }
.tick { fill:#6B7280; font-size:12px; }
.value { fill:#374151; font-size:12px; font-weight:600; }
.grow { display:grid; grid-template-columns:150px 1fr; align-items:center; gap:10px; margin-bottom:8px; }
.glabel { font-size:13px; color:var(--muted); text-align:right; }
.track { position:relative; height:34px; background:#F8FAFC; border-radius:6px; }
.seg { position:absolute; top:0; height:34px; border-radius:4px; color:#FFF; font-size:12px; font-weight:600;
       display:flex; align-items:center; justify-content:center; overflow:hidden; border:1px solid #FFF; }
.seg.idle { background:repeating-linear-gradient(45deg,#E8E8E8,#E8E8E8 6px,#F5F5F5 6px,#F5F5F5 12px); color:#8A8A8A; }
.ticks { position:relative; height:18px; }
.tickmark { position:absolute; font-size:11px; color:var(--muted); transform:translateX(-50%); }
.axisline { border-top:1px solid var(--line); margin-top:2px; }
::placeholder { color:#BFC7D2; }
@media (max-width: 620px) {
  .grow { grid-template-columns:46px 1fr; gap:6px; }
  .glabel { font-size:11px; }
  .card { padding:16px 14px; }
}
footer { padding:16px 0 36px; color:var(--muted); font-size:12.5px; }
"""

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CPU Scheduling Simulator</title>
<style>__CSS__</style>
</head>
<body>
<header><div class="wrap">
<h1>CPU Scheduling Simulator</h1>
<p class="sub">FCFS, SJN and Round Robin on your own processes, compared by waiting time and turnaround time.
Type the processes below and everything is calculated in this page.</p>
<p class="meta">Operating Systems course project &middot; project 2: process scheduling</p>
</div></header>

<main class="wrap">
<section class="card">
<h2>Your processes</h2>
<p class="desc">Arrival and burst are whole numbers of time units, and a burst must be at least 1.
Press <strong>Load example A</strong> to fill the table with a sample workload, then change any number you like.</p>
<div class="controls">
<label class="field">Round Robin quantum <input id="quantum" type="text" inputmode="numeric" value="3"></label>
<span class="spacer"></span>
<button id="fill-A" type="button">Load example A</button>
<button id="fill-B" type="button">Load example B</button>
<button id="add" type="button">Add process</button>
<button id="clear" type="button">Clear all</button>
<button id="calculate" type="button" class="primary">Calculate</button>
</div>
<div class="tablewrap">
<table class="input">
<thead><tr><th>#</th><th>Process</th><th>Arrival</th><th>Burst</th><th></th></tr></thead>
<tbody id="rows"></tbody>
</table>
</div>
</section>

<div id="messages"></div>
<section id="results"></section>
</main>

<footer class="wrap">Every number on this page is calculated in your browser from the processes you type.
<code>python main.py</code> prints the same numbers and writes the CSV files.</footer>

<script>
/* The two sample workloads, taken from examples.py. */
const EXAMPLES = __EXAMPLES__;

/* The three algorithms, the same rules as scheduler.py. */
__SCHEDULER_JS__

/* The input table, the checks and the drawing. */
__PAGE_JS__
</script>
</body>
</html>
"""


def read(name):
    return (HERE / name).read_text(encoding="utf-8")


def build_page():
    """The whole dashboard, as one string."""
    return (PAGE
            .replace("__CSS__", CSS)
            .replace("__EXAMPLES__", examples_json())
            .replace("__SCHEDULER_JS__", read("scheduler.js"))
            .replace("__PAGE_JS__", read("page.js")))


def write_dashboard(path):
    """Write the dashboard to path and return the path."""
    pathlib.Path(path).write_text(build_page(), encoding="utf-8")
    return path
