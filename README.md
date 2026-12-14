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
| `dashboard.py` | builds the page: the CSS, the HTML and the script | 970 |

The page repeats the same five rules in JavaScript inside `dashboard.py`, because a page with no
server has to calculate in the browser to follow what you type; the numbers are the same as
`scheduler.py`, and they were checked against it.

## The page

* **It opens with three empty rows.** P1, P2 and P3 are already named, and every arrival, burst and
  priority box is blank; nothing is calculated and the five algorithms at the top show a dash. Type
  your own numbers, or press **Load example A** or **Load example B**.
* Type an arrival, a burst and a priority for each process; a burst must be a whole number of at
  least 1, a priority is never assumed (a blank one holds back only the Priority card, with a note
  naming the row, and the other four algorithms still run), and a row with both the arrival and the
  burst empty is ignored.
* **+ Add process**, next to the process table, adds P4, then P5 and so on; the **×** on a row
  removes it, and **Clear all** goes back to the three blank rows.
* The quantum box sets the Round Robin time quantum (3 by default).
* The five algorithms stay at the top of the page, each with its average waiting time, so you can
  see all five before you scroll; pressing one jumps to that algorithm's box.
* The results follow as you type: first the comparison bars for waiting and turnaround, then one
  box per algorithm, and inside each box everything that belongs to that algorithm - its six
  numbers (average waiting, turnaround and response, CPU use, throughput, context switches), its
  own Gantt row, and its own per-process table. There is no axis ruler and no number strip. Inside
  each block the process name sits in the middle, the start time against the block's left edge and
  the end time against its right edge, all taken from that algorithm's own timeline. A gap in the CPU
  is a grey block laid out the same way, with the word idle in the middle and its own two numbers. A block is
  exactly as wide as its own duration on the run's scale and the blocks sit edge to edge, both
  edges coming from the block's own times so the widths always add up to exactly 100% even when a
  chart is split into thousands of pieces. When a
  block is too narrow for all three, its numbers lift to the row above it in the process's colour:
  as two edge numbers when they still fit apart, or as one compact label (idle 0-1, P1 1-3) when
  they do not, so nothing is dropped and two blocks' labels can never collide on a phone.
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
| A | P1(0,7,3) P2(3,4,2) P3(5,2,5) P4(9,6,1) P5(14,3,4) | arrivals spread over 14 units and bursts from 2 to 7, so every algorithm picks a different order |
| B | P1(0,5,2) P2(6,9,1) P3(6,3,4) P4(10,4,3) P5(18,2,5) | two processes arrive together at 6, one arrives while another runs, and the CPU idles between 5 and 6 |

## The results (time units)

Example A, span 22:

| Algorithm | Avg waiting | Avg turnaround | Avg response | CPU | Throughput | Switches |
| --- | --- | --- | --- | --- | --- | --- |
| FCFS | 3.80 | 8.20 | 3.80 | 100% | 0.227 | 4 |
| SJN | 3.40 | 7.80 | 3.40 | 100% | 0.227 | 4 |
| SRTN | 3.00 | 7.40 | 2.40 | 100% | 0.227 | 5 |
| Priority | 4.80 | 9.20 | 4.80 | 100% | 0.227 | 4 |
| Round Robin (q=3) | 5.40 | 9.80 | 1.80 | 100% | 0.227 | 8 |

Example B, span 24:

| Algorithm | Avg waiting | Avg turnaround | Avg response | CPU | Throughput | Switches |
| --- | --- | --- | --- | --- | --- | --- |
| FCFS | 4.20 | 8.80 | 4.20 | 95.8% | 0.208 | 4 |
| SJN | 2.60 | 7.20 | 2.60 | 95.8% | 0.208 | 4 |
| SRTN | 1.80 | 6.40 | 0.60 | 95.8% | 0.208 | 6 |
| Priority | 4.40 | 9.00 | 4.40 | 95.8% | 0.208 | 4 |
| Round Robin (q=3) | 4.40 | 9.00 | 2.20 | 95.8% | 0.208 | 7 |

Four things these tables show:

* **Preemption is what separates SRTN from SJN.** In example A, SRTN gives P5 the CPU at time 14,
  one unit after P4 started, because P5 needs only 3 units against P4's 6; P4 finishes afterwards
  at 22. That interruption is worth 0.40 of average waiting (3.00 against 3.40). In example B it is
  worth more: P4 arrives at 10 while P2 has 5 units left and takes over, and SRTN comes out at 1.80
  against SJN's 2.60.
* **Response is not waiting.** Round Robin in example A has the worst average waiting (5.40) and
  the best average response (1.80): a process gets the CPU almost at once, then goes back in the
  queue again and again. In FCFS, SJN and Priority, which never interrupt, response equals waiting
  for every process.
* **Priority can starve a short job.** In example A the short P3 (2 units) has the lowest priority,
  so Priority runs it last, at 20 to 22, and its average waiting (4.80) is worse than SJN's.
* **CPU utilization is 95.8% in example B and 100% in example A.** The 4.2% is the idle unit
  between P1 finishing at 5 and the pair arriving at 6, and nothing else: both workloads otherwise
  keep the CPU busy from 0 to the last completion.

## Assumptions

One CPU, no I/O, burst times known in advance, whole time units, and context switches that cost
nothing (they are counted, not charged to the timeline). Priority is non-preemptive and a smaller
number means a higher priority. These are the usual assumptions of a first course in operating
systems.
