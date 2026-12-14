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
        "title": "Example A - all processes arrive together",
        "processes": [("P1", 0, 8, 3), ("P2", 0, 4, 4), ("P3", 0, 9, 2),
                      ("P4", 0, 5, 5), ("P5", 0, 2, 1)],
    },
    "B": {
        "title": "Example B - staggered arrivals",
        "processes": [("P1", 0, 7, 3), ("P2", 2, 4, 2), ("P3", 4, 1, 5),
                      ("P4", 5, 4, 1), ("P5", 8, 3, 4)],
    },
}


def get(key):
    """The processes of one example ("A" or "B") as Process objects."""
    return [Process(name, arrival, burst, priority)
            for name, arrival, burst, priority in EXAMPLES[key]["processes"]]
