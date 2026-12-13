"""
samples.py
----------
The example process sets used by the demo, by the dashboard and in the report.

Example A has every process arriving at time 0, which shows the difference
between FCFS and SJN very clearly.

Example B has staggered arrivals and idle gaps, which is closer to a real
workload and shows how Round Robin behaves with a ready queue that is not full
from the beginning.
"""

from scheduler import Process

DATASETS = {
    "A": {
        "title": "Example A - all processes arrive together",
        "description": (
            "Five processes released at time 0. No idle time, so the only "
            "difference between the algorithms is the order they run in."
        ),
        "processes": [
            Process(1, "P1", 0, 8),
            Process(2, "P2", 0, 4),
            Process(3, "P3", 0, 9),
            Process(4, "P4", 0, 5),
            Process(5, "P5", 0, 2),
        ],
    },
    "B": {
        "title": "Example B - staggered arrivals",
        "description": (
            "Five processes that arrive at different times, so the ready queue "
            "grows and shrinks while the simulation runs. This is the data set "
            "used for the time quantum study."
        ),
        "processes": [
            Process(1, "P1", 0, 7),
            Process(2, "P2", 2, 4),
            Process(3, "P3", 4, 1),
            Process(4, "P4", 5, 4),
            Process(5, "P5", 8, 3),
        ],
    },
    "C": {
        "title": "Example C - gaps in the load",
        "description": (
            "Five processes with a long gap in the middle. The CPU stays idle "
            "between time 12 and time 20, which is what makes CPU utilization "
            "drop below 100 percent."
        ),
        "processes": [
            Process(1, "P1", 0, 4),
            Process(2, "P2", 2, 6),
            Process(3, "P3", 3, 2),
            Process(4, "P4", 20, 3),
            Process(5, "P5", 21, 2),
        ],
    },
}

# Time quantums used in the quantum study section of the report.
QUANTUMS = [1, 2, 3, 4, 5, 6, 8]

# Default time quantum for Round Robin everywhere in the project.
DEFAULT_QUANTUM = 3


def get(key):
    """Return the process list of a dataset by key ("A" or "B")."""
    return list(DATASETS[key.upper()]["processes"])


def keys():
    return list(DATASETS.keys())
