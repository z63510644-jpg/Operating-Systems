# Process Scheduling Simulator

Operating Systems course project, project 2: simulate FCFS, SJN and Round Robin
on the same processes and compare them by waiting time and turnaround time.

**Live dashboard:** https://ziadomara07-os-process-scheduler.static.hf.space/

## The requirements, and where each one is

| # | What the project asks for | Where it is |
| --- | --- | --- |
| 1 | Implement FCFS, SJN and Round Robin | `scheduler.py`: `fcfs()`, `sjn()`, `round_robin()` |
| 2 | Compare them by waiting time and turnaround time | the comparison chart and table at the top of the results; `print_comparison()` in the terminal |
| 3 | Use C, C++, Java or Python | Python 3, standard library only, nothing to install |
| 4 | Show the execution of each algorithm with examples | example A and example B, one press on the page or `--dataset` in the terminal; every algorithm gets its Gantt chart and its metrics table |
| 5 | Graphs of the waiting and turnaround times | the bar chart at the top of the results |
| 6 | A dashboard that shows the scheduling performance | `output/dashboard.html`, and the live copy above |

## How to run

```bash
python main.py                  # both examples, all three algorithms
python main.py --dataset B      # one example
python main.py --algorithm sjn  # one algorithm
python main.py --quantum 4      # another Round Robin time quantum
```

`main.py` prints the metrics table, the averages and the Gantt chart of every
algorithm, then the comparison table, and writes `output/dashboard.html`. Open
that file in any browser: it is complete on its own, with no server and no
internet connection.

## The four files

| File | Its one job | Lines |
| --- | --- | --- |
| `scheduler.py` | `Process`, `Result` and the three algorithms | 168 |
| `examples.py` | the two example workloads | 30 |
| `main.py` | the command line: prints the tables, writes the page | 88 |
| `dashboard.py` | builds the page: the CSS, the HTML and the script | 456 |

The page repeats the same three rules in JavaScript inside `dashboard.py`,
because a page with no server has to calculate in the browser to follow what you
type; the numbers are the same as `scheduler.py`.

## The page

* It opens empty. Type an arrival and a burst for each process; a burst must be
  a whole number of at least 1, and a row with both boxes empty is ignored.
* **Load example A** or **Load example B** fills the table in one press, and
  every number stays editable.
* **Add process**, the **×** on a row and **Clear all** change the list.
* The quantum box sets the Round Robin time quantum (3 by default).
* The results follow as you type: the comparison chart and table, then the
  Gantt chart and the metrics table of each algorithm.
* Anything that cannot be scheduled is reported instead of drawn: an empty or
  zero burst, a negative arrival, a word where a number belongs, two processes
  with the same name, or a quantum below 1.

## The metrics

For a process that arrives at time A and needs B units of CPU time:

* **completion** - the time it finished
* **turnaround** = completion - arrival
* **waiting** = turnaround - burst (the time it spent in the ready queue)

The averages of those two are what the algorithms are compared by.

## The two examples

| Example | Processes (arrival, burst) | What it shows |
| --- | --- | --- |
| A | P1(0,8) P2(0,4) P3(0,9) P4(0,5) P5(0,2) | every process arrives at time 0, so the algorithms differ only in the order they pick |
| B | P1(0,7) P2(2,4) P3(4,1) P4(5,4) P5(8,3) | the processes arrive while the simulation runs, so the ready queue changes |

## The results (time units)

Example A:

| Algorithm | Average waiting | Average turnaround |
| --- | --- | --- |
| FCFS | 13.40 | 19.00 |
| SJN | 7.60 | 13.20 |
| Round Robin (q=3) | 16.00 | 21.60 |

Example B:

| Algorithm | Average waiting | Average turnaround |
| --- | --- | --- |
| FCFS | 5.40 | 9.20 |
| SJN | 4.40 | 8.20 |
| Round Robin (q=3) | 8.00 | 11.80 |

SJN gives the lowest waiting and turnaround time in both examples, and FCFS the
worst: in example A the short process P5 waits 26 units because it is last in
the queue (the convoy effect). Round Robin is between the two, and its waiting
time grows with the number of processes that share the CPU.

## Assumptions

One CPU, no I/O, no priorities, burst times known in advance, whole time units,
and context switches that cost nothing. These are the usual assumptions of a
first course in operating systems.
