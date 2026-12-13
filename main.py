"""
main.py
-------
Command line demo of the Process Scheduling Simulator.

Usage
-----
    python main.py                        run every example with every algorithm
    python main.py --dataset B            only example B
    python main.py --algorithm rr --quantum 4
    python main.py --no-figures           skip the charts, text output only

Running it with no arguments prints the metrics and the Gantt chart of every
algorithm, saves the results as CSV files, draws the figures and rebuilds
output/dashboard.html.
"""

import argparse
import csv
import os

import charts
import dashboard
import samples
from scheduler import compare, quantum_study

LINE = "=" * 78


def print_result(result):
    """Print one algorithm: metrics table, averages and the Gantt chart."""
    print(f"\n--- {result.label} " + "-" * (70 - len(result.label)))
    print(f"{'Process':8s}{'Arrival':>9s}{'Burst':>7s}{'Start':>7s}"
          f"{'Completion':>12s}{'Turnaround':>12s}{'Waiting':>9s}{'Response':>10s}")
    for r in result.rows:
        print(f"{r['name']:8s}{r['arrival']:>9d}{r['burst']:>7d}{r['start']:>7d}"
              f"{r['completion']:>12d}{r['turnaround']:>12d}{r['waiting']:>9d}"
              f"{r['response']:>10d}")
    print(f"{'':8s}{'':9s}{'':7s}{'':7s}{'average':>12s}"
          f"{result.avg_turnaround:>12.2f}{result.avg_waiting:>9.2f}"
          f"{result.avg_response:>10.2f}")
    print(f"CPU utilization: {result.cpu_utilization:.1f}%   "
          f"dispatches: {result.dispatches}   makespan: {result.makespan}")
    print("Gantt: " + " ".join(
        f"[idle {s.start}-{s.end}]" if s.pid is None
        else f"[{next(r['name'] for r in result.rows if r['pid'] == s.pid)} {s.start}-{s.end}]"
        for s in result.timeline
    ))


def print_summary(results):
    """Small comparison table for one data set."""
    print(f"\n{'-' * 78}")
    print(f"{'Algorithm':16s}{'Avg waiting':>13s}{'Avg turnaround':>16s}"
          f"{'Avg response':>14s}{'CPU util':>11s}")
    for r in results:
        print(f"{r.label:16s}{r.avg_waiting:>13.2f}{r.avg_turnaround:>16.2f}"
              f"{r.avg_response:>14.2f}{r.cpu_utilization:>10.1f}%")
    print(f"{'-' * 78}")


def save_csv(results, path):
    """Write the metrics of every algorithm to one CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["algorithm", "quantum", "process", "arrival", "burst",
                         "start", "completion", "turnaround", "waiting", "response"])
        for res in results:
            for r in res.rows:
                writer.writerow([res.algorithm, res.quantum or "", r["name"],
                                 r["arrival"], r["burst"], r["start"], r["completion"],
                                 r["turnaround"], r["waiting"], r["response"]])
    return path


def run_dataset(key, quantum, outdir, make_figures=True):
    """Run all three algorithms on one data set and save its output."""
    ds = samples.DATASETS[key]
    processes = list(ds["processes"])

    print(LINE)
    print(f" {ds['title']}")
    print(LINE)
    print(" " + ds["description"])
    print(" Processes: " + ", ".join(str(p) for p in processes))
    print(f" Round Robin time quantum: {quantum}")

    results = compare(processes, quantum)
    for res in results:
        print_result(res)
    print_summary(results)

    csv_path = save_csv(results, os.path.join(outdir, "results", f"example_{key}.csv"))
    info = {
        "key": key,
        "title": ds["title"],
        "description": ds["description"],
        "processes": processes,
        "results": results,
        "csv": csv_path,
        "comparison_image": None,
        "gantt_image": None,
        "quantum_section": False,
    }

    if make_figures:
        info["comparison_image"] = charts.comparison_chart(
            results,
            os.path.join(outdir, "figures", f"comparison_{key}.png"),
            f"{ds['title']}: average waiting and turnaround time",
        )
        info["gantt_image"] = charts.gantt_chart(
            results,
            processes,
            os.path.join(outdir, "figures", f"gantt_{key}.png"),
            f"{ds['title']}: Gantt chart of the three algorithms",
        )

    return info


def main():
    parser = argparse.ArgumentParser(
        description="Simulate FCFS, SJN and Round Robin CPU scheduling."
    )
    parser.add_argument("--dataset", default="all", choices=["A", "B", "C", "all"],
                        help="which example to run (default: all)")
    parser.add_argument("--algorithm", default="all",
                        choices=["fcfs", "sjn", "rr", "all"],
                        help="run a single algorithm (default: all)")
    parser.add_argument("--quantum", type=int, default=samples.DEFAULT_QUANTUM,
                        help="Round Robin time quantum (default: %(default)s)")
    parser.add_argument("--outdir", default="output",
                        help="folder for the dashboard, figures and CSV files")
    parser.add_argument("--no-figures", action="store_true",
                        help="do not draw the charts")
    args = parser.parse_args()

    os.makedirs(os.path.join(args.outdir, "figures"), exist_ok=True)
    os.makedirs(os.path.join(args.outdir, "results"), exist_ok=True)

    keys = samples.keys() if args.dataset == "all" else [args.dataset]
    make_figures = not args.no_figures

    infos = [run_dataset(k, args.quantum, args.outdir, make_figures) for k in keys]

    study = None
    dashboard_quantum_png = None
    if make_figures and "B" in keys:
        print(LINE)
        print(" Effect of the time quantum (Example B)")
        print(LINE)
        study = quantum_study(samples.get("B"), samples.QUANTUMS)
        print(f"{'Quantum':>8s}{'Avg waiting':>13s}{'Avg turnaround':>16s}"
              f"{'Avg response':>14s}{'Dispatches':>12s}")
        for r in study:
            print(f"{r.quantum:>8d}{r.avg_waiting:>13.2f}{r.avg_turnaround:>16.2f}"
                  f"{r.avg_response:>14.2f}{r.dispatches:>12d}")
        quantum_png = charts.quantum_chart(
            study,
            os.path.join(args.outdir, "figures", "quantum_study.png"),
            "Round Robin on Example B: how the quantum changes the averages",
        )
        for info in infos:
            if info["key"] == "B":
                info["quantum_section"] = True
        dashboard_quantum_png = quantum_png

    if make_figures:
        # waiting time of each single process, algorithm by algorithm
        charts.per_process_chart(
            infos[0]["results"],
            infos[0]["processes"],
            os.path.join(args.outdir, "figures", f"per_process_{infos[0]['key']}.png"),
            f"{infos[0]['title']}: waiting time of each process",
        )

        path = dashboard.write_dashboard(
            infos,
            study,
            dashboard_quantum_png,
            os.path.join(args.outdir, "dashboard.html"),
            generated_at=__import__("datetime").datetime.now().strftime("%d %B %Y, %H:%M"),
        )
        print(f"\nDashboard written to {path}")
        print(f"Figures in {os.path.join(args.outdir, 'figures')}")
        print(f"CSV results in {os.path.join(args.outdir, 'results')}")


if __name__ == "__main__":
    main()
