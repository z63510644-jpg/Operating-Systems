"""
dashboard.py
------------
Builds output/dashboard.html: one HTML file, no server, no library, no image.

The page is a small program. It opens with an empty table, the user types the
processes (arrival and burst) and the Round Robin quantum, and the page
calculates FCFS, SJN and Round Robin in the browser and draws

    * the comparison of the three algorithms: a bar chart and a table of the
      average waiting and turnaround times
    * for each algorithm: its Gantt chart and the metrics of every process

This file only builds the page: the CSS, the HTML, and the script, which
repeats the three algorithms in JavaScript so the page can calculate without a
server. main.py still prints and saves the same numbers from scheduler.py.
"""

import json
import pathlib

import examples

CSS = """
:root { --ink:#1F2937; --muted:#6B7280; --line:#E5E7EB; --bg:#F4F6F9; --card:#FFF; --accent:#3B6FB6; }
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--ink); font-size:15px; line-height:1.5;
       font-family:-apple-system,"Segoe UI",Roboto,Arial,sans-serif; }
.wrap { width:min(1080px,94vw); margin:0 auto; }
header { background:linear-gradient(120deg,#1F2937 0%,#2C4A6E 100%); color:#FFF; padding:28px 0 24px; }
header h1 { margin:0 0 6px; font-size:26px; }
header .sub { margin:0; color:#C7D2E0; max-width:820px; }
header .meta { margin:10px 0 0; color:#9FB0C4; font-size:12.5px; }
main { padding:10px 0 30px; }
h2 { font-size:20px; margin:0 0 4px; }
h3 { margin:18px 0 10px; font-size:15px; }
.desc { color:var(--muted); margin:6px 0 14px; max-width:820px; }
.card { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:18px 20px;
        margin-top:14px; box-shadow:0 1px 2px rgba(16,24,40,.04); }
.card.warning { border-color:#F2C1BC; background:#FEF4F3; }
.card.warning h2 { color:#9B2C22; }
.card.warning ul { margin:0 0 10px; padding-left:22px; }
.card.empty { border-style:dashed; background:#FBFCFE; }
.controls { display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin:0 0 14px; }
.controls .field { display:flex; align-items:center; gap:8px; font-size:13px; color:var(--muted);
                   background:#F7F9FC; border:1px solid var(--line); border-radius:8px; padding:6px 10px; }
.controls .field input { width:64px; font:inherit; font-size:14px; color:var(--ink); text-align:center;
                         border:1px solid var(--line); border-radius:6px; padding:4px 6px; background:#FFF; }
.controls .spacer { flex:1 1 auto; }
button { font:inherit; font-size:14px; cursor:pointer; border-radius:8px; padding:7px 13px;
         border:1px solid var(--line); background:#FFF; color:var(--ink); }
button:hover { border-color:#C7D2E0; background:#F7F9FC; }
table { width:100%; border-collapse:collapse; font-size:13px; font-variant-numeric:tabular-nums; }
th, td { padding:6px 7px; text-align:right; border-bottom:1px solid var(--line); }
th:first-child, td:first-child { text-align:left; }
thead th { color:var(--muted); font-weight:600; font-size:12px; text-transform:uppercase; letter-spacing:.3px; }
tfoot td { font-weight:700; border-bottom:none; }
.tablewrap { overflow-x:auto; }
table.input { font-size:14px; }
table.input th { text-align:left; }
table.input th:nth-child(1) { width:34px; }
table.input th:nth-child(2) { width:34%; }
table.input th:nth-child(3), table.input th:nth-child(4) { width:22%; }
table.input th:nth-child(5) { width:44px; }
table.input td { padding:4px 6px; }
table.input td.idx { color:var(--muted); }
table.input input { width:100%; font:inherit; font-size:14px; color:var(--ink); border:1px solid var(--line);
                    border-radius:6px; padding:6px 8px; background:#FFF; font-variant-numeric:tabular-nums; }
table.input input:focus { outline:2px solid #BBD0EA; border-color:var(--accent); }
table.input button.remove { border:none; background:none; color:var(--muted); font-size:18px; line-height:1;
                            padding:2px 8px; border-radius:6px; }
table.input button.remove:hover { background:#FEF4F3; color:#9B2C22; }
.grow { display:grid; grid-template-columns:150px 1fr; align-items:center; gap:10px; margin-bottom:8px; }
.grow.value { grid-template-columns:150px 1fr 58px; }
.glabel { font-size:13px; color:var(--muted); text-align:right; }
.bval { font-size:12.5px; font-variant-numeric:tabular-nums; }
.track { position:relative; height:34px; background:#F8FAFC; border-radius:6px; }
.seg { position:absolute; top:0; height:34px; border-radius:4px; color:#FFF; font-size:12px; font-weight:600;
       display:flex; align-items:center; justify-content:center; overflow:hidden; border:1px solid #FFF; }
.seg.idle { background:repeating-linear-gradient(45deg,#E8E8E8,#E8E8E8 6px,#F5F5F5 6px,#F5F5F5 12px); color:#8A8A8A; }
.ticks { position:relative; height:18px; }
.tickmark { position:absolute; font-size:11px; color:var(--muted); transform:translateX(-50%); }
.axisline { border-top:1px solid var(--line); margin-top:2px; }
::placeholder { color:#BFC7D2; }
@media (max-width:620px) {
  table { font-size:11.5px; }
  th, td { padding:5px 4px; }
  .grow { grid-template-columns:70px 1fr; gap:6px; }
  .grow.value { grid-template-columns:70px 1fr 48px; }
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
<p class="sub">FCFS, SJN and Round Robin on your own processes, compared by waiting time and
turnaround time. Type the processes below and everything is calculated in this page.</p>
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
<code>python main.py</code> prints the same numbers in the terminal.</footer>

<script>
/* The two example workloads, taken from examples.py. */
const EXAMPLES = __EXAMPLES__;
const DEFAULT_QUANTUM = 3;

/* ============ the three algorithms, the same rules as scheduler.py ============ */

/* The processes by arrival time. The sort is stable, so processes that arrive
   together keep the order they were typed in. */
const byArrival = (ps) => ps.map((p, i) => ({ p, i }))
  .sort((a, b) => a.p.arrival - b.p.arrival || a.i - b.i)
  .map((x) => x.p);

/* The metrics of one process. start is when it first got the CPU. */
const metrics = (p, start, completion) => {
  const turnaround = completion - p.arrival;
  return { name: p.name, arrival: p.arrival, burst: p.burst, start,
           completion, turnaround, waiting: turnaround - p.burst };
};

/* A result, with its rows back in the order the processes were typed. */
const makeResult = (algorithm, ps, rows, timeline, quantum = null) => {
  const rank = new Map(ps.map((p, i) => [p.name, i]));
  rows.sort((a, b) => rank.get(a.name) - rank.get(b.name));
  return { algorithm, quantum, rows, timeline };
};

const label = (r) => (r.quantum ? `${r.algorithm} (q=${r.quantum})` : r.algorithm);
const average = (r, metric) => r.rows.reduce((sum, row) => sum + row[metric], 0) / r.rows.length;

/* First Come First Serve: run in order of arrival, each one to the end. */
function fcfs(ps) {
  const rows = [], timeline = [];
  let time = 0;
  for (const p of byArrival(ps)) {
    if (time < p.arrival) {                        // nothing to run yet
      timeline.push({ name: null, start: time, end: p.arrival });
      time = p.arrival;
    }
    rows.push(metrics(p, time, time + p.burst));
    timeline.push({ name: p.name, start: time, end: time + p.burst });
    time += p.burst;
  }
  return makeResult("FCFS", ps, rows, timeline);
}

/* Shortest Job Next: always run the ready process with the smallest burst. */
function sjn(ps) {
  const pending = byArrival(ps), rows = [], timeline = [];
  let time = 0;
  while (pending.length) {
    const ready = pending.filter((p) => p.arrival <= time);
    if (!ready.length) {                           // wait for the next arrival
      timeline.push({ name: null, start: time, end: pending[0].arrival });
      time = pending[0].arrival;
      continue;
    }
    // the shortest burst wins; a tie goes to the earlier arrival
    const p = ready.reduce((a, b) => (b.burst < a.burst ? b : a));
    pending.splice(pending.indexOf(p), 1);
    rows.push(metrics(p, time, time + p.burst));
    timeline.push({ name: p.name, start: time, end: time + p.burst });
    time += p.burst;
  }
  return makeResult("SJN", ps, rows, timeline);
}

/* Round Robin: one quantum each, then back to the end of the queue. */
function roundRobin(ps, quantum) {
  const order = byArrival(ps);
  const left = new Map(ps.map((p) => [p.name, p.burst]));
  const first = new Map(), rows = [], timeline = [], queue = [];
  let time = 0, i = 0;                             // i: the next process not yet arrived

  while (i < order.length && order[i].arrival <= time) queue.push(order[i++]);

  while (queue.length || i < order.length) {
    if (!queue.length) {                           // ready queue empty: jump to the next arrival
      timeline.push({ name: null, start: time, end: order[i].arrival });
      time = order[i].arrival;
      while (i < order.length && order[i].arrival <= time) queue.push(order[i++]);
    }
    const p = queue.shift();
    if (!first.has(p.name)) first.set(p.name, time);

    const run = Math.min(quantum, left.get(p.name));
    timeline.push({ name: p.name, start: time, end: time + run });
    time += run;
    left.set(p.name, left.get(p.name) - run);

    // a process that arrives during this slice joins the queue first
    while (i < order.length && order[i].arrival <= time) queue.push(order[i++]);

    if (left.get(p.name) > 0) queue.push(p);        // not finished: back of the queue
    else rows.push(metrics(p, first.get(p.name), time));
  }
  return makeResult("RR", ps, rows, timeline, quantum);
}

/* The three algorithms on the same processes. */
const compare = (ps, quantum) => [fcfs(ps), sjn(ps), roundRobin(ps, quantum)];

/* ============ the page: the table, the checks and the drawing ============ */

const COLOURS = ["#3B6FB6", "#E08A3C", "#4E9E5A", "#C0504D", "#8064A2", "#8C6D4F", "#D46A9F"];
const WAITING = "#3B6FB6";
const TURNAROUND = "#E08A3C";
const rowsBody = document.getElementById("rows");
const quantumInput = document.getElementById("quantum");
const messages = document.getElementById("messages");
const results = document.getElementById("results");

const esc = (text) => String(text).replace(/&/g, "&amp;").replace(/</g, "&lt;")
  .replace(/>/g, "&gt;").replace(/"/g, "&quot;");

function addRow(values = {}) {
  const tr = document.createElement("tr");
  tr.innerHTML = '<td class="idx"></td>' +
    '<td><input class="name" type="text" placeholder="P1"></td>' +
    '<td><input class="arrival" type="text" inputmode="numeric" placeholder="0"></td>' +
    '<td><input class="burst" type="text" inputmode="numeric" placeholder="5"></td>' +
    '<td><button class="remove" type="button" title="Remove this process">&times;</button></td>';
  tr.querySelector(".name").value = values.name || "";
  tr.querySelector(".arrival").value = values.arrival === undefined ? "" : values.arrival;
  tr.querySelector(".burst").value = values.burst === undefined ? "" : values.burst;
  rowsBody.appendChild(tr);
  renumber();
}

const renumber = () => Array.from(rowsBody.querySelectorAll("tr")).forEach((tr, i) => {
  tr.querySelector(".idx").textContent = i + 1;
  tr.querySelector(".name").placeholder = "P" + (i + 1);
});

/* One press fills the table with an example, and it stays editable. */
function fillExample(key) {
  rowsBody.innerHTML = "";
  EXAMPLES[key].processes.forEach(addRow);
  quantumInput.value = DEFAULT_QUANTUM;
  render();
}

/* A whole number, or an error that says what is wrong. */
function wholeNumber(what, text, errors) {
  if (text === "") { errors.push(`${what} is empty.`); return null; }
  if (/^-\d+$/.test(text)) { errors.push(`${what} cannot be negative.`); return null; }
  if (!/^\d+$/.test(text)) { errors.push(`${what} "${text}" is not a whole number.`); return null; }
  return Number(text);
}

/* What the user typed, as a process list, plus everything wrong with it. */
function readWorkload() {
  const processes = [], errors = [], names = new Set();
  let used = 0;

  Array.from(rowsBody.querySelectorAll("tr")).forEach((tr, i) => {
    const name = tr.querySelector(".name").value.trim() || "P" + (i + 1);
    const arrivalText = tr.querySelector(".arrival").value.trim();
    const burstText = tr.querySelector(".burst").value.trim();
    if (arrivalText === "" && burstText === "") return;     // this row is not used

    used++;
    if (names.has(name)) errors.push(`Two processes are both called "${name}".`);
    names.add(name);

    const arrival = wholeNumber(name + ": arrival time", arrivalText, errors);
    const burst = wholeNumber(name + ": burst time", burstText, errors);
    if (burst === 0) errors.push(name + ": burst time must be at least 1.");
    if (arrival !== null && burst !== null && burst > 0) {
      processes.push({ name, arrival, burst });
    }
  });

  let quantum = DEFAULT_QUANTUM;
  const text = quantumInput.value.trim();
  if (!/^\d+$/.test(text) || Number(text) < 1) {
    errors.push("The Round Robin quantum must be a whole number of at least 1.");
  } else {
    quantum = Number(text);
  }

  return { processes, quantum, errors, empty: used === 0 };
}

/* The comparison chart: one bar per average, as wide as its share of the largest. */
function comparisonChart(runs) {
  const biggest = Math.max(1, ...runs.flatMap((r) => [average(r, "waiting"), average(r, "turnaround")]));
  const rows = runs.flatMap((r) => [["waiting", WAITING], ["turnaround", TURNAROUND]].map(([metric, colour]) => {
    const value = average(r, metric);
    return `<div class="grow value"><div class="glabel">${esc(label(r))} &middot; ${metric}</div>
<div class="track"><div class="seg" style="left:0;width:${(100 * value) / biggest}%;background:${colour}"></div></div>
<div class="bval">${value.toFixed(2)}</div></div>`;
  })).join("");
  return `<div class="chart">${rows}</div>`;
}

/* The Gantt chart: one block per CPU slice, one mark per time unit. */
function gantt(r, colours) {
  const span = r.timeline.length ? r.timeline[r.timeline.length - 1].end : 1;
  const blocks = r.timeline.map((b) => {
    const left = (100 * b.start) / span, width = (100 * (b.end - b.start)) / span;
    const style = `left:${left}%;width:${width}%`;
    if (b.name === null) return `<div class="seg idle" style="${style}">idle</div>`;
    const title = `${esc(b.name)}: ${b.start} to ${b.end}`;
    return `<div class="seg" style="${style};background:${colours.get(b.name)}" title="${title}">` +
           `${width > 4 ? esc(b.name) : ""}</div>`;
  }).join("");

  const every = Math.max(1, Math.ceil(span / 18));          // keep the marks apart
  let ticks = "";
  for (let t = 0; t <= span; t += every) {
    ticks += `<div class="tickmark" style="left:${(100 * t) / span}%">${t}</div>`;
  }

  return `<div class="grow"><div class="glabel">time</div><div class="track">${blocks}</div></div>` +
         `<div class="grow"><div class="glabel"></div><div class="ticks axisline">${ticks}</div></div>`;
}

function metricsTable(r) {
  const rows = r.rows.map((x) => `<tr><td>${esc(x.name)}</td><td>${x.arrival}</td>` +
    `<td>${x.burst}</td><td>${x.start}</td><td>${x.completion}</td>` +
    `<td>${x.turnaround}</td><td>${x.waiting}</td></tr>`).join("");
  const foot = `<tr><td>average</td><td></td><td></td><td></td><td></td>` +
    `<td>${average(r, "turnaround").toFixed(2)}</td><td>${average(r, "waiting").toFixed(2)}</td></tr>`;
  return `<div class="tablewrap"><table>
<thead><tr><th>Process</th><th>Arrival</th><th>Burst</th><th>Start</th><th>Completion</th>
<th>Turnaround</th><th>Waiting</th></tr></thead>
<tbody>${rows}</tbody><tfoot>${foot}</tfoot></table></div>`;
}

/* The comparison the project asks for: waiting time and turnaround time. */
function comparisonCard(runs) {
  return `<div class="card"><h2>Comparison of the three algorithms</h2>
<p class="desc">The same processes, scheduled three ways, compared by waiting time and turnaround time.</p>
${comparisonChart(runs)}</div>`;
}

function algorithmCard(r, colours) {
  return `<div class="card"><h2>${esc(label(r))} &middot; Gantt chart</h2>${gantt(r, colours)}
<h3>Process metrics</h3>${metricsTable(r)}</div>`;
}

function render() {
  const workload = readWorkload();
  messages.innerHTML = workload.errors.length
    ? `<div class="card warning"><h2>These need fixing</h2><ul>` +
      workload.errors.map((e) => `<li>${esc(e)}</li>`).join("") +
      `</ul><p class="desc">Nothing is drawn until the input makes sense.</p></div>`
    : "";

  if (workload.empty) {
    results.innerHTML = `<div class="card empty"><h2>Nothing to schedule yet</h2>
<p>Type an arrival time and a burst time for each process above, or press <strong>Load example A</strong>
to fill in a sample workload. Everything is calculated here in the page, so you can change any number
and the results follow.</p></div>`;
    return;
  }
  if (workload.errors.length) { results.innerHTML = ""; return; }

  const runs = compare(workload.processes, workload.quantum);
  const colours = new Map(workload.processes.map((p, i) => [p.name, COLOURS[i % COLOURS.length]]));
  results.innerHTML = comparisonCard(runs) + runs.map((r) => algorithmCard(r, colours)).join("");
}

/* Wait for a pause in the typing, then draw again. */
let pending = 0;
const scheduleRender = () => {
  window.clearTimeout(pending);
  pending = window.setTimeout(render, 150);
};

document.getElementById("add").addEventListener("click", () => { addRow(); render(); });
document.getElementById("clear").addEventListener("click", () => {
  rowsBody.innerHTML = "";
  addRow(); addRow(); addRow();
  quantumInput.value = DEFAULT_QUANTUM;
  render();
});
document.getElementById("fill-A").addEventListener("click", () => fillExample("A"));
document.getElementById("fill-B").addEventListener("click", () => fillExample("B"));
rowsBody.addEventListener("input", scheduleRender);
rowsBody.addEventListener("click", (event) => {
  if (event.target.classList.contains("remove")) {
    event.target.closest("tr").remove();
    renumber();
    render();
  }
});
quantumInput.addEventListener("input", scheduleRender);

/* The page opens empty: three blank rows. */
addRow(); addRow(); addRow();
render();
</script>
</body>
</html>
"""


def examples_json():
    """The two example workloads, as the script on the page wants them."""
    return json.dumps({key: {"title": example["title"],
                             "processes": [{"name": n, "arrival": a, "burst": b}
                                           for n, a, b in example["processes"]]}
                       for key, example in examples.EXAMPLES.items()}, indent=2)


def build():
    """The whole dashboard, as one string."""
    return PAGE.replace("__CSS__", CSS).replace("__EXAMPLES__", examples_json())


def write(path):
    """Write the dashboard to path and return the path."""
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(path).write_text(build(), encoding="utf-8")
    return path
