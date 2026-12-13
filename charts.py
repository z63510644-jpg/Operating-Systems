"""
charts.py
---------
All the figures used by the dashboard, the report and the slides.

Every function writes a PNG file and returns its path, so the same chart code
is reused in three places instead of being drawn by hand each time.
"""

import matplotlib

matplotlib.use("Agg")  # no display needed, we only write files

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

PALETTE = ["#3B6FB6", "#E08A3C", "#4E9E5A", "#C0504D", "#8064A2", "#8C6D4F", "#D46A9F"]
IDLE_COLOR = "#E8E8E8"
WAIT_COLOR = "#3B6FB6"
TURN_COLOR = "#E08A3C"
RESP_COLOR = "#4E9E5A"


def process_colors(processes):
    """One stable colour per process."""
    ordered = sorted(processes, key=lambda p: p.pid)
    return {p.pid: PALETTE[i % len(PALETTE)] for i, p in enumerate(ordered)}


def apply_style():
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9.5,
            "axes.titlesize": 11,
            "axes.titleweight": "bold",
            "axes.labelsize": 9.5,
            "axes.edgecolor": "#9A9A9A",
            "axes.grid": True,
            "grid.color": "#E4E4E4",
            "grid.linewidth": 0.8,
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
        }
    )


# ----------------------------------------------------------------------
# Gantt chart
# ----------------------------------------------------------------------
def gantt_chart(results, processes, path, title, figsize=None):
    """One Gantt row per algorithm, all on the same time axis."""
    apply_style()
    colors = process_colors(processes)
    names = {p.pid: p.name for p in processes}
    n = len(results)
    figsize = figsize or (9.0, 0.85 * n + 1.6)
    fig, ax = plt.subplots(figsize=figsize)

    for row, res in enumerate(results):
        y = n - 1 - row
        for seg in res.timeline:
            if seg.pid is None:
                ax.broken_barh(
                    [(seg.start, seg.length)],
                    (y - 0.32, 0.64),
                    facecolors=IDLE_COLOR,
                    edgecolor="white",
                    linewidth=1.2,
                    hatch="///",
                )
                continue
            ax.broken_barh(
                [(seg.start, seg.length)],
                (y - 0.32, 0.64),
                facecolors=colors[seg.pid],
                edgecolor="white",
                linewidth=1.2,
            )
            if seg.length >= 1:
                ax.text(
                    seg.start + seg.length / 2,
                    y,
                    names[seg.pid],
                    ha="center",
                    va="center",
                    fontsize=8.5,
                    color="white",
                    fontweight="bold",
                )

    makespan = max(r.makespan for r in results)
    ax.set_xlim(0, makespan)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_yticks(range(n))
    ax.set_yticklabels([r.label for r in reversed(results)])
    step = 1 if makespan <= 20 else 2
    ax.set_xticks(range(0, makespan + 1, step))
    ax.set_xlabel("Time (units)")
    ax.set_title(title, pad=10)
    ax.grid(axis="y", visible=False)
    ax.set_axisbelow(True)

    ordered = sorted(processes, key=lambda p: p.pid)
    handles = [
        plt.Rectangle((0, 0), 1, 1, facecolor=colors[p.pid]) for p in ordered
    ]
    handles.append(plt.Rectangle((0, 0), 1, 1, facecolor=IDLE_COLOR, hatch="///"))
    labels = [p.name for p in ordered] + ["idle"]
    ax.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.22),
        ncol=len(labels),
        frameon=False,
        fontsize=8.5,
    )
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return path


# ----------------------------------------------------------------------
# Average waiting / turnaround comparison
# ----------------------------------------------------------------------
def comparison_chart(results, path, title):
    """Grouped bars: average waiting time and average turnaround time."""
    apply_style()
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    x = range(len(results))
    waiting = [r.avg_waiting for r in results]
    turnaround = [r.avg_turnaround for r in results]
    w = 0.36

    b1 = ax.bar([i - w / 2 for i in x], waiting, w, label="Average waiting time", color=WAIT_COLOR)
    b2 = ax.bar([i + w / 2 for i in x], turnaround, w, label="Average turnaround time", color=TURN_COLOR)
    ax.bar_label(b1, fmt="%.2f", padding=2, fontsize=8.5)
    ax.bar_label(b2, fmt="%.2f", padding=2, fontsize=8.5)

    ax.set_xticks(list(x))
    ax.set_xticklabels([r.label for r in results])
    ax.set_ylabel("Time (units)")
    ax.set_title(title, pad=10)
    ax.set_ylim(0, max(turnaround) * 1.25)
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return path


# ----------------------------------------------------------------------
# Per-process breakdown
# ----------------------------------------------------------------------
def per_process_chart(results, processes, path, title, metric="waiting"):
    """Waiting (or turnaround) time of every process, algorithm by algorithm."""
    apply_style()
    fig, ax = plt.subplots(figsize=(8.0, 4.0))
    ordered = sorted(processes, key=lambda p: p.pid)
    n = len(results)
    width = 0.8 / n
    xs = range(len(ordered))

    for i, res in enumerate(results):
        values = [res.row_for(p.pid)[metric] for p in ordered]
        offset = (i - (n - 1) / 2) * width
        bars = ax.bar(
            [x + offset for x in xs], values, width * 0.95, label=res.label, color=PALETTE[i % len(PALETTE)]
        )
        ax.bar_label(bars, fmt="%d", padding=1, fontsize=7.5)

    ax.set_xticks(list(xs))
    ax.set_xticklabels([p.name for p in ordered])
    ax.set_ylabel(metric.capitalize() + " time (units)")
    ax.set_title(title, pad=10)
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, ncol=n, loc="upper center", bbox_to_anchor=(0.5, -0.12))
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return path


# ----------------------------------------------------------------------
# Effect of the time quantum
# ----------------------------------------------------------------------
def quantum_chart(study, path, title):
    """Average waiting, turnaround and response time as a function of q."""
    apply_style()
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    qs = [r.quantum for r in study]
    ax.plot(qs, [r.avg_waiting for r in study], "-o", color=WAIT_COLOR, label="Average waiting time")
    ax.plot(qs, [r.avg_turnaround for r in study], "-s", color=TURN_COLOR, label="Average turnaround time")
    ax.plot(qs, [r.avg_response for r in study], "--^", color=RESP_COLOR, label="Average response time")

    for r in study:
        ax.annotate(f"{r.avg_waiting:.1f}", (r.quantum, r.avg_waiting), textcoords="offset points",
                    xytext=(0, -12), ha="center", fontsize=7.5, color=WAIT_COLOR)

    best = min(study, key=lambda r: r.avg_waiting)
    ax.axvline(best.quantum, color="#999999", linestyle=":", linewidth=1.2)
    ax.annotate(
        f"best average waiting time at q = {best.quantum}",
        (best.quantum, ax.get_ylim()[1] * 0.97),
        textcoords="offset points",
        xytext=(6, 0),
        fontsize=8,
        color="#555555",
        va="top",
    )

    ax.set_xticks(qs)
    ax.set_xlabel("Time quantum q (units)")
    ax.set_ylabel("Time (units)")
    ax.set_title(title, pad=10)
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return path


# ----------------------------------------------------------------------
# Architecture diagram (report only)
# ----------------------------------------------------------------------
def architecture_chart(path):
    """Simple block diagram of the program structure."""
    apply_style()
    fig, ax = plt.subplots(figsize=(9.6, 4.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    ax.grid(False)

    def box(x, y, w, h, title, subtitle, color):
        ax.add_patch(
            FancyBboxPatch(
                (x, y), w, h,
                boxstyle="round,pad=0.02,rounding_size=0.12",
                facecolor=color, edgecolor="#B0B0B0", linewidth=1.0,
            )
        )
        ax.text(x + w / 2, y + h - 0.28, title, ha="center", va="center",
                fontsize=9.5, fontweight="bold", color="#1F2937")
        ax.text(x + w / 2, y + h / 2 - 0.25, subtitle, ha="center", va="center",
                fontsize=8, color="#404040")

    def arrow(x1, y1, x2, y2):
        ax.add_patch(
            FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=12,
                            color="#7A7A7A", linewidth=1.2, shrinkA=0, shrinkB=0)
        )

    box(0.15, 3.4, 2.2, 1.5, "samples.py", "example process sets\nA, B, C", "#EAF1FA")
    box(0.15, 0.6, 2.2, 1.5, "main.py", "command line demo\nprints tables", "#EAF1FA")
    box(2.9, 2.0, 2.6, 1.7, "scheduler.py", "Process, Segment, Result\nFCFS / SJN / Round Robin\nmetrics", "#FFF2E3")
    box(6.1, 3.4, 1.9, 1.5, "charts.py", "PNG figures\n(Gantt, bars)", "#EAF6EC")
    box(6.1, 0.6, 1.9, 1.5, "dashboard.py", "HTML dashboard\n(Gantt + tables)", "#EAF6EC")
    box(8.3, 2.0, 1.55, 1.7, "output/", "dashboard.html\nfigures/\nresults/*.csv", "#F3EDF8")

    arrow(2.35, 4.15, 2.9, 3.3)
    arrow(2.35, 1.35, 2.9, 2.4)
    arrow(5.5, 3.1, 6.1, 3.9)
    arrow(5.5, 2.6, 6.1, 1.6)
    arrow(8.0, 4.15, 8.3, 3.3)
    arrow(8.0, 1.35, 8.3, 2.4)

    ax.set_title("Program structure", pad=8)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return path
