# Process Scheduling Simulator

Operating Systems course project, project 2: simulate three CPU scheduling
algorithms on the same set of processes and compare them by waiting time and
turnaround time.

**Live dashboard:** https://ziadomara07-os-process-scheduler.static.hf.space/

## The requirements, and where each one is

| # | What the project asks for | Where it is |
| --- | --- | --- |
| 1 | Implement FCFS, SJN and Round Robin | `scheduler.py`: `fcfs()`, `sjn()`, `round_robin()` |
| 2 | Compare them by waiting time and turnaround time | the bar chart and the summary table of each example, on the dashboard and in the console |
| 3 | Use C, C++, Java or Python | Python 3, standard library only, no packages to install |
| 4 | Show the execution of each algorithm with examples | two examples, A and B; every algorithm gets a Gantt chart and a table of its processes |
| 5 | Graphs of the waiting and turnaround times | the bar chart at the top of each example, drawn as plain SVG by `dashboard.py` |
| 6 | A dashboard that shows the scheduling performance | `output/dashboard.html`, and the live copy above |

## How to run

```bash
python main.py                  # both examples, all three algorithms
python main.py --dataset B      # one example
python main.py --algorithm sjn  # one algorithm
python main.py --quantum 4      # another Round Robin time quantum
python test_scheduler.py        # the tests
```

Then open `output/dashboard.html` in any browser. The file is complete on its
own: no server, no images, no internet connection.

## The files

| File | What it does |
| --- | --- |
| `scheduler.py` | `Process`, `Result` and the three algorithms. |
| `examples.py` | The two example workloads and the default quantum. |
| `main.py` | Command line: prints the tables, saves the CSV files, builds the dashboard. |
| `dashboard.py` | Builds the single HTML page, including the SVG bar chart and the Gantt charts. |
| `test_scheduler.py` | 13 tests, including a second Round Robin written in a different way. |

## The metrics

For a process that arrives at time A and needs B units of CPU time:

* **completion** - the time it finished
* **turnaround** = completion - arrival
* **waiting** = turnaround - burst (the time it spent in the ready queue)
* **response** = first start - arrival (how long before it got the CPU at all)

The averages of turnaround, waiting and response are what the algorithms are
compared by. The dashboard also shows CPU utilization, which is the share of
the time the CPU was busy: it is below 100% only when every process has arrived
and finished and the CPU has nothing to do.

## The two examples

| Example | Processes (arrival, burst) | What it shows |
| --- | --- | --- |
| A | P1(0,8) P2(0,4) P3(0,9) P4(0,5) P5(0,2) | every process arrives at time 0, so the algorithms differ only in the order they pick |
| B | P1(0,7) P2(2,4) P3(4,1) P4(5,4) P5(8,3) | the processes arrive while the simulation runs, so the ready queue changes |

Round Robin uses a time quantum of 3 by default.

## The results (Example A, time units)

| Algorithm | Average waiting | Average turnaround | Average response |
| --- | --- | --- | --- |
| FCFS | 13.40 | 19.00 | 13.40 |
| SJN | 7.60 | 13.20 | 7.60 |
| Round Robin (q=3) | 16.00 | 21.60 | 6.00 |

SJN gives the lowest waiting and turnaround time, Round Robin the lowest
response time, and FCFS the worst of both: the short process P5 waits 26 units
because it is last in the queue (the convoy effect).

## The tests

`python test_scheduler.py` runs 13 tests:

* the timelines and averages of all three algorithms on both examples, worked
  out by hand
* a second Round Robin simulation that runs the CPU one time unit at a time;
  for quantums 1, 2, 3, 4 and 7 it must produce exactly the same blocks
* a quantum larger than every burst must reproduce FCFS
* the metric definitions and the utilization of a run with idle time
* a quantum of zero is rejected

## Assumptions

One CPU, no I/O, no priorities, burst times known in advance, integer time
units, and context switches that cost nothing. These are the usual assumptions
of a first course in operating systems.
