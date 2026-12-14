# Process Scheduling Simulator

Operating Systems course project, project 2: simulate FCFS, SJN, SRTN, Priority and
Round Robin on the same processes and compare them by waiting time and turnaround time.

**Live dashboard:** https://ziadomara07-os-process-scheduler.static.hf.space/

## The requirements, and where each one is

| # | What the project asks for | Where it is |
| --- | --- | --- |
| 1 | Implement the scheduling algorithms | `scheduler.py`: `fcfs()`, `sjn()`, `srtn()`, `priority_scheduling()`, `round_robin()` |
| 2 | Compare them by waiting time and turnaround time | the comparison bars and the summary table in the page; `print_comparison()` in the terminal |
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
comparison table with the four timeline measures, and writes `output/dashboard.html`. Open that file
in any browser: it is complete on its own, with no server and no internet connection.

## The four files

| File | Its one job | Lines |
| --- | --- | --- |
| `scheduler.py` | `Process`, `Result` and the five algorithms | 303 |
| `examples.py` | the two example workloads | 34 |
| `main.py` | the command line: prints the tables, writes the page | 96 |
| `dashboard.py` | builds the page: the CSS, the HTML and the script | 847 |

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
* The results follow as you type: the comparison bars and the summary of the four timeline
  measures, then one Gantt row per algorithm on a shared time axis, then the per-process metrics of
  the algorithm you pick in the strip.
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
* **response** = the time it first got the CPU - arrival

And for one run of one algorithm, read off the same timeline:

* **CPU utilization** = the time the CPU was running a process / the whole span, from time 0 to the
  last completion
* **throughput** = processes completed / the whole span, in processes per time unit
* **context switches** = the number of runs minus one, where a run is one unbroken stretch on the
  CPU. A process that keeps the CPU through several Round Robin quanta is one run, and time spent
  idle still costs a switch when a process comes back.

The averages of waiting, turnaround and response are what the algorithms are compared by.

## The two examples

| Example | Processes (arrival, burst, priority) | What it shows |
| --- | --- | --- |
| A | P1(0,8,3) P2(0,4,4) P3(0,9,2) P4(0,5,5) P5(0,2,1) | every process arrives at time 0, so the algorithms differ only in the order they pick |
| B | P1(0,7,3) P2(2,4,2) P3(4,1,5) P4(5,4,1) P5(8,3,4) | the processes arrive while the simulation runs, so the ready queue changes |

## The results (time units)

Example A, span 28:

| Algorithm | Avg waiting | Avg turnaround | Avg response | CPU | Throughput | Switches |
| --- | --- | --- | --- | --- | --- | --- |
| FCFS | 13.40 | 19.00 | 13.40 | 100% | 0.179 | 4 |
| SJN | 7.60 | 13.20 | 7.60 | 100% | 0.179 | 4 |
| SRTN | 7.60 | 13.20 | 7.60 | 100% | 0.179 | 4 |
| Priority | 11.00 | 16.60 | 11.00 | 100% | 0.179 | 4 |
| Round Robin (q=3) | 16.00 | 21.60 | 6.00 | 100% | 0.179 | 10 |

Example B, span 19:

| Algorithm | Avg waiting | Avg turnaround | Avg response | CPU | Throughput | Switches |
| --- | --- | --- | --- | --- | --- | --- |
| FCFS | 5.40 | 9.20 | 5.40 | 100% | 0.263 | 4 |
| SJN | 4.40 | 8.20 | 4.40 | 100% | 0.263 | 4 |
| SRTN | 3.60 | 7.40 | 1.00 | 100% | 0.263 | 6 |
| Priority | 6.40 | 10.20 | 6.40 | 100% | 0.263 | 4 |
| Round Robin (q=3) | 8.00 | 11.80 | 3.40 | 100% | 0.263 | 8 |

In example A every process is already waiting at time 0, so there is nothing for SRTN to preempt:
it produces exactly the same schedule as SJN. Example B is where they part, because P3 and P4
arrive while P1 is still running.

Three things these tables show:

* **Response is not waiting.** In Round Robin the average waiting is the worst of the five (16.00 in
  example A) while the average response is among the best (6.00), because a process gets the CPU
  quickly but is then pushed back in the queue again and again. In FCFS, SJN and Priority, which
  never interrupt, response equals waiting for every process.
* **CPU utilization is 100% in both examples** because no process ever has to wait for work: the
  arrivals and the bursts fill the timeline from 0 to the last completion. Type a gap, such as
  arrivals 0 and 22 with nothing in between, and the figure drops.
* **Round Robin switches the most.** Ten switches in example A against four for the others: every
  quantum boundary is a switch, which is the price of the quick response it buys.

## Assumptions

One CPU, no I/O, burst times known in advance, whole time units, and context switches that cost
nothing (they are counted, not charged to the timeline). Priority is non-preemptive and a smaller
number means a higher priority. These are the usual assumptions of a first course in operating
systems.
