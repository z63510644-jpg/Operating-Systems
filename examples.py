"""
examples.py
-----------
The two example workloads the project shows.

    A  every process arrives at time 0, so the algorithms differ only in the
       order they pick the processes
    B  staggered arrivals, so the ready queue grows and shrinks while the
       simulation runs

Each process is (name, arrival, burst).
"""

from scheduler import Process

EXAMPLES = {
    "A": {
        "title": "Example A - all processes arrive together",
        "processes": [("P1", 0, 8), ("P2", 0, 4), ("P3", 0, 9), ("P4", 0, 5), ("P5", 0, 2)],
    },
    "B": {
        "title": "Example B - staggered arrivals",
        "processes": [("P1", 0, 7), ("P2", 2, 4), ("P3", 4, 1), ("P4", 5, 4), ("P5", 8, 3)],
    },
}


def get(key):
    """The processes of one example ("A" or "B") as Process objects."""
    return [Process(name, arrival, burst) for name, arrival, burst in EXAMPLES[key]["processes"]]
