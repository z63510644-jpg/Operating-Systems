"""
main.py
-------
Run the simulator from the command line.

    python main.py                     both examples, all five algorithms
    python main.py --dataset B         one example
    python main.py --algorithm srtn    one algorithm
    python main.py --quantum 4         another Round Robin time quantum

For each example it prints the metrics table, the averages and the Gantt chart
of every algorithm, then the comparison table, and at the end it writes
output/dashboard.html, the page the browser shows.
"""

import argparse
import os

import dashboard
import examples
from scheduler import ALGORITHMS, DEFAULT_QUANTUM, compare

LINE = "=" * 92


def print_result(result):
    """One algorithm: the metrics table, the averages and the Gantt chart."""
    print(f"\n--- {result.label} " + "-" * (78 - len(result.label)))
    print(f"{'Process':8s}{'Arrival':>9s}{'Burst':>7s}{'Priority':>10s}{'Start':>7s}"
          f"{'Completion':>12s}{'Turnaround':>12s}{'Waiting':>9s}{'Response':>10s}")
    for row in result.rows:
        print(f"{row['name']:8s}{row['arrival']:>9d}{row['burst']:>7d}{row['priority']:>10d}"
              f"{row['start']:>7d}{row['completion']:>12d}{row['turnaround']:>12d}"
              f"{row['waiting']:>9d}{row['response']:>10d}")
    print(f"{'average':8s}{'':9s}{'':7s}{'':10s}{'':7s}{'':12s}"
          f"{result.average('turnaround'):>12.2f}{result.average('waiting'):>9.2f}"
          f"{result.average('response'):>10.2f}")
    print("Gantt: " + " ".join(
        f"[idle {start}-{end}]" if name is None else f"[{name} {start}-{end}]"
        for name, start, end in result.timeline))


def print_comparison(results):
    """The comparison: the averages, plus what the timeline says about the CPU."""
    print(f"\n{'-' * 92}")
    print(f"{'Algorithm':16s}{'Average waiting':>18s}{'Average turnaround':>20s}"
          f"{'Average response':>18s}{'CPU use':>10s}{'Throughput':>12s}{'Switches':>10s}")
    for result in results:
        print(f"{result.label:16s}{result.average('waiting'):>18.2f}"
              f"{result.average('turnaround'):>20.2f}{result.average('response'):>18.2f}"
              f"{100 * result.cpu_utilization:>9.1f}%{result.throughput:>12.3f}"
              f"{result.context_switches:>10d}")
    print(f"{'-' * 92}")
    print(" CPU use is busy time over the whole span, throughput is processes per time unit,")
    print(" and a context switch is counted each time the CPU starts a run.")


def run_example(key, quantum, only):
    """Run the algorithms on one example and print everything."""
    example = examples.EXAMPLES[key]
    processes = examples.get(key)

    print(LINE)
    print(f" {example['title']}")
    print(LINE)
    print(" Processes: " + ", ".join(repr(p) for p in processes))
    print(f" Round Robin time quantum: {quantum}")

    results = [r for r in compare(processes, quantum)
               if only in (None, "all", r.algorithm.lower())]
    for result in results:
        print_result(result)
    print_comparison(results)


def main():
    parser = argparse.ArgumentParser(
        description="Simulate FCFS, SJN, SRTN, Priority and Round Robin CPU scheduling.")
    parser.add_argument("--dataset", default="all", choices=list(examples.EXAMPLES) + ["all"],
                        help="which example to run (default: all)")
    parser.add_argument("--algorithm", default="all", choices=list(ALGORITHMS) + ["all"],
                        help="run a single algorithm (default: all)")
    parser.add_argument("--quantum", type=int, default=DEFAULT_QUANTUM,
                        help="Round Robin time quantum (default: %(default)s)")
    args = parser.parse_args()

    keys = list(examples.EXAMPLES) if args.dataset == "all" else [args.dataset]
    for key in keys:
        run_example(key, args.quantum, args.algorithm)

    path = dashboard.write(os.path.join("output", "dashboard.html"))
    print(f"\nDashboard written to {path}")


if __name__ == "__main__":
    main()
