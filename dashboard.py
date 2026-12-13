"""
dashboard.py
------------
Builds a single self contained HTML dashboard (no internet needed).

The dashboard shows, for every example data set:

    * one KPI card per algorithm (average waiting, turnaround and response time,
      CPU utilization and how often the CPU was given to a process)
    * the Gantt chart of each algorithm, drawn with HTML blocks
    * the full metric table of each algorithm
    * the comparison figure of average waiting and turnaround time

The figures are embedded in the HTML file itself, so the dashboard can be
opened from a USB stick or sent by e-mail and still shows every chart.
"""

import base64
import html
import os

from charts import process_colors

CSS = """
:root {
  --ink: #1F2937;
  --muted: #6B7280;
  --line: #E5E7EB;
  --bg: #F4F6F9;
  --card: #FFFFFF;
  --accent: #3B6FB6;
}
* { box-sizing: border-box; }
body {
  margin: 0; background: var(--bg); color: var(--ink);
  font-family: -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  font-size: 15px; line-height: 1.5;
}
header.top {
  background: linear-gradient(120deg, #1F2937 0%, #2C4A6E 100%);
  color: #FFFFFF; padding: 26px 0 22px;
}
.wrap { width: min(1180px, 94vw); margin: 0 auto; }
header h1 { margin: 0 0 4px; font-size: 26px; letter-spacing: 0.2px; }
header .sub { margin: 0; color: #C7D2E0; font-size: 15px; }
header .meta { margin: 10px 0 0; color: #9FB0C4; font-size: 12.5px; }
nav.tabs { display: flex; gap: 8px; flex-wrap: wrap; padding: 18px 0 6px; }
nav.tabs button {
  border: 1px solid var(--line); background: #FFFFFF; color: var(--ink);
  padding: 9px 16px; border-radius: 999px; cursor: pointer; font-size: 14px;
  font-family: inherit;
}
nav.tabs button.active { background: var(--accent); border-color: var(--accent); color: #FFF; }
main { padding: 8px 0 40px; }
.panel { display: none; }
.panel.active { display: block; }
.panel h2 { font-size: 20px; margin: 18px 0 4px; }
.panel .desc { color: var(--muted); margin: 0 0 16px; max-width: 780px; }
.kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; }
.kpi {
  background: var(--card); border: 1px solid var(--line); border-radius: 12px;
  padding: 16px 18px; box-shadow: 0 1px 2px rgba(16,24,40,0.04);
}
.kpi h4 { margin: 0 0 2px; font-size: 14px; letter-spacing: 0.3px; text-transform: uppercase; color: var(--muted); }
.kpi .big { font-size: 30px; font-weight: 700; margin: 2px 0 0; }
.kpi .big span { font-size: 13px; font-weight: 500; color: var(--muted); margin-left: 6px; }
.kpi dl { display: grid; grid-template-columns: 1fr auto; gap: 2px 10px; margin: 10px 0 0; font-size: 13.5px; }
.kpi dt { color: var(--muted); }
.kpi dd { margin: 0; text-align: right; font-variant-numeric: tabular-nums; }
.card {
  background: var(--card); border: 1px solid var(--line); border-radius: 12px;
  padding: 18px 20px; margin-top: 16px; box-shadow: 0 1px 2px rgba(16,24,40,0.04);
}
.card h3 { margin: 0 0 14px; font-size: 16px; }
.card h3 small { font-weight: 400; color: var(--muted); font-size: 13px; }
.card img { width: 100%; height: auto; display: block; }
.gantt { margin: 0 0 6px; }
.grow { display: grid; grid-template-columns: 130px 1fr; align-items: center; gap: 10px; margin-bottom: 8px; }
.glabel { font-size: 13px; color: var(--muted); text-align: right; }
.track { position: relative; height: 34px; background: #F8FAFC; border-radius: 6px; }
.seg {
  position: absolute; top: 0; height: 34px; border-radius: 4px;
  color: #FFFFFF; font-size: 12px; font-weight: 600; display: flex;
  align-items: center; justify-content: center; overflow: hidden;
  border: 1px solid rgba(255,255,255,0.9);
}
.seg.idle { background: repeating-linear-gradient(45deg,#E8E8E8,#E8E8E8 6px,#F5F5F5 6px,#F5F5F5 12px); color: #8A8A8A; }
.ticks { position: relative; height: 18px; }
.tick { position: absolute; font-size: 11px; color: var(--muted); transform: translateX(-50%); }
.axis { border-top: 1px solid var(--line); margin-top: 2px; }
table { width: 100%; border-collapse: collapse; font-size: 13.5px; font-variant-numeric: tabular-nums; }
th, td { padding: 7px 8px; text-align: right; border-bottom: 1px solid var(--line); }
th:first-child, td:first-child { text-align: left; }
thead th { color: var(--muted); font-weight: 600; font-size: 12.5px; text-transform: uppercase; letter-spacing: 0.3px; }
tfoot td { font-weight: 700; border-bottom: none; }
.tablewrap { overflow-x: auto; }
footer { padding: 18px 0 34px; color: var(--muted); font-size: 12.5px; }
"""

JS = """
const buttons = document.querySelectorAll('nav.tabs button');
buttons.forEach(function (btn) {
  btn.addEventListener('click', function () {
    buttons.forEach(function (b) { b.classList.remove('active'); });
    document.querySelectorAll('.panel').forEach(function (p) { p.classList.remove('active'); });
    btn.classList.add('active');
    document.getElementById('panel-' + btn.dataset.key).classList.add('active');
  });
});
"""


def _img_tag(path, alt):
    """Embed a PNG file in the HTML as a data URI."""
    with open(path, "rb") as fh:
        data = base64.b64encode(fh.read()).decode("ascii")
    return f'<img src="data:image/png;base64,{data}" alt="{html.escape(alt)}">'


def _gantt(result, processes, colors, makespan):
    """Gantt chart of one result, built from plain HTML blocks."""
    names = {p.pid: p.name for p in processes}
    rows = []
    for seg in result.timeline:
        left = 100.0 * seg.start / makespan if makespan else 0
        width = 100.0 * seg.length / makespan if makespan else 0
        if seg.pid is None:
            rows.append(
                f'<div class="seg idle" style="left:{left:.4f}%;width:{width:.4f}%" '
                f'title="idle {seg.start}-{seg.end}">idle</div>'
            )
        else:
            label = names[seg.pid] if width > 4 else ""
            rows.append(
                f'<div class="seg" style="left:{left:.4f}%;width:{width:.4f}%;'
                f'background:{colors[seg.pid]}" '
                f'title="{names[seg.pid]}: {seg.start} to {seg.end}">'
                f"{label}</div>"
            )

    step = 1 if makespan <= 20 else 2
    ticks = "".join(
        f'<div class="tick" style="left:{100.0 * t / makespan:.4f}%">{t}</div>'
        for t in range(0, makespan + 1, step)
    )
    return (
        '<div class="gantt">'
        '<div class="grow"><div class="glabel"></div><div class="track">'
        + "".join(rows)
        + '</div></div>'
        '<div class="grow"><div class="glabel"></div><div class="ticks axis">'
        + ticks
        + "</div></div></div>"
    )


def _table(result):
    head = (
        "<tr><th>Process</th><th>Arrival</th><th>Burst</th><th>Start</th>"
        "<th>Completion</th><th>Turnaround</th><th>Waiting</th><th>Response</th></tr>"
    )
    body = "".join(
        f"<tr><td>{html.escape(r['name'])}</td><td>{r['arrival']}</td><td>{r['burst']}</td>"
        f"<td>{r['start']}</td><td>{r['completion']}</td><td>{r['turnaround']}</td>"
        f"<td>{r['waiting']}</td><td>{r['response']}</td></tr>"
        for r in result.rows
    )
    foot = (
        f"<tr><td>Average</td><td></td><td></td><td></td><td></td>"
        f"<td>{result.avg_turnaround:.2f}</td><td>{result.avg_waiting:.2f}</td>"
        f"<td>{result.avg_response:.2f}</td></tr>"
    )
    return (
        '<div class="tablewrap"><table><thead>'
        + head
        + "</thead><tbody>"
        + body
        + "</tbody><tfoot>"
        + foot
        + "</tfoot></table></div>"
    )


def _kpi(result):
    return (
        '<div class="kpi">'
        f"<h4>{html.escape(result.label)}</h4>"
        f'<p class="big">{result.avg_waiting:.2f}<span>avg waiting</span></p>'
        "<dl>"
        f"<dt>Average turnaround</dt><dd>{result.avg_turnaround:.2f}</dd>"
        f"<dt>Average response</dt><dd>{result.avg_response:.2f}</dd>"
        f"<dt>CPU utilization</dt><dd>{result.cpu_utilization:.1f}%</dd>"
        f"<dt>CPU dispatches</dt><dd>{result.dispatches}</dd>"
        f"<dt>Total time (makespan)</dt><dd>{result.makespan}</dd>"
        "</dl></div>"
    )


def write_dashboard(datasets, quantum_study, quantum_image, out_path, generated_at=""):
    """Write the dashboard.

    datasets           list of dicts: key, title, description, processes, results,
                       comparison_image
    quantum_study      list of RR results for different quantums (or None)
    quantum_image      path of the quantum study figure (or None)
    """
    tabs = []
    panels = []

    for i, ds in enumerate(datasets):
        key = ds["key"]
        active = " active" if i == 0 else ""
        tabs.append(
            f'<button data-key="{html.escape(key)}" class="{active.strip()}">{html.escape(ds["title"])}</button>'
        )

        colors = process_colors(ds["processes"])
        makespan = max(r.makespan for r in ds["results"])

        blocks = [
            f'<section class="panel{active}" id="panel-{html.escape(key)}">',
            f'<h2>{html.escape(ds["title"])}</h2>',
            f'<p class="desc">{html.escape(ds["description"])}</p>',
            '<div class="kpis">' + "".join(_kpi(r) for r in ds["results"]) + "</div>",
            '<div class="card"><h3>Average waiting and turnaround time '
            '<small>(the comparison the project asks for)</small></h3>'
            + _img_tag(ds["comparison_image"], "average waiting and turnaround time")
            + "</div>",
        ]

        for res in ds["results"]:
            blocks.append(
                f'<div class="card"><h3>{html.escape(res.label)} &middot; Gantt chart</h3>'
                + _gantt(res, ds["processes"], colors, makespan)
                + "<h3 style='margin-top:18px'>Process metrics</h3>"
                + _table(res)
                + "</div>"
            )

        if ds.get("quantum_section") and quantum_study:
            rows = "".join(
                f"<tr><td>{r.quantum}</td><td>{r.avg_waiting:.2f}</td>"
                f"<td>{r.avg_turnaround:.2f}</td><td>{r.avg_response:.2f}</td>"
                f"<td>{r.context_switches}</td></tr>"
                for r in quantum_study
            )
            blocks.append(
                '<div class="card"><h3>Effect of the time quantum on Round Robin</h3>'
                + (_img_tag(quantum_image, "time quantum study") if quantum_image else "")
                + '<div class="tablewrap" style="margin-top:14px"><table><thead><tr>'
                "<th>Quantum q</th><th>Avg waiting</th><th>Avg turnaround</th>"
                "<th>Avg response</th><th>Context switches</th></tr></thead><tbody>"
                + rows
                + "</tbody></table></div></div>"
            )

        blocks.append("</section>")
        panels.append("".join(blocks))

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CPU Scheduling Simulator - Dashboard</title>
<style>{CSS}</style>
</head>
<body>
<header class="top"><div class="wrap">
<h1>CPU Scheduling Simulator</h1>
<p class="sub">FCFS &middot; SJN &middot; Round Robin &mdash; waiting time and turnaround time compared</p>
<p class="meta">Operating Systems course project &middot; generated {html.escape(generated_at)}</p>
</div></header>
<nav class="tabs wrap">{"".join(tabs)}</nav>
<main class="wrap">{"".join(panels)}</main>
<footer class="wrap">All numbers are produced by scheduler.py; the same code generated the report figures.</footer>
<script>{JS}</script>
</body>
</html>
"""
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    return out_path
