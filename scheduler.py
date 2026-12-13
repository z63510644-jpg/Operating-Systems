"""
scheduler.py
------------
Simulation engine for the Process Scheduling Simulator.

Three CPU scheduling algorithms are implemented:

    FCFS  First Come First Serve  - non-preemptive, the order of arrival decides
    SJN   Shortest Job Next       - non-preemptive, shortest burst goes first
    RR    Round Robin             - preemptive, every process gets a time quantum

Each algorithm returns a Result object that holds

    * the Gantt timeline (which process used the CPU, from when, until when)
    * one row of metrics per process

The metrics used everywhere in the project are

    turnaround time = completion time  - arrival time
    waiting time    = turnaround time  - burst time
    response time   = first CPU start  - arrival time

Waiting time is the total time a process spent in the ready queue. It does not
depend on how the algorithm slices the CPU, only on when the process finished.
"""

from collections import deque
from dataclasses import dataclass, field

IDLE = None  # pid used for "the CPU is idle" blocks in the Gantt timeline


@dataclass
class Process:
    """A single process that has to be scheduled."""

    pid: int
    name: str
    arrival: int
    burst: int

    def __post_init__(self):
        if self.arrival < 0:
            raise ValueError(f"{self.name}: arrival time cannot be negative")
        if self.burst <= 0:
            raise ValueError(f"{self.name}: burst time must be greater than zero")

    def __str__(self):
        return f"{self.name}(arrival={self.arrival}, burst={self.burst})"


@dataclass
class Segment:
    """One block of the Gantt chart. pid is None when the CPU is idle."""

    pid: object
    start: int
    end: int

    @property
    def length(self):
        return self.end - self.start


@dataclass
class Result:
    """Everything one algorithm produced for one set of processes."""

    algorithm: str
    quantum: int = None
    rows: list = field(default_factory=list)      # per-process metrics
    timeline: list = field(default_factory=list)  # list of Segment

    # ------------------------------------------------------------------
    # labels
    # ------------------------------------------------------------------
    @property
    def label(self):
        if self.quantum is None:
            return self.algorithm
        return f"{self.algorithm} (q={self.quantum})"

    # ------------------------------------------------------------------
    # aggregate metrics
    # ------------------------------------------------------------------
    @property
    def makespan(self):
        """Time at which the last process finishes."""
        return max((s.end for s in self.timeline), default=0)

    @property
    def busy_time(self):
        return sum(s.length for s in self.timeline if s.pid is not IDLE)

    @property
    def idle_time(self):
        return self.makespan - self.busy_time

    @property
    def cpu_utilization(self):
        """Percentage of the makespan during which the CPU was busy."""
        if self.makespan == 0:
            return 0.0
        return 100.0 * self.busy_time / self.makespan

    @property
    def dispatches(self):
        """How many times a process was put on the CPU."""
        return sum(1 for s in self.timeline if s.pid is not IDLE)

    @property
    def context_switches(self):
        return max(0, self.dispatches - 1)

    def _avg(self, key):
        if not self.rows:
            return 0.0
        return sum(r[key] for r in self.rows) / len(self.rows)

    @property
    def avg_waiting(self):
        return self._avg("waiting")

    @property
    def avg_turnaround(self):
        return self._avg("turnaround")

    @property
    def avg_response(self):
        return self._avg("response")

    def row_for(self, pid):
        for r in self.rows:
            if r["pid"] == pid:
                return r
        return None

    def check(self):
        """Sanity check: every process runs exactly once for its whole burst."""
        for r in self.rows:
            used = sum(s.length for s in self.timeline if s.pid == r["pid"])
            if used != r["burst"]:
                raise AssertionError(
                    f"{self.label}: {r['name']} ran {used} units, burst is {r['burst']}"
                )
        if self.busy_time != sum(r["burst"] for r in self.rows):
            raise AssertionError(f"{self.label}: CPU time does not add up")
        return True


def _row(process, start, completion):
    """Build the metrics row of one process."""
    turnaround = completion - process.arrival
    waiting = turnaround - process.burst
    return {
        "pid": process.pid,
        "name": process.name,
        "arrival": process.arrival,
        "burst": process.burst,
        "start": start,
        "completion": completion,
        "turnaround": turnaround,
        "waiting": waiting,
        "response": start - process.arrival,
    }


# ----------------------------------------------------------------------
# FCFS
# ----------------------------------------------------------------------
def fcfs(processes):
    """First Come First Serve: run processes in order of arrival.

    Non-preemptive: once a process starts it keeps the CPU until it finishes.
    Ties on arrival time are broken by pid.
    """
    ordered = sorted(processes, key=lambda p: (p.arrival, p.pid))
    time = 0
    timeline = []
    rows = []

    for p in ordered:
        if time < p.arrival:                      # CPU has nothing to do
            timeline.append(Segment(IDLE, time, p.arrival))
            time = p.arrival
        start = time
        time += p.burst
        timeline.append(Segment(p.pid, start, time))
        rows.append(_row(p, start, time))

    result = Result("FCFS", None, rows, timeline)
    result.check()
    return result


# ----------------------------------------------------------------------
# SJN
# ----------------------------------------------------------------------
def sjn(processes):
    """Shortest Job Next: always run the ready process with the smallest burst.

    Non-preemptive (also known as SJF without preemption). When the CPU is idle
    because nothing has arrived yet, time jumps to the next arrival.
    Ties on burst time are broken by arrival time, then by pid.
    """
    pending = sorted(processes, key=lambda p: (p.arrival, p.pid))
    finished = set()
    time = 0
    timeline = []
    rows = []

    while len(finished) < len(pending):
        ready = [p for p in pending if p.pid not in finished and p.arrival <= time]

        if not ready:                              # wait for the next arrival
            nxt = min(
                (p for p in pending if p.pid not in finished),
                key=lambda p: p.arrival,
            )
            if nxt.arrival > time:
                timeline.append(Segment(IDLE, time, nxt.arrival))
            time = max(time, nxt.arrival)
            continue

        p = min(ready, key=lambda p: (p.burst, p.arrival, p.pid))
        start = time
        time += p.burst
        timeline.append(Segment(p.pid, start, time))
        rows.append(_row(p, start, time))
        finished.add(p.pid)

    rows.sort(key=lambda r: r["pid"])
    result = Result("SJN", None, rows, timeline)
    result.check()
    return result


# ----------------------------------------------------------------------
# Round Robin
# ----------------------------------------------------------------------
def round_robin(processes, quantum):
    """Round Robin: every ready process runs for at most `quantum` time units.

    A process that is preempted goes back to the tail of the ready queue.
    Processes that arrive during a time slice enter the queue before the
    preempted process, which is the usual convention in textbooks.
    """
    if quantum <= 0:
        raise ValueError("the time quantum must be greater than zero")

    ordered = sorted(processes, key=lambda p: (p.arrival, p.pid))
    remaining = {p.pid: p.burst for p in ordered}
    first_start = {}
    completion = {}
    queue = deque()
    timeline = []

    time = 0
    i = 0
    n = len(ordered)

    while i < n and ordered[i].arrival <= time:    # everyone released at t=0
        queue.append(ordered[i])
        i += 1

    while queue or i < n:
        if not queue:                              # ready queue empty, CPU idle
            nxt = ordered[i].arrival
            if nxt > time:
                timeline.append(Segment(IDLE, time, nxt))
            time = nxt
            while i < n and ordered[i].arrival <= time:
                queue.append(ordered[i])
                i += 1

        p = queue.popleft()
        if p.pid not in first_start:
            first_start[p.pid] = time

        run = min(quantum, remaining[p.pid])
        start = time
        time += run
        remaining[p.pid] -= run
        timeline.append(Segment(p.pid, start, time))

        # arrivals that happened while this process was running
        while i < n and ordered[i].arrival <= time:
            queue.append(ordered[i])
            i += 1

        if remaining[p.pid] > 0:
            queue.append(p)                        # not finished: back of the queue
        else:
            completion[p.pid] = time

    rows = [
        _row(p, first_start[p.pid], completion[p.pid])
        for p in sorted(ordered, key=lambda p: p.pid)
    ]
    result = Result("RR", quantum, rows, timeline)
    result.check()
    return result


# ----------------------------------------------------------------------
# helpers used by main.py and by the dashboard
# ----------------------------------------------------------------------
def run(processes, algorithm, quantum=3):
    """Run one algorithm by name."""
    algorithm = algorithm.lower()
    if algorithm == "fcfs":
        return fcfs(processes)
    if algorithm == "sjn":
        return sjn(processes)
    if algorithm == "rr":
        return round_robin(processes, quantum)
    raise ValueError(f"unknown algorithm: {algorithm}")


def compare(processes, quantum=3):
    """Run the three algorithms on the same processes."""
    return [fcfs(processes), sjn(processes), round_robin(processes, quantum)]


def quantum_study(processes, quantums):
    """Run Round Robin once per time quantum, to study the effect of q."""
    return [round_robin(processes, q) for q in quantums]


def gantt_text(result, width=None):
    """Small ASCII Gantt chart, used in the console output."""
    parts = []
    for seg in result.timeline:
        if seg.pid is IDLE:
            parts.append(f"[idle {seg.start}-{seg.end}]")
        else:
            name = next((r["name"] for r in result.rows if r["pid"] == seg.pid), "?")
            parts.append(f"[{name} {seg.start}-{seg.end}]")
    line = "".join(parts)
    if width and len(line) > width:
        return line[: width - 3] + "..."
    return line
