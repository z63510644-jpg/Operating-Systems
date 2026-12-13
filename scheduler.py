"""
scheduler.py
------------
The three CPU scheduling algorithms of the project.

    FCFS  First Come First Serve - the process that arrives first runs first
    SJN   Shortest Job Next      - the shortest ready process runs next
    RR    Round Robin            - every process gets the CPU for one quantum

Each algorithm returns a Result that holds

    timeline   [(name, start, end), ...]   name is None while the CPU is idle
    rows       one dict of metrics per process

and the metrics are the textbook ones:

    completion  the time the process finished
    turnaround  completion - arrival
    waiting     turnaround - burst    (time spent waiting in the ready queue)
    response    first start - arrival
"""

from collections import deque

DEFAULT_QUANTUM = 3


class Process:
    """One process: a name, the time it arrives, and the CPU time it needs."""

    def __init__(self, name, arrival, burst):
        if arrival < 0:
            raise ValueError(f"{name}: arrival time cannot be negative")
        if burst <= 0:
            raise ValueError(f"{name}: burst time must be greater than zero")
        self.name = name
        self.arrival = arrival
        self.burst = burst

    def __repr__(self):
        return f"{self.name}(arrival={self.arrival}, burst={self.burst})"


class Result:
    """What one algorithm produced for one set of processes."""

    def __init__(self, algorithm, rows, timeline, quantum=None):
        self.algorithm = algorithm
        self.rows = rows
        self.timeline = timeline
        self.quantum = quantum
        self.check()

    @property
    def label(self):
        return self.algorithm if self.quantum is None else f"{self.algorithm} (q={self.quantum})"

    @property
    def makespan(self):
        """The time the last process finished."""
        return self.timeline[-1][2] if self.timeline else 0

    @property
    def busy(self):
        """Time the CPU was doing work."""
        return sum(end - start for name, start, end in self.timeline if name is not None)

    @property
    def utilization(self):
        """Percentage of the makespan during which the CPU was busy."""
        return 100.0 * self.busy / self.makespan if self.makespan else 0.0

    @property
    def dispatches(self):
        """How many times a process was given the CPU."""
        return sum(1 for name, start, end in self.timeline if name is not None)

    def average(self, metric):
        """The mean of one metric over all processes."""
        return sum(row[metric] for row in self.rows) / len(self.rows)

    def row(self, name):
        return next(row for row in self.rows if row["name"] == name)

    def check(self):
        """Every process must receive exactly its burst time, and nothing more."""
        for row in self.rows:
            given = sum(end - start for name, start, end in self.timeline
                        if name == row["name"])
            if given != row["burst"]:
                raise AssertionError(
                    f"{self.label}: {row['name']} ran {given} units, "
                    f"burst is {row['burst']}"
                )
        if self.busy != sum(row["burst"] for row in self.rows):
            raise AssertionError(f"{self.label}: the CPU time does not add up")
        return True


def _row(process, start, completion):
    """The metrics of one process. start is when it first got the CPU."""
    turnaround = completion - process.arrival
    return {
        "name": process.name,
        "arrival": process.arrival,
        "burst": process.burst,
        "start": start,
        "completion": completion,
        "turnaround": turnaround,
        "waiting": turnaround - process.burst,
        "response": start - process.arrival,
    }


def _in_input_order(rows, processes):
    """Keep the table rows in the same order as the process list."""
    rank = {p.name: i for i, p in enumerate(processes)}
    return sorted(rows, key=lambda row: rank[row["name"]])


def fcfs(processes):
    """First Come First Serve: run in order of arrival, each to the end."""
    rows, timeline, time = [], [], 0

    # sorted() is stable, so processes that arrive together keep their order
    for p in sorted(processes, key=lambda p: p.arrival):
        if time < p.arrival:                       # nothing to run yet
            timeline.append((None, time, p.arrival))
            time = p.arrival
        rows.append(_row(p, time, time + p.burst))
        timeline.append((p.name, time, time + p.burst))
        time += p.burst

    return Result("FCFS", _in_input_order(rows, processes), timeline)


def sjn(processes):
    """Shortest Job Next: always run the ready process with the smallest burst."""
    pending = sorted(processes, key=lambda p: p.arrival)
    rows, timeline, time = [], [], 0

    while pending:
        ready = [p for p in pending if p.arrival <= time]
        if not ready:                              # wait for the next arrival
            timeline.append((None, time, pending[0].arrival))
            time = pending[0].arrival
            continue

        # the shortest burst wins; a tie goes to the earlier arrival
        p = min(ready, key=lambda p: (p.burst, p.arrival))
        pending.remove(p)
        rows.append(_row(p, time, time + p.burst))
        timeline.append((p.name, time, time + p.burst))
        time += p.burst

    return Result("SJN", _in_input_order(rows, processes), timeline)


def round_robin(processes, quantum=DEFAULT_QUANTUM):
    """Round Robin: one quantum each, then back to the end of the queue."""
    if quantum <= 0:
        raise ValueError("the time quantum must be greater than zero")

    order = sorted(processes, key=lambda p: p.arrival)
    remaining = {p.name: p.burst for p in processes}
    first_start = {}
    rows, timeline = [], []
    queue = deque()
    time = 0
    i = 0                                      # next process that has not arrived

    while i < len(order) and order[i].arrival <= time:
        queue.append(order[i])
        i += 1

    while queue or i < len(order):
        if not queue:                          # ready queue empty: jump to the next arrival
            timeline.append((None, time, order[i].arrival))
            time = order[i].arrival
            while i < len(order) and order[i].arrival <= time:
                queue.append(order[i])
                i += 1

        p = queue.popleft()
        if p.name not in first_start:
            first_start[p.name] = time

        run = min(quantum, remaining[p.name])
        timeline.append((p.name, time, time + run))
        time += run
        remaining[p.name] -= run

        # processes that arrived during this slice enter the queue first
        while i < len(order) and order[i].arrival <= time:
            queue.append(order[i])
            i += 1

        if remaining[p.name] > 0:
            queue.append(p)                    # not finished: back of the queue
        else:
            rows.append(_row(p, first_start[p.name], time))

    return Result("RR", _in_input_order(rows, processes), timeline, quantum)


def run(processes, algorithm, quantum=DEFAULT_QUANTUM):
    """Run one algorithm by name: "fcfs", "sjn" or "rr"."""
    algorithm = algorithm.lower()
    if algorithm == "fcfs":
        return fcfs(processes)
    if algorithm == "sjn":
        return sjn(processes)
    if algorithm == "rr":
        return round_robin(processes, quantum)
    raise ValueError(f"unknown algorithm: {algorithm}")


def compare(processes, quantum=DEFAULT_QUANTUM):
    """Run the three algorithms on the same processes."""
    return [fcfs(processes), sjn(processes), round_robin(processes, quantum)]
