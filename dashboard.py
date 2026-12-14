"""
dashboard.py
------------
Builds output/dashboard.html: one HTML file, no server, no library, no image.

The page is a small program. It opens with an empty table, the user types the
processes (arrival, burst and priority) and the Round Robin quantum, and the
page calculates the five algorithms in the browser and draws

    * the five algorithms as a strip, each with its average waiting time
    * the comparison of the five: bars and a table of the average waiting and
      turnaround times
    * for each algorithm: its Gantt chart, drawn from the timeline it just
      computed, on one shared time axis
    * the metrics of the selected algorithm, process by process

This file only builds the page: the CSS, the HTML, and the script, which
repeats the five algorithms in JavaScript so the page can calculate without a
server. main.py still prints and saves the same numbers from scheduler.py.
"""

import json
import pathlib

import examples

CSS = """
:root {
  --ink:#0b0b12; --ink2:#5f6270; --line:rgba(15,23,42,.08);
  --glass-line:rgba(255,255,255,.72);
  --shadow:0 26px 60px -30px rgba(20,32,66,.42), 0 2px 10px rgba(20,32,66,.05);
  --p1:#0a84ff; --p2:#12b981; --p3:#6d5efc; --p4:#f59e0b; --p5:#ff3b6b; --p6:#0891b2;
  --p7:#a855f7; --p8:#e11d48;
  --red:#d9202b;
}
* { box-sizing:border-box; }
body {
  margin:0; color:var(--ink); font-size:14px; line-height:1.5;
  font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI",Roboto,Inter,Arial,sans-serif;
  -webkit-font-smoothing:antialiased;
  background:
    radial-gradient(780px 620px at 4% 2%, #b7d3ff 0%, rgba(183,211,255,0) 62%),
    radial-gradient(720px 560px at 99% 3%, #ffc6dd 0%, rgba(255,198,221,0) 60%),
    radial-gradient(900px 640px at 44% 44%, #c8b8ff 0%, rgba(200,184,255,0) 62%),
    radial-gradient(760px 600px at 96% 62%, #ffd9a8 0%, rgba(255,217,168,0) 60%),
    radial-gradient(820px 620px at 12% 78%, #a9ecd2 0%, rgba(169,236,210,0) 62%),
    linear-gradient(180deg,#f7fafe 0%,#eef3fb 48%,#e9eef8 100%);
  background-repeat:no-repeat;
  min-height:100vh;
}
[data-a="FCFS"] { --acc:var(--p1); }
[data-a="SJN"] { --acc:var(--p2); }
[data-a="SRTN"] { --acc:var(--p3); }
[data-a="Priority"] { --acc:var(--p4); }
[data-a="RR"] { --acc:var(--p5); }
.shell { max-width:1340px; margin:0 auto; padding:26px 30px 30px; }
.top { display:flex; justify-content:space-between; align-items:flex-start; gap:24px; }
.eyebrow { font-size:11px; letter-spacing:.16em; text-transform:uppercase; font-weight:600; color:var(--ink2); }
h1 { margin:7px 0 0; font-size:33px; line-height:1.05; letter-spacing:-.035em; font-weight:600; }
.sub { margin:8px 0 0; font-size:13.5px; line-height:1.45; max-width:620px; color:var(--ink2); }
.live {
  display:flex; align-items:center; gap:8px; font-size:11.5px; font-weight:600; padding:7px 13px;
  border-radius:999px; white-space:nowrap; color:#3d3d47;
  background:linear-gradient(160deg,rgba(255,255,255,.85),rgba(255,255,255,.6));
  border:1px solid rgba(255,255,255,.8); backdrop-filter:blur(18px) saturate(170%);
  -webkit-backdrop-filter:blur(18px) saturate(170%);
  box-shadow:0 10px 24px -16px rgba(20,32,66,.5), inset 0 1px 0 #fff;
}
.live .pulse { width:7px; height:7px; border-radius:50%; background:#2fd06a; box-shadow:0 0 0 3px rgba(47,208,106,.16); }

/* the five algorithms, always visible */
.algos {
  display:grid; grid-template-columns:repeat(5,1fr); gap:4px; margin:20px 0 16px;
  padding:6px; border-radius:24px;
  background:linear-gradient(160deg,rgba(255,255,255,.44),rgba(255,255,255,.24));
  border:1px solid rgba(255,255,255,.6); backdrop-filter:blur(26px) saturate(185%);
  -webkit-backdrop-filter:blur(22px) saturate(170%);
  box-shadow:0 18px 40px -30px rgba(20,32,66,.5), inset 0 1px 0 rgba(255,255,255,.9);
}
.algo {
  display:flex; flex-direction:column; gap:5px; align-items:flex-start; padding:11px 13px 12px;
  border-radius:19px; font:inherit; color:inherit; text-align:left; cursor:pointer;
  background:transparent; border:0;
  transition:background .22s ease, box-shadow .28s ease, transform .22s cubic-bezier(.22,1,.36,1);
}
.algo:hover { background:rgba(255,255,255,.55); transform:translateY(-1px); }
.algo .nm { display:flex; align-items:center; gap:7px; font-size:12px; font-weight:600; }
.algo .dot { width:8px; height:8px; border-radius:50%; background:var(--acc); flex:0 0 auto;
             box-shadow:0 0 0 3px color-mix(in srgb, var(--acc) 14%, transparent); }
.algo .val { font-size:23px; font-weight:600; line-height:1; letter-spacing:-.02em;
             font-variant-numeric:tabular-nums; transition:color .2s ease; }
.algo .unit { font-size:9.5px; letter-spacing:.1em; text-transform:uppercase; color:var(--ink2); font-weight:600; }
.algo.is-on {
  background:linear-gradient(165deg,rgba(255,255,255,.96),rgba(255,255,255,.78));
  box-shadow:0 14px 28px -18px rgba(20,32,66,.55), inset 0 1px 0 #fff;
}
.algo.is-best .val { color:var(--acc); }
.algo:focus-visible { outline:2px solid var(--acc); outline-offset:2px; }

.grid { display:grid; grid-template-columns:470px 1fr; gap:16px; align-items:start; }
.grid.is-empty { grid-template-columns:minmax(0,1fr); }
.grid.is-empty #processes { max-width:900px; margin:0 auto; }
.wide { grid-column:1/-1; }
.card {
  border-radius:26px; padding:19px 21px 20px;
  background:linear-gradient(158deg,rgba(255,255,255,.58),rgba(255,255,255,.30));
  border:1px solid rgba(255,255,255,.66);
  backdrop-filter:blur(30px) saturate(185%);
  -webkit-backdrop-filter:blur(30px) saturate(185%);
  box-shadow:0 30px 64px -34px rgba(20,32,66,.5), 0 2px 10px rgba(20,32,66,.05),
             inset 0 1px 0 rgba(255,255,255,.95);
}
.card h2 { margin:0; font-size:16px; font-weight:600; letter-spacing:-.01em; }
.hint { margin:6px 0 14px; font-size:11.8px; line-height:1.5; color:var(--ink2); max-width:660px; }

/* the input table */
.tbl { width:100%; border-collapse:collapse; font-size:12.5px; font-variant-numeric:tabular-nums; }
.tbl.input { max-width:760px; }
.tbl th { font-size:9.5px; letter-spacing:.1em; text-transform:uppercase; font-weight:600;
          text-align:right; padding:0 7px 8px; color:var(--ink2); }
.tbl td { text-align:right; padding:4px 7px; border-top:1px solid var(--line); }
.tbl th:first-child, .tbl td:first-child { text-align:left; }
.tbl input { width:100%; font:inherit; font-size:12.5px; text-align:center; padding:5px 4px;
             border-radius:9px; border:1px solid rgba(15,23,42,.09); background:rgba(255,255,255,.72);
             color:inherit; font-variant-numeric:tabular-nums;
             transition:border-color .15s, background .15s, box-shadow .15s; }
.tbl input:hover { background:#fff; }
.tbl input:focus { outline:none; border-color:#8fbdf5; background:#fff; box-shadow:0 0 0 3px rgba(10,132,255,.13); }
.tbl input.name { text-align:left; font-weight:600; }
.tbl button.remove { border:0; background:transparent; color:#b6b6c2; font-size:16px; line-height:1;
                     padding:2px 6px; border-radius:8px; cursor:pointer; transition:background .15s, color .15s; }
.tbl button.remove:hover { background:rgba(217,32,43,.09); color:var(--red); }
.cardhead { display:flex; justify-content:space-between; align-items:center; gap:12px; }
.headtools { display:flex; align-items:center; gap:9px; flex-wrap:wrap; justify-content:flex-end; }
.ctrls { display:flex; align-items:center; gap:7px; margin-top:15px; flex-wrap:wrap; }
.btn { font:inherit; font-size:11px; font-weight:600; padding:6px 11px; border-radius:999px;
       cursor:pointer; color:inherit; border:1px solid rgba(255,255,255,.9);
       background:linear-gradient(165deg,rgba(255,255,255,.95),rgba(255,255,255,.72));
       box-shadow:0 8px 18px -14px rgba(20,32,66,.6), inset 0 1px 0 #fff;
       transition:transform .12s cubic-bezier(.22,1,.36,1), box-shadow .2s, border-color .2s; }
.btn:hover { transform:translateY(-1px); box-shadow:0 12px 22px -14px rgba(20,32,66,.65), inset 0 1px 0 #fff; }
.btn:active { transform:translateY(0) scale(.985); }
.btn.ghost { color:var(--ink2); background:transparent; border-color:transparent; box-shadow:none; }
.btn.ghost:hover { background:rgba(255,255,255,.6); }
.q { font-size:11.5px; color:var(--ink2); display:flex; align-items:center; gap:6px; white-space:nowrap; }
.q input { width:52px; font:inherit; font-size:12px; text-align:center; padding:5px 4px; border-radius:9px;
           border:1px solid rgba(15,23,42,.09); background:rgba(255,255,255,.72); color:var(--ink);
           font-variant-numeric:tabular-nums; transition:border-color .15s, box-shadow .15s, background .15s; }
.q input:focus { outline:none; border-color:#8fbdf5; background:#fff; box-shadow:0 0 0 3px rgba(10,132,255,.13); }

/* comparison */
.chart { display:flex; flex-direction:column; gap:2px; }
.crow { display:grid; grid-template-columns:104px 1fr 92px; gap:14px; align-items:center; padding:6px 0; }
.cn { font-size:12px; font-weight:600; }
.cb { display:flex; flex-direction:column; gap:5px; }
.cb i { display:block; height:9px; border-radius:99px; width:0; }
.cb i.bw { background:linear-gradient(90deg, color-mix(in srgb,var(--acc) 78%, #fff), var(--acc));
           box-shadow:0 4px 12px -6px color-mix(in srgb,var(--acc) 70%, transparent); }
.cb i.bt { background:linear-gradient(90deg, color-mix(in srgb,var(--acc) 24%, #fff),
           color-mix(in srgb,var(--acc) 48%, #fff)); }
.cv { text-align:right; font-size:12px; font-variant-numeric:tabular-nums; font-weight:600; }
.cv em { display:block; font-style:normal; font-weight:500; color:var(--ink2); }
.legend { display:flex; align-items:center; gap:7px; margin-top:12px; font-size:10px;
          letter-spacing:.06em; text-transform:uppercase; color:var(--ink2); font-weight:600; }
.legend .k { width:14px; height:8px; border-radius:99px; display:inline-block; margin-left:10px; }
.legend .k:first-child { margin-left:0; }
.legend .k.bw { background:linear-gradient(90deg,#9fc4f5,var(--p1)); }
.legend .k.bt { background:linear-gradient(90deg,#dbe8fa,#b9d3f6); }
.takeaway { margin:14px 0 0; font-size:11.8px; line-height:1.5; color:var(--ink2); }
.takeaway b { font-weight:600; color:var(--ink); }
/* one card per algorithm: its own numbers, its own Gantt, its own table */
#cards { display:grid; gap:16px; }
.acard-head { display:flex; justify-content:space-between; align-items:flex-start; gap:14px; flex-wrap:wrap; }
.acard-head h2 { display:flex; align-items:center; gap:9px; }
.acard-head .dot { width:8px; height:8px; border-radius:99px; background:var(--acc);
                   box-shadow:0 0 0 3px color-mix(in srgb,var(--acc) 17%, transparent); }
.badge { font-size:9px; letter-spacing:.09em; text-transform:uppercase; font-weight:700;
         color:color-mix(in srgb,var(--acc) 68%, #0b1220); background:color-mix(in srgb,var(--acc) 12%, #fff);
         border:1px solid color-mix(in srgb,var(--acc) 28%, #fff); padding:3px 8px; border-radius:999px; }
.acard-stats { display:flex; gap:20px; flex-wrap:wrap; }
.stat { display:flex; flex-direction:column; gap:1px; }
.stat b { font-size:14.5px; font-weight:600; font-variant-numeric:tabular-nums; letter-spacing:-.01em; }
.stat span { font-size:9px; letter-spacing:.1em; text-transform:uppercase; color:var(--ink2); font-weight:600; }
.algocard .track, .algocard .seg { height:32px; }
.algocard .mwrap { margin-top:14px; }

/* the Gantt charts: no ruler at all, every block carries its own from-to */
.grow2 { display:grid; grid-template-columns:122px 1fr; gap:14px; align-items:center; }
.gwrap { position:relative; }
.glane { position:absolute; left:0; right:0; top:0; height:0; }
.glane span { position:absolute; white-space:nowrap; font-size:10px; font-weight:700;
              font-variant-numeric:tabular-nums; letter-spacing:0; }
.grow2 { margin:5px 0; }
.gname { font-size:11.5px; font-weight:600; transition:color .2s ease; }
.grow2.is-best .gname { color:var(--acc); }
.track { position:relative; height:30px; border-radius:10px; background:rgba(15,23,42,.045);
         box-shadow:inset 0 1px 3px rgba(20,32,66,.07); overflow:hidden; }
.seg { white-space:nowrap; position:absolute; top:0; height:30px;
       font-size:10px; font-weight:700; color:#fff; overflow:hidden; border-radius:8px; width:0;
       font-variant-numeric:tabular-nums; letter-spacing:0;
       box-shadow:inset 0 1px 0 rgba(255,255,255,.42), inset 0 0 0 1px rgba(255,255,255,.22),
                  0 4px 10px -6px rgba(20,32,66,.45); }
.seg .a0, .seg .a1, .seg .nm2 { position:absolute; top:50%; transform:translateY(-50%); }
.seg .a0 { left:5px; }
.seg .a1 { right:5px; }
.seg .nm2 { left:50%; transform:translate(-50%,-50%); opacity:.96; }
.seg.p1 { background:linear-gradient(180deg, color-mix(in srgb,var(--p1) 82%, #fff), var(--p1)); }
.seg.p2 { background:linear-gradient(180deg, color-mix(in srgb,var(--p2) 82%, #fff), var(--p2)); }
.seg.p3 { background:linear-gradient(180deg, color-mix(in srgb,var(--p3) 82%, #fff), var(--p3)); }
.seg.p4 { background:linear-gradient(180deg, color-mix(in srgb,var(--p4) 82%, #fff), var(--p4)); }
.seg.p5 { background:linear-gradient(180deg, color-mix(in srgb,var(--p5) 82%, #fff), var(--p5)); }
.seg.p6 { background:linear-gradient(180deg, color-mix(in srgb,var(--p6) 82%, #fff), var(--p6)); }
.seg.p7 { background:linear-gradient(180deg, color-mix(in srgb,var(--p7) 82%, #fff), var(--p7)); }
.seg.p8 { background:linear-gradient(180deg, color-mix(in srgb,var(--p8) 82%, #fff), var(--p8)); }
.seg.idle { color:var(--ink2); font-weight:600; box-shadow:none; border-radius:6px;
            background:repeating-linear-gradient(45deg, rgba(15,23,42,.07) 0 5px, rgba(15,23,42,.02) 5px 11px); }

/* the metrics table */
.mwrap { max-width:900px; }
.tbl.metrics th .abbr { display:none; }

/* states */
.card.pending h2 { color:var(--ink2); }
.card.pending .hint { margin:8px 0 0; font-size:12.5px; color:var(--ink2); line-height:1.55; }
.algo.is-pending { opacity:.6; }
.algo.is-pending .val { color:var(--ink2); }
.card.warning { background:rgba(255,244,244,.8); border:1px solid rgba(246,213,214,.9); box-shadow:none; }
.card.warning h2 { color:var(--red); font-size:14px; }
.card.warning ul { margin:8px 0 0; padding-left:20px; font-size:12.5px; color:#8a1f24; }
.card.warning li { margin:3px 0; }
.card.empty { background:rgba(255,255,255,.42); box-shadow:none; border:1px dashed rgba(15,23,42,.16); color:var(--ink2); }
.card.empty h2 { font-size:15px; color:var(--ink); }
.card.empty p { margin:6px 0 0; font-size:12.5px; max-width:620px; }
.foot[hidden] { display:none; }
.foot { margin-top:18px; font-size:11px; color:var(--ink2); display:flex; justify-content:space-between; gap:16px; }
.foot code { font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace; font-size:10.5px; }

/* motion: quick, staggered, and gone when the reader asks for less */
@keyframes rise { from { opacity:0; transform:translateY(6px); } to { opacity:1; transform:none; } }
.algo { animation:rise .34s cubic-bezier(.22,1,.36,1) both; }
.algo:nth-child(2) { animation-delay:.035s; }
.algo:nth-child(3) { animation-delay:.07s; }
.algo:nth-child(4) { animation-delay:.105s; }
.algo:nth-child(5) { animation-delay:.14s; }
.cb i, .seg { transition:width .55s cubic-bezier(.22,1,.36,1); }
@media (prefers-reduced-motion: reduce) {
  .algo { animation:none; }
  .cb i, .seg, .algo, .btn { transition:none; }
}

@media (max-width:640px) {
  .shell { padding:16px 13px 24px; }
  h1 { font-size:25px; }
  .sub { font-size:12.5px; }
  .top { flex-direction:column; gap:12px; }
  .algos { grid-template-columns:repeat(2,1fr); gap:8px; }
  .algo .val { font-size:20px; }
  .grid { grid-template-columns:1fr; gap:12px; }
  .compare-inner { grid-template-columns:1fr; gap:16px; }
  .sub3 { margin-top:2px; }
  .card { padding:15px 15px 16px; border-radius:22px; }
  .cardhead { flex-wrap:wrap; gap:10px; }
  .headtools { width:100%; justify-content:flex-start; }
  .grow2 { grid-template-columns:62px 1fr; gap:9px; }
  .crow { grid-template-columns:64px 1fr 58px; gap:9px; }
  .cn { font-size:11px; }
  .tbl.metrics { font-size:11px; }
  .tbl.metrics th { font-size:8.4px; letter-spacing:.04em; padding:0 3px 7px; }
  .tbl.metrics th .full, .tbl.summary th .full { display:none; }
  .tbl.metrics th .abbr, .tbl.summary th .abbr { display:inline; }
  .tbl.summary { font-size:11px; }
  .tbl.metrics { font-size:10.2px; }
  .tbl.metrics td { padding:5px 3px; }
  .glane span { font-size:9.5px; }
  .foot { flex-direction:column; gap:6px; }
}
"""

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Process Scheduling Simulator</title>
<style>__CSS__</style>
</head>
<body>
<div class="shell">

<header class="top">
  <div>
    <div class="eyebrow">Operating Systems &middot; project 2</div>
    <h1>Process Scheduling</h1>
    <p class="sub">Five algorithms on your own processes, compared by waiting time and turnaround
    time. Type the numbers and everything below is calculated again, in this page.</p>
  </div>
  <div class="live"><span class="pulse"></span>recalculated as you type</div>
</header>

<nav class="algos" id="algos" aria-label="The five algorithms"></nav>

<main class="grid" id="board">
  <section class="card" id="processes">
    <div class="cardhead">
      <h2>Your processes</h2>
      <div class="headtools">
        <button class="btn" id="add" type="button">+ Add process</button>
        <label class="q">Quantum <input id="quantum" type="text" inputmode="numeric" value="3"
          aria-label="Round Robin time quantum"></label>
      </div>
    </div>
    <p class="hint">Whole time units. A burst is at least 1. A smaller priority number means a
    higher priority. Arrivals need not start at 0 or be in order, and two processes may share one.</p>
    <table class="tbl input">
      <thead><tr><th>Process</th><th>Arrival</th><th>Burst</th><th>Priority</th><th></th></tr></thead>
      <tbody id="rows"></tbody>
    </table>
    <div class="ctrls">
      <button class="btn" id="fill-A" type="button">Load example A</button>
      <button class="btn" id="fill-B" type="button">Load example B</button>
      <button class="btn ghost" id="clear" type="button">Clear all</button>
    </div>
  </section>

  <section class="card" id="compare"></section>
  <section class="wide" id="cards"></section>
  <div class="wide" id="messages"></div>
</main>

<footer class="foot" id="foot">
  <span>Every number, bar and Gantt block above comes from the timeline this page just computed.</span>
  <span><code>python main.py</code> prints the same table in the terminal</span>
</footer>

</div>

<script>
/* The two example workloads, taken from examples.py. */
const EXAMPLES = __EXAMPLES__;
const DEFAULT_QUANTUM = 3;

/* ================= the five algorithms, the same rules as scheduler.py ================= */

/* The processes by arrival time. The sort is stable, so processes that arrive
   together keep the order they were typed in. */
const byArrival = (ps) => ps.map((p, i) => ({ p, i }))
  .sort((a, b) => a.p.arrival - b.p.arrival || a.i - b.i)
  .map((x) => x.p);

/* The metrics of one process. start is when it first got the CPU. */
const metrics = (p, start, completion) => {
  const turnaround = completion - p.arrival;
  return { name: p.name, arrival: p.arrival, burst: p.burst, priority: p.priority,
           start, completion, turnaround, waiting: turnaround - p.burst,
           response: start - p.arrival };
};

/* A result, with its rows back in the order the processes were typed. */
const makeResult = (algorithm, ps, rows, timeline, quantum = null) => {
  const rank = new Map(ps.map((p, i) => [p.name, i]));
  rows.sort((a, b) => rank.get(a.name) - rank.get(b.name));
  return { algorithm, quantum, rows, timeline };
};

/* Join the neighbouring slices of one process into a single block. */
const merge = (timeline) => {
  const out = [];
  for (const seg of timeline) {
    if (seg.end <= seg.start) continue;
    const last = out[out.length - 1];
    if (last && last.name === seg.name && last.end === seg.start) last.end = seg.end;
    else out.push({ name: seg.name, start: seg.start, end: seg.end });
  }
  return out;
};

const label = (r) => (r.quantum ? `${r.algorithm} (q=${r.quantum})` : r.algorithm);
const average = (r, metric) => r.rows.reduce((sum, row) => sum + row[metric], 0) / r.rows.length;

/* From time 0 to the moment the last process finished. */
const spanOf = (r) => (r.timeline.length ? r.timeline[r.timeline.length - 1].end : 0);
/* The time the CPU spent running a process rather than waiting for one. */
const busyTime = (r) => r.timeline.reduce((sum, b) => sum + (b.name === null ? 0 : b.end - b.start), 0);
const cpuUtilization = (r) => (spanOf(r) ? busyTime(r) / spanOf(r) : 0);
const throughput = (r) => (spanOf(r) ? r.rows.length / spanOf(r) : 0);
/* A run is one unbroken stretch on the CPU; the switches are the runs minus one. */
const contextSwitches = (r) => Math.max(0, r.timeline.filter((b) => b.name !== null).length - 1);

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

/* Shortest Remaining Time Next: SJN that a shorter newcomer can interrupt. */
function srtn(ps) {
  const pending = byArrival(ps);
  const left = new Map(ps.map((p) => [p.name, p.burst]));
  const first = new Map(), rows = [], timeline = [];
  let time = 0;

  while (rows.length < ps.length) {
    const ready = pending.filter((p) => p.arrival <= time);
    if (!ready.length) {                           // wait for the next arrival
      timeline.push({ name: null, start: time, end: pending[0].arrival });
      time = pending[0].arrival;
      continue;
    }
    // the least time left wins; a tie goes to the earlier arrival
    const p = ready.reduce((a, b) => {
      const d = left.get(b.name) - left.get(a.name);
      return d < 0 || (d === 0 && b.arrival < a.arrival) ? b : a;
    });
    if (!first.has(p.name)) first.set(p.name, time);

    // run until it finishes, or until a newcomer arrives that could take over
    const later = pending.filter((q) => q.arrival > time).map((q) => q.arrival);
    let stop = time + left.get(p.name);
    if (later.length) stop = Math.min(stop, Math.min(...later));

    timeline.push({ name: p.name, start: time, end: stop });
    left.set(p.name, left.get(p.name) - (stop - time));
    time = stop;

    if (left.get(p.name) === 0) {
      pending.splice(pending.indexOf(p), 1);
      rows.push(metrics(p, first.get(p.name), time));
    }
  }
  return makeResult("SRTN", ps, rows, merge(timeline));
}

/* Priority: the ready process with the smallest priority number runs next.
   Not preemptive: once a process starts, it keeps the CPU to its completion. */
function priorityScheduling(ps) {
  const pending = byArrival(ps), rows = [], timeline = [];
  let time = 0;
  while (pending.length) {
    const ready = pending.filter((p) => p.arrival <= time);
    if (!ready.length) {
      timeline.push({ name: null, start: time, end: pending[0].arrival });
      time = pending[0].arrival;
      continue;
    }
    // the best priority wins; a tie goes to the earlier arrival
    const p = ready.reduce((a, b) => (b.priority < a.priority ? b : a));
    pending.splice(pending.indexOf(p), 1);
    rows.push(metrics(p, time, time + p.burst));
    timeline.push({ name: p.name, start: time, end: time + p.burst });
    time += p.burst;
  }
  return makeResult("Priority", ps, rows, timeline);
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
  return makeResult("RR", ps, rows, merge(timeline), quantum);
}

/* The five algorithms on the same processes. */
const compare = (ps, quantum) =>
  [fcfs(ps), sjn(ps), srtn(ps), priorityScheduling(ps), roundRobin(ps, quantum)];

/* ================= the page: the table, the checks and the drawing ================= */

const rowsBody = document.getElementById("rows");
const quantumInput = document.getElementById("quantum");
const messages = document.getElementById("messages");
const algosEl = document.getElementById("algos");
const compareEl = document.getElementById("compare");
const cardsEl = document.getElementById("cards");
const board = document.getElementById("board");

let selected = null;                               // which algorithm the metrics show
let lastRuns = [];                                 // the last computed results

const esc = (text) => String(text).replace(/&/g, "&amp;").replace(/</g, "&lt;")
  .replace(/>/g, "&gt;").replace(/"/g, "&quot;");

/* The next free P<n>, so an added row is P4 after P1, P2 and P3. */
function nextName() {
  let top = 0;
  rowsBody.querySelectorAll(".name").forEach((input) => {
    const match = /^p(\d+)$/i.exec(input.value.trim());
    if (match) top = Math.max(top, Number(match[1]));
  });
  return "P" + (top + 1);
}

function addRow(values = {}) {
  const tr = document.createElement("tr");
  tr.innerHTML = '<td><input class="name" type="text" aria-label="Process name"></td>' +
    '<td><input class="arrival" type="text" inputmode="numeric" aria-label="Arrival time"></td>' +
    '<td><input class="burst" type="text" inputmode="numeric" aria-label="Burst time"></td>' +
    '<td><input class="priority" type="text" inputmode="numeric" aria-label="Priority"></td>' +
    '<td><button class="remove" type="button" title="Remove this process">&times;</button></td>';
  tr.querySelector(".name").value = values.name || nextName();
  tr.querySelector(".arrival").value = values.arrival === undefined ? "" : values.arrival;
  tr.querySelector(".burst").value = values.burst === undefined ? "" : values.burst;
  tr.querySelector(".priority").value = values.priority === undefined ? "" : values.priority;
  rowsBody.appendChild(tr);
}

/* Rows carry no placeholder numbers: an empty page has to look empty. */

/* One press fills the table with an example, and it stays editable. */
function fillExample(key) {
  rowsBody.innerHTML = "";
  EXAMPLES[key].processes.forEach(addRow);
  quantumInput.value = DEFAULT_QUANTUM;
  selected = null;
  render();
}

/* A whole number, or an error that says what is wrong. */
function wholeNumber(what, text, errors) {
  if (text === "") { errors.push(`${what} is empty.`); return null; }
  if (/^-\\d+$/.test(text)) { errors.push(`${what} cannot be negative.`); return null; }
  if (!/^\\d+$/.test(text)) { errors.push(`${what} "${text}" is not a whole number.`); return null; }
  return Number(text);
}

/* What the user typed, as a process list, plus everything wrong with it. */
function readWorkload() {
  const processes = [], errors = [], names = new Set(), priorityNotes = [];
  let used = 0;

  Array.from(rowsBody.querySelectorAll("tr")).forEach((tr, i) => {
    const name = tr.querySelector(".name").value.trim() || "P" + (i + 1);
    const arrivalText = tr.querySelector(".arrival").value.trim();
    const burstText = tr.querySelector(".burst").value.trim();
    const priorityText = tr.querySelector(".priority").value.trim();
    if (arrivalText === "" && burstText === "") return;     // this row is not used

    used++;
    if (names.has(name)) errors.push(`Two processes are both called "${name}".`);
    names.add(name);

    const arrival = wholeNumber(name + ": arrival time", arrivalText, errors);
    const burst = wholeNumber(name + ": burst time", burstText, errors);
    // a priority is never assumed: a blank one holds back only the Priority card
    const priority = priorityText === ""
      ? (priorityNotes.push(name + ": priority is empty. Type a number, smaller means higher priority."), null)
      : wholeNumber(name + ": priority", priorityText, errors);
    if (burst === 0) errors.push(name + ": burst time must be at least 1.");
    if (arrival !== null && burst !== null && burst > 0) {
      processes.push({ name, arrival, burst, priority });
    }
  });

  let quantum = DEFAULT_QUANTUM;
  const text = quantumInput.value.trim();
  if (!/^\\d+$/.test(text) || Number(text) < 1) {
    errors.push("The Round Robin quantum must be a whole number of at least 1.");
  } else {
    quantum = Number(text);
  }

  return { processes, quantum, errors, priorityNotes, empty: used === 0 };
}

/* ---------- the strip: the five algorithms, each with its average waiting ---------- */
function drawStrip(runs, best, pending) {
  const items = runs.slice();
  if (pending) items.splice(3, 0, null);           // the Priority slot, with no numbers yet
  algosEl.innerHTML = items.map((r) => r === null ? `
      <button class="algo is-pending" data-a="Priority" data-key="Priority" type="button">
        <span class="nm"><i class="dot"></i>Priority</span>
        <span class="val">&mdash;</span>
        <span class="unit">needs priority</span>
      </button>` : `
      <button class="algo" data-a="${esc(r.algorithm)}" data-key="${esc(label(r))}" type="button">
        <span class="nm"><i class="dot"></i>${esc(label(r))}</span>
        <span class="val">${average(r, "waiting").toFixed(2)}</span>
        <span class="unit">avg wait</span>
      </button>`).join("");
  Array.from(algosEl.querySelectorAll(".algo")).forEach((button) => {
    button.classList.toggle("is-best", !!best && button.dataset.key === label(best));
    button.classList.toggle("is-on", button.dataset.key === selected);
  });
}

/* Bars and Gantt blocks grow from nothing to the width the result gives them. */
function grow(root) {
  const blocks = Array.from(root.querySelectorAll("[data-w]"));
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduce) {
    blocks.forEach((block) => { block.style.width = block.dataset.w + "%"; });
    return;
  }
  const apply = () => blocks.forEach((block, i) => {
    block.style.transitionDelay = Math.min(i * 16, 240) + "ms";
    block.style.width = block.dataset.w + "%";
  });
  requestAnimationFrame(apply);
  // if the tab was in the background and no frame ran, the bars must not stay at zero
  window.setTimeout(() => blocks.forEach((b) => {
    if (!b.style.width || b.style.width === "0px") b.style.width = b.dataset.w + "%";
  }), 900);
}

/* Before anything is typed the five tiles are still there, with no numbers in them. */
function drawStripIdle() {
  algosEl.innerHTML = ["FCFS", "SJN", "SRTN", "Priority", "RR"].map((name) => `
    <button class="algo" data-a="${name}" data-key="${name}" type="button">
      <span class="nm"><i class="dot"></i>${name}</span>
      <span class="val">&mdash;</span>
      <span class="unit">avg wait</span>
    </button>`).join("");
}

/* ---------- the comparison: bars for waiting and turnaround ---------- */
function drawCompare(runs, best, worst) {
  const biggest = Math.max(1, ...runs.map((r) => average(r, "turnaround")));
  const rows = runs.map((r) => `
    <div class="crow" data-a="${esc(r.algorithm)}">
      <span class="cn">${esc(label(r))}</span>
      <span class="cb">
        <i class="bw" data-w="${((100 * average(r, "waiting")) / biggest).toFixed(2)}"></i>
        <i class="bt" data-w="${((100 * average(r, "turnaround")) / biggest).toFixed(2)}"></i>
      </span>
      <span class="cv">${average(r, "waiting").toFixed(2)}<em>${average(r, "turnaround").toFixed(2)}</em></span>
    </div>`).join("");

  compareEl.innerHTML = `<h2>Average waiting &amp; turnaround</h2>
    <p class="hint">Same processes, five algorithms. Lower is better.</p>
    <div class="chart">${rows}</div>
    <div class="legend"><span class="k bw"></span>waiting<span class="k bt"></span>turnaround</div>
    <p class="takeaway">Lowest average waiting: <b>${esc(label(best))}</b> at
    ${average(best, "waiting").toFixed(2)} &nbsp;&middot;&nbsp; highest: <b>${esc(label(worst))}</b> at
    ${average(worst, "waiting").toFixed(2)}.</p>`;
  grow(compareEl);
}

/* ---------- one card per algorithm: its numbers, its Gantt, its table ---------- */
function drawAlgoCards(runs, best, colours, priorityNotes) {
  const span = Math.max(...runs.map((r) => r.timeline[r.timeline.length - 1].end), 1);

  const cards = runs.map((r) => {
    const blocks = r.timeline.map((b) => {
      // both edges come from the block's own times, and the width is the distance between
      // the two rounded edges, so neighbouring blocks share an edge exactly and a chart
      // split into thousands of pieces still adds up to 100%
      const left = Number(((100 * b.start) / span).toFixed(3));
      const right = Number(((100 * b.end) / span).toFixed(3));
      const width = Number((right - left).toFixed(3));
      const w = width.toFixed(3);
      const idle = b.name === null;
      const nm = idle ? "idle" : b.name;
      const rg = `${b.start}-${b.end}`;
      const title = `${nm}: ${b.start} to ${b.end}`;
      const colour = b.name === null ? "" : `background:${colours.get(b.name) || "var(--p1)"};`;
      const cls = b.name === null ? "seg idle" : "seg";
      const tint = b.name === null ? "var(--ink2)" : (colours.get(b.name) || "var(--p1)");
      return `<div class="${cls}" style="left:${left.toFixed(3)}%;${colour}" ` +
             `data-l="${left.toFixed(3)}" data-w="${w}" data-col="${esc(tint)}" ` +
             `data-nm="${esc(nm)}" data-rg="${rg}" data-s0="${b.start}" data-s1="${b.end}" ` +
             `data-idle="${idle ? 1 : 0}" title="${esc(title)}"></div>`;
    }).join("");

    const rows = r.rows.map((x) => `<tr><td>${esc(x.name)}</td><td>${x.arrival}</td>
      <td>${x.burst}</td><td>${x.start}</td><td>${x.completion}</td>
      <td>${x.turnaround}</td><td>${x.waiting}</td><td>${x.response}</td></tr>`).join("");

    const badge = r === best ? `<span class="badge">lowest average waiting</span>` : "";
    return `<section class="card algocard${r === best ? " is-best" : ""}"
        data-a="${esc(r.algorithm)}" data-key="${esc(label(r))}">
      <div class="acard-head">
        <h2><i class="dot"></i>${esc(label(r))}${badge}</h2>
        <div class="acard-stats">
          <span class="stat"><b>${average(r, "waiting").toFixed(2)}</b><span>avg wait</span></span>
          <span class="stat"><b>${average(r, "turnaround").toFixed(2)}</b><span>avg turnaround</span></span>
          <span class="stat"><b>${average(r, "response").toFixed(2)}</b><span>avg response</span></span>
          <span class="stat"><b>${(100 * cpuUtilization(r)).toFixed(1)}%</b><span>cpu</span></span>
          <span class="stat"><b>${throughput(r).toFixed(3)}</b><span>throughput</span></span>
          <span class="stat"><b>${contextSwitches(r)}</b><span>switches</span></span>
        </div>
      </div>
      <div class="gwrap"><div class="glane"></div><div class="track">${blocks}</div></div>
      <div class="mwrap"><table class="tbl metrics">
        <thead><tr><th>Process</th>
          <th><span class="full">Arrival</span><span class="abbr">Arr</span></th>
          <th><span class="full">Burst</span><span class="abbr">Bst</span></th>
          <th><span class="full">Start</span><span class="abbr">St</span></th>
          <th><span class="full">Completion</span><span class="abbr">Cmp</span></th>
          <th><span class="full">Turnaround</span><span class="abbr">TAT</span></th>
          <th><span class="full">Waiting</span><span class="abbr">WT</span></th>
          <th><span class="full">Response</span><span class="abbr">RT</span></th></tr></thead>
        <tbody>${rows}</tbody>
        <tfoot><tr><td>average</td><td></td><td></td><td></td><td></td>
          <td>${average(r, "turnaround").toFixed(2)}</td>
          <td>${average(r, "waiting").toFixed(2)}</td>
          <td>${average(r, "response").toFixed(2)}</td></tr></tfoot>
      </table></div>
    </section>`;
  });
  if (priorityNotes) {
    cards.splice(3, 0, `<section class="card pending" data-key="Priority">
      <div class="acard-head"><h2><i class="dot"></i>Priority</h2></div>
      <p class="hint">${priorityNotes.map((n) => esc(n)).join("<br>")}</p>
    </section>`);
  }
  cardsEl.innerHTML = cards.join("");
  labelGantts();
  grow(cardsEl);
}

/* Each block carries its own three pieces: the start number at its left edge, the name
   in the middle, the end number at its right edge. When a block is too narrow for all
   three, the numbers lift to the row above it - still at its own edges - and the name
   lifts too if it no longer fits. Lifted pieces are packed into rows from the width the
   chart actually got, so two of them can never touch at any window size. */
let measureCtx = null;
function textWidth(text, font) {
  if (!measureCtx) measureCtx = document.createElement("canvas").getContext("2d");
  measureCtx.font = font;
  return measureCtx.measureText(text).width;
}

function labelGantts() {
  cardsEl.querySelectorAll(".gwrap").forEach((wrap) => {
    const track = wrap.querySelector(".track");
    const lane = wrap.querySelector(".glane");
    const px = track.getBoundingClientRect().width;
    const segs = Array.from(track.querySelectorAll(".seg"));
    if (!segs.length || !px) { wrap.style.paddingTop = "0px"; lane.style.height = "0px"; lane.innerHTML = ""; return; }

    const style = getComputedStyle(segs[0]);
    const font = `${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
    const lifted = [];

    segs.forEach((seg) => {
      const width = (px * Number(seg.dataset.w)) / 100;
      const left = (px * Number(seg.dataset.l)) / 100;
      const nm = seg.dataset.nm, s0 = seg.dataset.s0, s1 = seg.dataset.s1;
      const col = seg.dataset.col;
      const wn = textWidth(nm, font), w0 = textWidth(s0, font), w1 = textWidth(s1, font);
      seg.innerHTML = "";
      if (width >= wn + w0 + w1 + 18) {
        seg.innerHTML = `<span class="a0">${esc(s0)}</span><span class="nm2">${esc(nm)}</span>` +
                        `<span class="a1">${esc(s1)}</span>`;
        return;
      }
      // too narrow for all three: the numbers go above the block, at its own edges, and
      // start numbers and end numbers keep to their own row so a shared edge stays readable
      const clamp = (x, w) => Math.min(Math.max(x, 0), Math.max(px - w, 0));
      const centre = (w) => clamp(left + width / 2 - w / 2, w);
      if (width >= wn + 8 && width >= w0 + w1 + 30) {
        // the two numbers still fit at the block's own edges, on the row above it
        lifted.push({ text: s0, w: w0, x: clamp(left + 2, w0), col, want: 0 });
        lifted.push({ text: s1, w: w1, x: clamp(left + width - w1 - 2, w1), col, want: 0 });
        if (width >= wn + 8) seg.innerHTML = `<span class="nm2">${esc(nm)}</span>`;
        else lifted.push({ text: nm, w: wn, x: centre(wn), col, want: 1 });
      } else {
        // too tight for two separate numbers: one compact label with its own two numbers
        const text = width >= wn + 8 ? `${s0}-${s1}` : `${nm} ${s0}-${s1}`;
        const wt = textWidth(text, font);
        if (width >= wn + 8) seg.innerHTML = `<span class="nm2">${esc(nm)}</span>`;
        lifted.push({ text, w: wt, x: centre(wt), col, want: 0 });
      }
    });

    lifted.sort((a, b) => a.x - b.x || a.want - b.want);
    const rows = [];
    const placed = lifted.map((item) => {
      let row = item.want;
      for (; row < rows.length; row++) if (item.x >= rows[row] + 3) break;
      if (row >= rows.length) {
        while (rows.length < row) rows.push(-1e9);
        rows.push(-1e9);
      }
      rows[row] = item.x + item.w;
      return { ...item, row };
    });

    const rowCount = rows.length;
    wrap.style.paddingTop = rowCount ? `${rowCount * 13 + 5}px` : "0px";
    lane.style.height = rowCount ? `${rowCount * 13}px` : "0px";
    lane.innerHTML = placed.map((item) =>
      `<span style="left:${item.x.toFixed(1)}px;top:${item.row * 13}px;color:${item.col}">` +
      `${esc(item.text)}</span>`).join("");
  });
}

/* The colours of the processes, in the order they were typed. */
const PALETTE = ["var(--p1)", "var(--p2)", "var(--p3)", "var(--p4)", "var(--p5)", "var(--p6)",
                 "var(--p7)", "var(--p8)"];

function render() {
  const workload = readWorkload();

  if (workload.empty) {
    lastRuns = [];
    selected = null;
    [compareEl, cardsEl].forEach((el) => { el.hidden = true; el.innerHTML = ""; });
    board.classList.add("is-empty");
    drawStripIdle();
    messages.innerHTML = "";
    document.getElementById("foot").hidden = true;
    return;
  }

  if (workload.errors.length) {
    messages.innerHTML = `<div class="card warning"><h2>These need fixing</h2><ul>` +
      workload.errors.map((e) => `<li>${esc(e)}</li>`).join("") +
      `</ul></div>`;
    algosEl.innerHTML = "";
    [compareEl, cardsEl].forEach((el) => { el.hidden = true; el.innerHTML = ""; });
    board.classList.add("is-empty");
    return;
  }

  messages.innerHTML = "";
  document.getElementById("foot").hidden = false;
  board.classList.remove("is-empty");
  [compareEl, cardsEl].forEach((el) => { el.hidden = false; });
  const ps = workload.processes, q = workload.quantum;
  const pending = workload.priorityNotes.length > 0;
  // a missing priority holds back only the one algorithm that needs it
  const runs = pending
    ? [fcfs(ps), sjn(ps), srtn(ps), roundRobin(ps, q)]
    : compare(ps, q);
  const best = runs.reduce((a, b) => (average(b, "waiting") < average(a, "waiting") ? b : a));
  const worst = runs.reduce((a, b) => (average(b, "waiting") > average(a, "waiting") ? b : a));
  const colours = new Map(workload.processes.map((p, i) => [p.name, PALETTE[i % PALETTE.length]]));

  if (!selected || !runs.some((r) => label(r) === selected)) selected = label(best);

  lastRuns = runs;
  drawStrip(runs, best, pending);
  drawCompare(runs, best, worst);
  drawAlgoCards(runs, best, colours, pending ? workload.priorityNotes : null);
}

/* A press on one algorithm jumps to that algorithm's own card. */
algosEl.addEventListener("click", (event) => {
  const button = event.target.closest(".algo");
  if (!button) return;
  if (!lastRuns.length) return;
  selected = button.dataset.key;
  algosEl.querySelectorAll(".algo").forEach((b) => b.classList.toggle("is-on", b === button));
  const card = Array.from(cardsEl.children).find((c) => c.dataset.key === selected);
  if (!card) return;
  const smooth = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  card.scrollIntoView({ behavior: smooth ? "smooth" : "auto", block: "start" });
});

/* A narrower window means more of the block labels have to lift, and the lifted ones
   need more rows, so everything is re-measured and re-packed from the new width. */
let relabelTimer = 0;
window.addEventListener("resize", () => {
  window.clearTimeout(relabelTimer);
  relabelTimer = window.setTimeout(() => { if (lastRuns.length) labelGantts(); }, 120);
});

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
  selected = null;
  render();
});
messages.addEventListener("click", (event) => {
  const button = event.target.closest("[data-example]");
  if (button) fillExample(button.dataset.example);
});
document.getElementById("fill-A").addEventListener("click", () => fillExample("A"));
document.getElementById("fill-B").addEventListener("click", () => fillExample("B"));
rowsBody.addEventListener("input", scheduleRender);
rowsBody.addEventListener("click", (event) => {
  if (event.target.classList.contains("remove")) {
    event.target.closest("tr").remove();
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
                             "processes": [{"name": n, "arrival": a, "burst": b, "priority": p}
                                           for n, a, b, p in example["processes"]]}
                       for key, example in examples.EXAMPLES.items()}, indent=2)


def build():
    """The whole dashboard, as one string."""
    return PAGE.replace("__CSS__", CSS).replace("__EXAMPLES__", examples_json())


def write(path):
    """Write the dashboard to path and return the path."""
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(path).write_text(build(), encoding="utf-8")
    return path
