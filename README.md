# Process Scheduling Simulator

Operating Systems course project, project 2: simulate three CPU scheduling
algorithms on the same set of processes and compare them by waiting time and
turnaround time.

**Live page:** https://ziadomara07-os-process-scheduler.static.hf.space/

The page is a small program: it opens with an empty table, you type the
processes (arrival and burst) and the Round Robin quantum, and it calculates
FCFS, SJN and Round Robin in the browser and draws the results. The two sample
workloads are one press away, and every number can be changed at any time.

## The requirements, and where each one is

| # | What the project asks for | Where it is |
| --- | --- | --- |
| 1 | Implement FCFS, SJN and Round Robin | `scheduler.py` for the command line, `scheduler.js` for the page: `fcfs()`, `sjn()`, `round_robin()` |
| 2 | Compare them by waiting time and turnaround time | the comparison bar chart and the summary table of the page, and `print_summary()` in the console |
| 3 | Use C, C++, Java or Python | Python 3 for the command line, plain JavaScript for the page. No packages to install |
| 4 | Show the execution of each algorithm with examples | two examples, A and B, loaded with one press; every algorithm gets a Gantt chart and a table of its processes |
| 5 | Graphs of the waiting and turnaround times | the grouped bar chart at the top of the results, drawn as SVG |
| 6 | A dashboard that shows the scheduling performance | `output/dashboard.html`, and the live copy above |

## How to run

```bash
python main.py                  # both examples, all three algorithms
python main.py --dataset B      # one example
python main.py --algorithm sjn  # one algorithm
python main.py --quantum 4      # another Round Robin time quantum
python test_scheduler.py        # the tests
```

`main.py` prints the tables and the averages, saves one CSV per example, and
writes `output/dashboard.html`. Open that file in any browser: it is complete
on its own, with no server, no images and no internet connection.

## The files

| File | What it does |
| --- | --- |
| `scheduler.py` | `Process`, `Result` and the three algorithms, for the command line. |
| `scheduler.js` | The same three algorithms for the page, with the same rules. |
| `examples.py` | The two example workloads and the default quantum. |
| `main.py` | Command line: prints the tables, saves the CSV files, writes the page. |
| `dashboard.py` | Builds the page: the CSS, the HTML, and the two scripts above. |
| `page.js` | The page itself: the input table, the checks, the tables and the charts. |
| `test_scheduler.py` | 19 tests, including a second Round Robin and a check that the JavaScript and the Python agree. |

There are two copies of the algorithms on purpose: the page calculates in the
browser so the numbers follow whatever you type, and the command line
calculates in Python so it can print and save them. `test_scheduler.py` runs
both on the same processes and fails if they ever disagree.

## The page

* It opens empty. Type an arrival and a burst for each process; a burst must be
  a whole number of at least 1, and a row with both boxes empty is ignored.
* **Load example A** or **Load example B** fills the table in one press.
  **Add process**, the **×** on a row and **Clear all** change the list.
* The quantum box sets the Round Robin time quantum (3 by default).
* Results update as you type; **Calculate** recalculates on demand.
* Anything that cannot be scheduled is reported instead of drawn: an empty or
  zero burst, a negative arrival, a word where a number belongs, two processes
  with the same name, or a quantum below 1.

## The metrics

For a process that arrives at time A and needs B units of CPU time:

* **completion** - the time it finished
* **turnaround** = completion - arrival
* **waiting** = turnaround - burst (the time it spent in the ready queue)
* **response** = first start - arrival (how long before it got the CPU at all)

The averages of turnaround, waiting and response are what the algorithms are
compared by. The page also shows CPU utilization, the share of the makespan
during which the CPU was busy: it is below 100% only when every process has
arrived and finished and the CPU has nothing to do.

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

`python test_scheduler.py` runs 19 tests:

* the timelines and averages of all three algorithms on both examples, worked
  out by hand
* a second Round Robin simulation that runs the CPU one time unit at a time;
  for quantums 1, 2, 3, 4 and 7 it must produce exactly the same blocks
* a quantum larger than every burst must reproduce FCFS
* the metric definitions and the utilization of a run with idle time
* a quantum of zero is rejected
* the page is one file with no links out, it carries the three algorithms and
  both examples, and it opens with an empty table
* the page's JavaScript gives exactly the same rows as the Python for both
  examples at quantums 1, 2, 3, 4 and 7, and for a workload with idle time
  (these two tests need `node`, and are skipped without it)

## Assumptions

One CPU, no I/O, no priorities, burst times known in advance, whole time units,
and context switches that cost nothing. These are the usual assumptions of a
first course in operating systems.
