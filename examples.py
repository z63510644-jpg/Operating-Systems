"""
examples.py
-----------
The two example workloads used by the command line demo and the dashboard.

    A  every process arrives at time 0  -> the algorithms differ only in the
                                           order they pick the processes
    B  staggered arrivals               -> the ready queue grows and shrinks

Each process is Process(name, arrival, burst).
"""

from scheduler import Process

EXAMPLES = {
    "A": {
        "title": "Example A - all processes arrive together",
        "description": (
            "Five processes released at time 0. There is no idle time, so the "
            "only difference between the algorithms is the order they run in."
        ),
        "processes": [
            Process("P1", 0, 8),
            Process("P2", 0, 4),
            Process("P3", 0, 9),
            Process("P4", 0, 5),
            Process("P5", 0, 2),
        ],
    },
    "B": {
        "title": "Example B - staggered arrivals",
        "description": (
            "Five processes that arrive at different times, so the ready queue "
            "grows while the simulation runs and the algorithms see different "
            "sets of ready processes."
        ),
        "processes": [
            Process("P1", 0, 7),
            Process("P2", 2, 4),
            Process("P3", 4, 1),
            Process("P4", 5, 4),
            Process("P5", 8, 3),
        ],
    },
}

DEFAULT_QUANTUM = 3


def keys():
    return list(EXAMPLES.keys())


def get(key):
    """The process list of one example, by key ("A" or "B")."""
    return list(EXAMPLES[key.upper()]["processes"])
