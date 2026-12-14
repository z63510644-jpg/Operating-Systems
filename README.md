# Process Scheduling Simulator

Operating Systems course project, project 2: simulate FCFS, SJN, SRTN, Priority and
Round Robin on the same processes and compare them by waiting time and turnaround time.

**Live dashboard:** https://ziadomara07-os-process-scheduler.static.hf.space/

## The requirements, and where each one is

| # | What the project asks for | Where it is |
| --- | --- | --- |
| 1 | Implement the scheduling algorithms | `scheduler.py`: `fcfs()`, `sjn()`, `srtn()`, `priority_scheduling()`, `round_robin()` |
| 2 | Compare them by waiting time and turnaround time | the comparison chart and table in the page; `print_comparison()` in the terminal |
| 3 | Use C, C++, Java or Python | Python 3, standard library only, nothing to install |
| 4 | Show the execution of each algorithm with examples | example A and example B, one press on the page or `--dataset` in the terminal; every algorithm gets its Gantt chart and its metrics table |
| 5 | Graphs of the waiting and turnaround times | the comparison bars in the page, one bar pair per algorithm |
| 6 | A dashboard that shows the scheduling performance | `output/dashboard.html`, and the live copy above |

## The five algorithms

| Algorithm | Rule |
| --- | --- |
| FCFS | the process that arrives first runs first, each one to its completion |
| SJN | the ready process with the smallest burst runs next, to its completion |
| SRTN | like SJN, but a newcomer with less remaining time takes the CPU away |
| Priority | the ready process with the smallest priority number runs next, to its completion |
| Round Robin | each process gets the CPU for one quantum, then goes to the back of the queue |

A smaller priority number means a higher priority. Ties go to the earlier arrival, then to the
order the processes were typed in, so the same input always gives the same numbers.

## How to run

```bash
python main.py                     # both examples, all five algorithms
python main.py --dataset B         # one example
python main.py --algorithm srtn    # one algorithm
python main.py --quantum 4         # another Round Robin time quantum
```

`main.py` prints the metrics table, the averages and the Gantt chart of every algorithm, then the
comparison table, and writes `output/dashboard.html`. Open that file in any browser: it is complete
on its own, with no server and no internet connection.

## The four files

| File | Its one job | Lines |
| --- | --- | --- |
| `scheduler.py` | `Process`, `Result` and the five algorithms | 271 |
| `examples.py` | the two example workloads | 34 |
| `main.py` | the command line: prints the tables, writes the page | 90 |
| `dashboard.py` | builds the page: the CSS, the HTML and the script | 713 |

The page repeats the same five rules in JavaScript inside `dashboard.py`, because a page with no
server has to calculate in the browser to follow what you type; the numbers are the same as
`scheduler.py`, and they were checked against it.

## The page

* It opens empty. Type an arrival, a burst and a priority for each process; a burst must be a
  whole number of at least 1, and a row with both the arrival and the burst empty is ignored.
* **Load example A** or **Load example B** fills the table in one press, and every number stays
  editable.
* **Add process**, the **×** on a row and **Clear all** change the list.
* The quantum box sets the Round Robin time quantum (3 by default).
* The five algorithms stay at the top of the page, each with its average waiting time, so you can
  see all five before you scroll.
* The results follow as you type: the comparison bars, then one Gantt row per algorithm on a shared
  time axis, then the per-process metrics of the algorithm you pick in the strip.
* Every number, bar and Gantt block is drawn from the timeline the page computed a moment earlier.
  Nothing on the page is a stored picture.
* Anything that cannot be scheduled is reported instead of drawn: an empty or zero burst, a
  negative arrival or priority, a word where a number belongs, two processes with the same name, or
  a quantum below 1.

## The metrics

For a process that arrives at time A and needs B units of CPU time:

* **completion** - the time it finished
* **turnaround** = completion - arrival
* **waiting** = turnaround - burst (the time it spent in the ready queue)

The averages of those two are what the algorithms are compared by.

## The two examples

| Example | Processes (arrival, burst, priority) | What it shows |
| --- | --- | --- |
| A | P1(0,8,3) P2(0,4,4) P3(0,9,2) P4(0,5,5) P5(0,2,1) | every process arrives at time 0, so the algorithms differ only in the order they pick |
| B | P1(0,7,3) P2(2,4,2) P3(4,1,5) P4(5,4,1) P5(8,3,4) | the processes arrive while the simulation runs, so the ready queue changes |

## The results (time units)

Example A:

| Algorithm | Average waiting | Average turnaround |
| --- | --- | --- |
| FCFS | 13.40 | 19.00 |
| SJN | 7.60 | 13.20 |
| SRTN | 7.60 | 13.20 |
| Priority | 11.00 | 16.60 |
| Round Robin (q=3) | 16.00 | 21.60 |

Example B:

| Algorithm | Average waiting | Average turnaround |
| --- | --- | --- |
| FCFS | 5.40 | 9.20 |
| SJN | 4.40 | 8.20 |
| SRTN | 3.60 | 7.40 |
| Priority | 6.40 | 10.20 |
| Round Robin (q=3) | 8.00 | 11.80 |

In example A every process is already waiting at time 0, so there is nothing for SRTN to preempt:
it produces exactly the same schedule as SJN. Example B is where they part, because P3 and P4
arrive while P1 is still running.

In example B, SJN gives the lowest average waiting time of the four that do not preempt, SRTN beats
it because it can interrupt P1 as soon as the short P3 arrives, and Round Robin is the worst of the
five because six short slices keep pushing the long process back in the queue. FCFS in example A
shows the convoy effect: the short P5 waits 26 units because it is last in the queue.

## Assumptions

One CPU, no I/O, burst times known in advance, whole time units, and context switches that cost
nothing. Priority is non-preemptive and a smaller number means a higher priority. These are the
usual assumptions of a first course in operating systems.
