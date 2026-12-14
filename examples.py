"""
examples.py
-----------
The two example workloads the project shows.

    A  every process arrives at time 0, so the algorithms differ only in the
       order they pick the processes
    B  staggered arrivals, so the ready queue grows and shrinks while the
       simulation runs

Each process is (name, arrival, burst, priority), where a smaller priority
number means a higher priority.
"""

from scheduler import Process

EXAMPLES = {
    "A": {
        "title": "Example A - short jobs mixed with long ones",
        "processes": [("P1", 0, 7, 3), ("P2", 3, 4, 2), ("P3", 5, 2, 5),
                      ("P4", 9, 6, 1), ("P5", 14, 3, 4)],
    },
    "B": {
        "title": "Example B - two processes arrive together, and the CPU idles",
        "processes": [("P1", 0, 5, 2), ("P2", 6, 9, 1), ("P3", 6, 3, 4),
                      ("P4", 10, 4, 3), ("P5", 18, 2, 5)],
    },
}


def get(key):
    """The processes of one example ("A" or "B") as Process objects."""
    return [Process(name, arrival, burst, priority)
            for name, arrival, burst, priority in EXAMPLES[key]["processes"]]
