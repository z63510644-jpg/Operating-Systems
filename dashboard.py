"""
dashboard.py
------------
Builds output/dashboard.html: one HTML file, no dependencies, no server.

The page holds, for every example:

    * the workload (arrival and burst of each process)
    * a bar chart of the average waiting and turnaround time per algorithm
    * a summary table of the same numbers
    * the Gantt chart and the process metrics of each algorithm

The charts are plain SVG written by the two functions below, so the page
contains no images and needs no internet connection.
"""

import html
import math

COLOURS = ["#3B6FB6", "#E08A3C", "#4E9E5A", "#C0504D", "#8064A2", "#8C6D4F", "#D46A9F"]
WAITING_COLOUR = "#3B6FB6"
TURNAROUND_COLOUR = "#E08A3C"

CSS = """
:root { --ink:#1F2937; --muted:#6B7280; --line:#E5E7EB; --bg:#F4F6F9; --card:#FFFFFF; --accent:#3B6FB6; }
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--ink); font-size:15px; line-height:1.5;
       font-family:-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif; }
.wrap { width:min(1080px,94vw); margin:0 auto; }
header { background:linear-gradient(120deg,#1F2937 0%,#2C4A6E 100%); color:#FFF; padding:28px 0 24px; }
header h1 { margin:0 0 6px; font-size:26px; }
header .sub { margin:0; color:#C7D2E0; }
header .meta { margin:10px 0 0; color:#9FB0C4; font-size:12.5px; }
main { padding:10px 0 30px; }
h2 { font-size:21px; margin:34px 0 4px; }
h3 { margin:0 0 14px; font-size:16px; }
h3 small { font-weight:400; color:var(--muted); font-size:13px; }
h3.second { margin-top:20px; }
.desc { color:var(--muted); margin:0 0 16px; max-width:780px; }
.card { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:18px 20px;
        margin-top:14px; box-shadow:0 1px 2px rgba(16,24,40,0.04); }
.chart { width:100%; height:auto; display:block; }
.grid { stroke:#E9EDF2; stroke-width:1; }
.axis { stroke:#C9D1DA; stroke-width:1; }
.tick { fill:#6B7280; font-size:12px; }
.value { fill:#374151; font-size:12px; font-weight:600; }
table { width:100%; border-collapse:collapse; font-size:13px; font-variant-numeric:tabular-nums; }
th, td { padding:6px 7px; text-align:right; border-bottom:1px solid var(--line); }
th:first-child, td:first-child { text-align:left; }
thead th { color:var(--muted); font-weight:600; font-size:12px; text-transform:uppercase; letter-spacing:0.3px; }
tfoot td { font-weight:700; border-bottom:none; }
.tablewrap { overflow-x:auto; }
.grow { display:grid; grid-template-columns:150px 1fr; align-items:center; gap:10px; margin-bottom:8px; }
.glabel { font-size:13px; color:var(--muted); text-align:right; }
.track { position:relative; height:34px; background:#F8FAFC; border-radius:6px; }
.seg { position:absolute; top:0; height:34px; border-radius:4px; color:#FFF; font-size:12px; font-weight:600;
       display:flex; align-items:center; justify-content:center; overflow:hidden; border:1px solid #FFF; }
.seg.idle { background:repeating-linear-gradient(45deg,#E8E8E8,#E8E8E8 6px,#F5F5F5 6px,#F5F5F5 12px); color:#8A8A8A; }
.ticks { position:relative; height:18px; }
.tickmark { position:absolute; font-size:11px; color:var(--muted); transform:translateX(-50%); }
.axisline { border-top:1px solid var(--line); margin-top:2px; }
footer { padding:20px 0 36px; color:var(--muted); font-size:12.5px; }
"""


def process_colours(processes):
    """One colour per process, so the Gantt charts of one example match."""
    return {p.name: COLOURS[i % len(COLOURS)] for i, p in enumerate(processes)}


def bar_chart(labels, series, width=720, height=300):
    """A grouped bar chart as an SVG string.

    labels  one x axis group per algorithm
    series  [(title, colour, [one value per label]), ...]
    """
    left, right, top, bottom = 54, 16, 26, 58
    plot_w, plot_h = width - left - right, height - top - bottom
    peak = max(max(values) for _, _, values in series) or 1
    step = max(1, math.ceil(peak * 1.1 / 4))   # round grid lines, room for the labels
    ceiling = step * 4
    scale = plot_h / ceiling

    out = [f'<svg viewBox="0 0 {width} {height}" class="chart" role="img">']

    for line in range(5):                      # grid lines and y axis labels
        value = step * line
        y = top + plot_h - value * scale
        out.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left + plot_w}" y2="{y:.1f}" class="grid"/>')
        out.append(f'<text x="{left - 8}" y="{y + 4:.1f}" class="tick" text-anchor="end">{value}</text>')

    group_w = plot_w / len(labels)
    bar_w = min(64.0, group_w * 0.7 / len(series))
    for group, label in enumerate(labels):
        centre = left + group_w * (group + 0.5)
        for index, (title, colour, values) in enumerate(series):
            value = values[group]
            bar_h = value * scale
            x = centre + (index - (len(series) - 1) / 2) * bar_w - bar_w / 2
            y = top + plot_h - bar_h
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" '
                       f'rx="3" fill="{colour}"/>')
            out.append(f'<text x="{x + bar_w / 2:.1f}" y="{y - 6:.1f}" class="value" '
                       f'text-anchor="middle">{value:.2f}</text>')
        out.append(f'<text x="{centre:.1f}" y="{top + plot_h + 22}" class="tick" '
                   f'text-anchor="middle">{html.escape(label)}</text>')

    out.append(f'<line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" class="axis"/>')
    for index, (title, colour, _) in enumerate(series):     # legend under the axis
        x = left + index * 210
        y = height - 14
        out.append(f'<rect x="{x}" y="{y - 10}" width="12" height="12" rx="2" fill="{colour}"/>')
        out.append(f'<text x="{x + 18}" y="{y}" class="tick">{html.escape(title)}</text>')

    out.append("</svg>")
    return "".join(out)


def gantt(result, colours, makespan):
    """The Gantt chart of one result, built from plain HTML blocks."""
    blocks = []
    for name, start, end in result.timeline:
        left = 100.0 * start / makespan if makespan else 0.0
        width = 100.0 * (end - start) / makespan if makespan else 0.0
        if name is None:
            blocks.append(f'<div class="seg idle" style="left:{left:.4f}%;width:{width:.4f}%" '
                          f'title="idle {start} to {end}">idle</div>')
        else:
            label = name if width > 4 else ""
            blocks.append(f'<div class="seg" style="left:{left:.4f}%;width:{width:.4f}%;'
                          f'background:{colours[name]}" title="{name}: {start} to {end}">'
                          f'{label}</div>')

    step = 1 if makespan <= 20 else 2
    ticks = "".join(
        f'<div class="tickmark" style="left:{100.0 * t / makespan:.4f}%">{t}</div>'
        for t in range(0, makespan + 1, step)
    )
    return ('<div class="grow"><div class="glabel">time</div><div class="track">'
            + "".join(blocks) + '</div></div>'
            + '<div class="grow"><div class="glabel"></div><div class="ticks axisline">'
            + ticks + "</div></div>")


def metrics_table(result):
    """The per process metrics of one algorithm."""
    body = "".join(
        f"<tr><td>{html.escape(row['name'])}</td><td>{row['arrival']}</td><td>{row['burst']}</td>"
        f"<td>{row['start']}</td><td>{row['completion']}</td><td>{row['turnaround']}</td>"
        f"<td>{row['waiting']}</td><td>{row['response']}</td></tr>"
        for row in result.rows
    )
    foot = (f"<tr><td>average</td><td></td><td></td><td></td><td></td>"
            f"<td>{result.average('turnaround'):.2f}</td><td>{result.average('waiting'):.2f}</td>"
            f"<td>{result.average('response'):.2f}</td></tr>")
    return ('<div class="tablewrap"><table><thead><tr><th>Process</th><th>Arrival</th><th>Burst</th>'
            '<th>Start</th><th>Completion</th><th>Turnaround</th><th>Waiting</th><th>Response</th>'
            f"</tr></thead><tbody>{body}</tbody><tfoot>{foot}</tfoot></table></div>")


def workload_table(processes):
    body = "".join(
        f"<tr><td>{html.escape(p.name)}</td><td>{p.arrival}</td><td>{p.burst}</td></tr>"
        for p in processes
    )
    total = sum(p.burst for p in processes)
    return ('<div class="tablewrap"><table><thead><tr><th>Process</th><th>Arrival</th>'
            f'<th>Burst</th></tr></thead><tbody>{body}</tbody>'
            f'<tfoot><tr><td>total CPU time</td><td></td><td>{total}</td></tr></tfoot>'
            "</table></div>")


def summary_table(results):
    body = "".join(
        f"<tr><td>{html.escape(r.label)}</td><td>{r.average('waiting'):.2f}</td>"
        f"<td>{r.average('turnaround'):.2f}</td><td>{r.average('response'):.2f}</td>"
        f"<td>{r.utilization:.1f}%</td></tr>"
        for r in results
    )
    return ('<div class="tablewrap"><table><thead><tr><th>Algorithm</th><th>Average waiting</th>'
            '<th>Average turnaround</th><th>Average response</th><th>CPU utilization</th>'
            f"</tr></thead><tbody>{body}</tbody></table></div>")


def example_section(example):
    """Everything the dashboard shows for one example."""
    processes = example["processes"]
    results = example["results"]
    colours = process_colours(processes)
    makespan = max(r.makespan for r in results)

    chart = bar_chart(
        [r.label for r in results],
        [("Average waiting time", WAITING_COLOUR, [r.average("waiting") for r in results]),
         ("Average turnaround time", TURNAROUND_COLOUR, [r.average("turnaround") for r in results])],
    )

    cards = [
        f'<h2>{html.escape(example["title"])}</h2>',
        f'<p class="desc">{html.escape(example["description"])}</p>',
        f'<div class="card"><h3>Workload</h3>{workload_table(processes)}</div>',
        '<div class="card"><h3>Average waiting and turnaround time '
        '<small>(the comparison the project asks for)</small></h3>' + chart + "</div>",
        f'<div class="card"><h3>Summary</h3>{summary_table(results)}</div>',
    ]

    for result in results:
        cards.append(
            f'<div class="card"><h3>{html.escape(result.label)} &middot; Gantt chart</h3>'
            + gantt(result, colours, makespan)
            + '<h3 class="second">Process metrics</h3>'
            + metrics_table(result)
            + "</div>"
        )
    return "<section>" + "".join(cards) + "</section>"


def write_dashboard(examples, path, generated_at=""):
    """Write the dashboard. examples is a list of dicts with title, description,
    processes and results (one Result per algorithm)."""
    body = "".join(example_section(example) for example in examples)

    document = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CPU Scheduling Simulator - Dashboard</title>
<style>{CSS}</style>
</head>
<body>
<header><div class="wrap">
<h1>CPU Scheduling Simulator</h1>
<p class="sub">FCFS, SJN and Round Robin on the same processes, compared by waiting time and turnaround time</p>
<p class="meta">Operating Systems course project &middot; generated {html.escape(generated_at)}</p>
</div></header>
<main class="wrap">{body}</main>
<footer class="wrap">Every number on this page comes from scheduler.py.
Run <code>python main.py</code> to rebuild it.</footer>
</body>
</html>
"""
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(document)
    return path
