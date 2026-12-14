"""
scheduler.py
------------
The five CPU scheduling algorithms of the project.

    FCFS      First Come First Serve   the process that arrives first runs first
    SJN       Shortest Job Next        the shortest ready process runs next
    SRTN      Shortest Remaining Time  like SJN, but a shorter newcomer preempts
    Priority  Priority                 the highest-priority ready process runs next
    RR        Round Robin              each process gets the CPU for one quantum

An algorithm takes a list of Process and returns a Result:

    rows      one dict of metrics per process, in the order they were given
    timeline  [(name, start, end)], where name is None while the CPU is idle

and the metrics are the textbook ones:

    completion  the time the process finished
    turnaround  completion - arrival
    waiting     turnaround - burst   (the time spent in the ready queue)

A smaller priority number means a higher priority, and Priority is
non-preemptive: once a process starts, it keeps the CPU to its completion.
Ties always go to the earlier arrival, then to the order the processes were
given in, so every run of the same input gives the same numbers.
"""

from collections import deque

DEFAULT_QUANTUM = 3


class Process:
    """One process: a name, the time it arrives, the CPU time it needs, a priority."""

    def __init__(self, name, arrival, burst, priority=0):
        if arrival < 0:
            raise ValueError(f"{name}: the arrival time cannot be negative")
        if burst <= 0:
            raise ValueError(f"{name}: the burst time must be at least 1")
        if priority < 0:
            raise ValueError(f"{name}: the priority cannot be negative")
        self.name = name
        self.arrival = arrival
        self.burst = burst
        self.priority = priority

    def __repr__(self):
        return f"{self.name}(arrival={self.arrival}, burst={self.burst}, priority={self.priority})"


class Result:
    """What one algorithm produced for one set of processes."""

    def __init__(self, algorithm, rows, timeline, quantum=None):
        self.algorithm = algorithm
        self.rows = rows
        self.timeline = timeline
        self.quantum = quantum

    @property
    def label(self):
        """FCFS, SJN, SRTN, Priority, or RR (q=3)."""
        return self.algorithm if self.quantum is None else f"{self.algorithm} (q={self.quantum})"

    def average(self, metric):
        """The mean of one metric over all the processes."""
        return sum(row[metric] for row in self.rows) / len(self.rows)

    @property
    def span(self):
        """From time 0 to the moment the last process finished."""
        return self.timeline[-1][2] if self.timeline else 0

    @property
    def busy_time(self):
        """The time the CPU was running a process, not idle."""
        return sum(end - start for name, start, end in self.timeline if name is not None)

    @property
    def cpu_utilization(self):
        """Busy time over the whole span, as a fraction between 0 and 1."""
        return self.busy_time / self.span if self.span else 0.0

    @property
    def throughput(self):
        """Processes completed per time unit."""
        return len(self.rows) / self.span if self.span else 0.0

    @property
    def context_switches(self):
        """How many times the CPU started a run: the number of runs minus one.

        A run is one unbroken stretch on the CPU, so a process that keeps the
        CPU through several Round Robin quanta is one run, and time spent idle
        still costs a switch when a process comes back.
        """
        runs = sum(1 for name, start, end in self.timeline if name is not None)
        return max(0, runs - 1)


def _row(p, start, completion):
    """The metrics of one process. start is when it first got the CPU."""
    turnaround = completion - p.arrival
    return {
        "name": p.name,
        "arrival": p.arrival,
        "burst": p.burst,
        "priority": p.priority,
        "start": start,
        "completion": completion,
        "turnaround": turnaround,
        "waiting": turnaround - p.burst,
        "response": start - p.arrival,
    }


def _in_input_order(rows, processes):
    """Keep the table rows in the order the processes were given."""
    rank = {p.name: i for i, p in enumerate(processes)}
    return sorted(rows, key=lambda row: rank[row["name"]])


def _merge(timeline):
    """Join the neighbouring slices of one process into a single block."""
    merged = []
    for name, start, end in timeline:
        if end <= start:
            continue
        if merged and merged[-1][0] == name and merged[-1][2] == start:
            merged[-1] = (name, merged[-1][1], end)
        else:
            merged.append((name, start, end))
    return merged


def _by_arrival(processes):
    """By arrival time; sorted() is stable, so equal arrivals keep their order."""
    return sorted(processes, key=lambda p: p.arrival)


def fcfs(processes):
    """First Come First Serve: run in order of arrival, each one to the end."""
    rows, timeline, time = [], [], 0

    for p in _by_arrival(processes):
        if time < p.arrival:                        # nothing to run yet
            timeline.append((None, time, p.arrival))
            time = p.arrival
        rows.append(_row(p, time, time + p.burst))
        timeline.append((p.name, time, time + p.burst))
        time += p.burst

    return Result("FCFS", _in_input_order(rows, processes), timeline)


def sjn(processes):
    """Shortest Job Next: always run the ready process with the smallest burst."""
    pending = _by_arrival(processes)
    rows, timeline, time = [], [], 0

    while pending:
        ready = [p for p in pending if p.arrival <= time]
        if not ready:                               # wait for the next arrival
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


def srtn(processes):
    """Shortest Remaining Time Next: SJN that can be interrupted.

    At every moment the ready process with the least time left runs, so a
    newcomer with a shorter burst takes the CPU away from the running process.
    """
    pending = _by_arrival(processes)
    left = {p.name: p.burst for p in processes}
    first_start = {}
    rows, timeline, time = [], [], 0

    while len(rows) < len(processes):
        ready = [p for p in pending if p.arrival <= time]
        if not ready:                               # wait for the next arrival
            timeline.append((None, time, pending[0].arrival))
            time = pending[0].arrival
            continue

        # the least time left wins; a tie goes to the earlier arrival
        p = min(ready, key=lambda p: (left[p.name], p.arrival))
        first_start.setdefault(p.name, time)

        # run until it finishes or a newcomer arrives that could take over
        later = [q.arrival for q in pending if q.arrival > time]
        stop = time + left[p.name]
        if later:
            stop = min(stop, min(later))

        timeline.append((p.name, time, stop))
        left[p.name] -= stop - time
        time = stop

        if left[p.name] == 0:
            pending.remove(p)
            rows.append(_row(p, first_start[p.name], time))

    return Result("SRTN", _in_input_order(rows, processes), _merge(timeline))


def priority_scheduling(processes):
    """Priority: the ready process with the smallest priority number runs next.

    A smaller number means a higher priority. It is not preemptive: once a
    process starts, it keeps the CPU to its completion.
    """
    pending = _by_arrival(processes)
    rows, timeline, time = [], [], 0

    while pending:
        ready = [p for p in pending if p.arrival <= time]
        if not ready:                               # wait for the next arrival
            timeline.append((None, time, pending[0].arrival))
            time = pending[0].arrival
            continue

        # the best priority wins; a tie goes to the earlier arrival
        p = min(ready, key=lambda p: (p.priority, p.arrival))
        pending.remove(p)
        rows.append(_row(p, time, time + p.burst))
        timeline.append((p.name, time, time + p.burst))
        time += p.burst

    return Result("Priority", _in_input_order(rows, processes), timeline)


def round_robin(processes, quantum=DEFAULT_QUANTUM):
    """Round Robin: one quantum each, then back to the end of the queue."""
    if quantum <= 0:
        raise ValueError("the time quantum must be at least 1")

    order = _by_arrival(processes)
    remaining = {p.name: p.burst for p in processes}
    first_start = {}
    rows, timeline = [], []
    queue = deque()
    time = 0
    i = 0                              # the next process that has not arrived

    while i < len(order) and order[i].arrival <= time:
        queue.append(order[i])
        i += 1

    while queue or i < len(order):
        if not queue:                  # the ready queue is empty: jump to the next arrival
            timeline.append((None, time, order[i].arrival))
            time = order[i].arrival
            while i < len(order) and order[i].arrival <= time:
                queue.append(order[i])
                i += 1

        p = queue.popleft()
        first_start.setdefault(p.name, time)

        run = min(quantum, remaining[p.name])
        timeline.append((p.name, time, time + run))
        time += run
        remaining[p.name] -= run

        # a process that arrives during this slice joins the queue first
        while i < len(order) and order[i].arrival <= time:
            queue.append(order[i])
            i += 1

        if remaining[p.name] > 0:
            queue.append(p)            # not finished: back of the queue
        else:
            rows.append(_row(p, first_start[p.name], time))

    return Result("RR", _in_input_order(rows, processes), _merge(timeline), quantum)


ALGORITHMS = {
    "fcfs": fcfs,
    "sjn": sjn,
    "srtn": srtn,
    "priority": priority_scheduling,
    "rr": round_robin,
}


def compare(processes, quantum=DEFAULT_QUANTUM):
    """Run the five algorithms on the same processes."""
    return [fcfs(processes), sjn(processes), srtn(processes),
            priority_scheduling(processes), round_robin(processes, quantum)]
