"""
main.py
-------
Run the simulator from the command line.

    python main.py                     both examples, all three algorithms
    python main.py --dataset B         one example
    python main.py --algorithm rr      one algorithm
    python main.py --quantum 4         a different Round Robin quantum

The run prints the metrics of every process, saves one CSV per example and
writes output/dashboard.html.
"""

import argparse
import csv
import os
from datetime import datetime

import dashboard
import examples
from scheduler import compare

LINE = "=" * 78


def print_result(result):
    """Print one algorithm: the metrics table, the averages and the Gantt chart."""
    print(f"\n--- {result.label} " + "-" * (70 - len(result.label)))
    print(f"{'Process':8s}{'Arrival':>9s}{'Burst':>7s}{'Start':>7s}{'Completion':>12s}"
          f"{'Turnaround':>12s}{'Waiting':>9s}{'Response':>10s}")
    for row in result.rows:
        print(f"{row['name']:8s}{row['arrival']:>9d}{row['burst']:>7d}{row['start']:>7d}"
              f"{row['completion']:>12d}{row['turnaround']:>12d}{row['waiting']:>9d}"
              f"{row['response']:>10d}")
    print(f"{'':8s}{'':9s}{'':7s}{'':7s}{'average':>12s}"
          f"{result.average('turnaround'):>12.2f}{result.average('waiting'):>9.2f}"
          f"{result.average('response'):>10.2f}")
    print(f"CPU utilization {result.utilization:.1f}%   makespan {result.makespan}")
    print("Gantt: " + " ".join(
        f"[idle {start}-{end}]" if name is None else f"[{name} {start}-{end}]"
        for name, start, end in result.timeline
    ))


def print_summary(results):
    """The comparison table of one example."""
    print(f"\n{'-' * 78}")
    print(f"{'Algorithm':16s}{'Avg waiting':>13s}{'Avg turnaround':>16s}{'Avg response':>14s}")
    for result in results:
        print(f"{result.label:16s}{result.average('waiting'):>13.2f}"
              f"{result.average('turnaround'):>16.2f}{result.average('response'):>14.2f}")
    print(f"{'-' * 78}")


def save_csv(results, path):
    """Write the metrics of every algorithm to one CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["algorithm", "quantum", "process", "arrival", "burst", "start",
                         "completion", "turnaround", "waiting", "response"])
        for result in results:
            for row in result.rows:
                writer.writerow([result.algorithm, result.quantum or "", row["name"],
                                 row["arrival"], row["burst"], row["start"], row["completion"],
                                 row["turnaround"], row["waiting"], row["response"]])
    return path


def run_example(key, quantum, outdir, only):
    """Run the algorithms on one example and save its CSV."""
    example = examples.EXAMPLES[key]
    processes = list(example["processes"])

    print(LINE)
    print(f" {example['title']}")
    print(LINE)
    print(" " + example["description"])
    print(" Processes: " + ", ".join(str(p) for p in processes))
    print(f" Round Robin time quantum: {quantum}")

    results = [r for r in compare(processes, quantum) if only in (None, "all", r.algorithm.lower())]
    for result in results:
        print_result(result)
    print_summary(results)

    path = os.path.join(outdir, "results", f"example_{key}.csv")
    save_csv(results, path)

    return {
        "key": key,
        "title": example["title"],
        "description": example["description"],
        "processes": processes,
        "results": results,
    }


def main():
    parser = argparse.ArgumentParser(description="Simulate FCFS, SJN and Round Robin CPU scheduling.")
    parser.add_argument("--dataset", default="all", choices=["A", "B", "all"],
                        help="which example to run (default: all)")
    parser.add_argument("--algorithm", default="all", choices=["fcfs", "sjn", "rr", "all"],
                        help="run a single algorithm (default: all)")
    parser.add_argument("--quantum", type=int, default=examples.DEFAULT_QUANTUM,
                        help="Round Robin time quantum (default: %(default)s)")
    parser.add_argument("--outdir", default="output",
                        help="folder for the dashboard and the CSV files")
    args = parser.parse_args()

    os.makedirs(os.path.join(args.outdir, "results"), exist_ok=True)

    keys = examples.keys() if args.dataset == "all" else [args.dataset]
    built = [run_example(key, args.quantum, args.outdir, args.algorithm) for key in keys]

    path = dashboard.write_dashboard(
        built,
        os.path.join(args.outdir, "dashboard.html"),
        generated_at=datetime.now().strftime("%d %B %Y, %H:%M"),
    )
    print(f"\nDashboard written to {path}")
    print(f"CSV results in {os.path.join(args.outdir, 'results')}")


if __name__ == "__main__":
    main()
