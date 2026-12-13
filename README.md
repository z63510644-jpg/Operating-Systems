# Process Scheduling Simulator

Operating Systems course project: simulate three CPU scheduling algorithms on the same set of
processes and compare them by waiting time and turnaround time.

* **FCFS** - First Come First Serve
* **SJN** - Shortest Job Next (non-preemptive)
* **Round Robin** - with a configurable time quantum

The program prints the metrics and the Gantt chart of every algorithm, saves the results as CSV
files, draws the figures and builds an HTML dashboard.

## Live dashboard

https://ziadomara07-os-process-scheduler.static.hf.space/

## The dashboard

`output/dashboard.html` is the finished dashboard: every example, every algorithm, Gantt charts,
per-process metrics and the comparison charts. It is a single self-contained file with the figures
embedded, so it opens in any browser without a server. The hosted copy is linked above.

## Requirements

* Python 3.9 or newer
* matplotlib (`pip install matplotlib`)

## How to run

```bash
# every example, every algorithm, then rebuild the dashboard
python main.py

# one example only
python main.py --dataset B

# one algorithm with a different quantum
python main.py --algorithm rr --quantum 4

# text output only, no figures
python main.py --no-figures

# the tests
python test_scheduler.py
```

Then open `output/dashboard.html`.

## Files

| File | What it does |
| --- | --- |
| `scheduler.py` | The simulation: `Process`, `Segment`, `Result`, and the three algorithms. |
| `samples.py` | The three example workloads and the quantums used in the study. |
| `main.py` | Command line entry point, printing, CSV output, and calls to the other modules. |
| `charts.py` | The matplotlib figures. |
| `dashboard.py` | Builds the single file HTML dashboard. |
| `test_scheduler.py` | Unit tests, including a second Round Robin simulation used as a cross-check. |
| `example_A.csv`, `example_B.csv`, `example_C.csv` | The metrics of every process, per algorithm. |

## The metrics

For a process with arrival time A and burst time B:

* completion time C - when it finishes
* turnaround time = C - A
* waiting time = turnaround - B
* response time = first start - A

The program also reports CPU utilization and the number of dispatches.

## The examples

| Data set | Processes (arrival, burst) | What it shows |
| --- | --- | --- |
| A | P1(0,8) P2(0,4) P3(0,9) P4(0,5) P5(0,2) | all processes arrive together: pure comparison of the selection rules |
| B | P1(0,7) P2(2,4) P3(4,1) P4(5,4) P5(8,3) | staggered arrivals: the ready queue changes size; used for the quantum study |
| C | P1(0,4) P2(2,6) P3(3,2) P4(20,3) P5(21,2) | a long gap in the load: idle time, utilization below 100% |

Round Robin uses q = 3 by default.

## Results at a glance

Example A (time units):

| Algorithm | Avg waiting | Avg turnaround | Avg response | Dispatches |
| --- | --- | --- | --- | --- |
| FCFS | 13.40 | 19.00 | 13.40 | 5 |
| SJN | 7.60 | 13.20 | 7.60 | 5 |
| RR (q=3) | 16.00 | 21.60 | 6.00 | 11 |

SJN gives the best averages, Round Robin the best response time, and FCFS the convoy effect: the
short process P5 waits 26 units because it arrived last.

## Checking the results

`python test_scheduler.py` runs twelve tests:

* hand-computed timelines for FCFS, SJN and Round Robin on Examples A and B
* an independent Round Robin simulation that runs one time unit at a time; both versions must
  produce identical blocks for q = 1, 2, 3, 4 and 7
* the invariants: every process receives exactly its burst, the CPU is never given more time than
  the bursts add up to, turnaround and waiting agree with their definitions
* edge cases: a quantum larger than every burst must reproduce FCFS, an idle CPU must not add
  waiting time, a quantum of zero must be rejected

## Note on the assumptions

One CPU, no I/O bursts, no priorities, burst times known in advance, integer time units and
context switches that cost nothing. These are the usual assumptions of a first course in
operating systems.
