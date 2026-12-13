"""
test_scheduler.py
-----------------
Tests for the three scheduling algorithms.

The expected values below were worked out by hand (see the report, section
"Verification"). The Round Robin test compares the implementation with a second,
independent simulation that runs the CPU one time unit at a time.

Run with:  python test_scheduler.py
"""

import unittest

import samples
from scheduler import Process, fcfs, sjn, round_robin


def tick_round_robin(processes, quantum):
    """Independent Round Robin simulation, one time unit per step.

    Used only to cross-check round_robin(). It returns the same structure:
    a list of (pid, start, end) blocks and a completion time per pid.
    """
    ordered = sorted(processes, key=lambda p: (p.arrival, p.pid))
    remaining = {p.pid: p.burst for p in ordered}
    queue = []
    blocks = []
    completion = {}
    time = 0
    i = 0
    n = len(ordered)

    while i < n and ordered[i].arrival <= 0:
        queue.append(ordered[i])
        i += 1

    while queue or i < n:
        if not queue:
            time = ordered[i].arrival
            while i < n and ordered[i].arrival <= time:
                queue.append(ordered[i])
                i += 1
        p = queue.pop(0)
        start = time
        ran = 0
        while ran < quantum and remaining[p.pid] > 0:
            remaining[p.pid] -= 1
            time += 1
            ran += 1
        while i < n and ordered[i].arrival <= time:
            queue.append(ordered[i])
            i += 1
        blocks.append((p.pid, start, time))
        if remaining[p.pid] == 0:
            completion[p.pid] = time
        else:
            queue.append(p)

    return blocks, completion


class TestFCFS(unittest.TestCase):
    def test_example_a(self):
        result = fcfs(samples.get("A"))
        # P1 0-8, P2 8-12, P3 12-21, P4 21-26, P5 26-28
        self.assertEqual(
            [(s.pid, s.start, s.end) for s in result.timeline],
            [(1, 0, 8), (2, 8, 12), (3, 12, 21), (4, 21, 26), (5, 26, 28)],
        )
        self.assertAlmostEqual(result.avg_waiting, 13.4)
        self.assertAlmostEqual(result.avg_turnaround, 19.0)

    def test_example_b(self):
        result = fcfs(samples.get("B"))
        # P1 0-7, P2 7-11, P3 11-12, P4 12-16, P5 16-19
        self.assertEqual(result.makespan, 19)
        self.assertEqual(result.row_for(2)["completion"], 11)
        self.assertAlmostEqual(result.avg_waiting, 5.4)
        self.assertAlmostEqual(result.avg_turnaround, 9.2)

    def test_idle_block_in_example_c(self):
        result = fcfs(samples.get("C"))
        idle = [(s.start, s.end) for s in result.timeline if s.pid is None]
        self.assertEqual(idle, [(12, 20)])
        self.assertAlmostEqual(result.cpu_utilization, 68.0)

    def test_idle_time_before_first_arrival(self):
        procs = [Process(1, "P1", 5, 3)]
        result = fcfs(procs)
        self.assertEqual(result.timeline[0].pid, None)
        self.assertEqual(result.makespan, 8)
        self.assertEqual(result.row_for(1)["waiting"], 0)


class TestSJN(unittest.TestCase):
    def test_example_a(self):
        result = sjn(samples.get("A"))
        # shortest first: P5(2), P2(4), P4(5), P1(8), P3(9)
        self.assertEqual(
            [s.pid for s in result.timeline], [5, 2, 4, 1, 3]
        )
        self.assertAlmostEqual(result.avg_waiting, 7.6)
        # completions 2, 6, 11, 19, 28 -> turnaround 2, 6, 11, 19, 28
        self.assertAlmostEqual(result.avg_turnaround, 13.2)

    def test_example_b(self):
        result = sjn(samples.get("B"))
        # P1 0-7, then P3(1), then P5 which has arrived and has burst 3,
        # then the tie between P2 and P4 is broken by arrival time
        self.assertEqual(
            [(s.pid, s.start, s.end) for s in result.timeline],
            [(1, 0, 7), (3, 7, 8), (5, 8, 11), (2, 11, 15), (4, 15, 19)],
        )
        # waiting times 0, 9, 3, 10, 0
        self.assertAlmostEqual(result.avg_waiting, 4.4)

    def test_does_not_start_a_process_before_it_arrives(self):
        procs = [Process(1, "P1", 0, 10), Process(2, "P2", 9, 1)]
        result = sjn(procs)
        self.assertEqual(result.timeline[0].pid, 1)
        self.assertEqual(result.row_for(2)["start"], 10)


class TestRoundRobin(unittest.TestCase):
    def test_quantum_larger_than_every_burst_is_fcfs(self):
        procs = samples.get("A")
        rr = round_robin(procs, 20)
        f = fcfs(procs)
        self.assertEqual([s.pid for s in rr.timeline], [s.pid for s in f.timeline])
        self.assertAlmostEqual(rr.avg_waiting, f.avg_waiting)

    def test_matches_independent_simulation(self):
        for key in samples.keys():
            for q in (1, 2, 3, 4, 7):
                procs = samples.get(key)
                result = round_robin(procs, q)
                blocks, completion = tick_round_robin(procs, q)
                # the tick simulation does not record idle blocks, so they are
                # left out of the comparison
                self.assertEqual(
                    [(s.pid, s.start, s.end) for s in result.timeline if s.pid is not None],
                    blocks,
                    msg=f"dataset {key}, quantum {q}",
                )
                for pid, done in completion.items():
                    self.assertEqual(result.row_for(pid)["completion"], done)

    def test_example_a_quantum_3(self):
        result = round_robin(samples.get("A"), 3)
        # P1 0-3, P2 3-6, P3 6-9, P4 9-12, P5 12-14, P1 14-17, P2 17-18,
        # P3 18-21, P4 21-23, P1 23-25, P3 25-28
        self.assertEqual(result.makespan, 28)
        self.assertEqual(
            [(s.pid, s.start, s.end) for s in result.timeline],
            [
                (1, 0, 3), (2, 3, 6), (3, 6, 9), (4, 9, 12), (5, 12, 14),
                (1, 14, 17), (2, 17, 18), (3, 18, 21), (4, 21, 23),
                (1, 23, 25), (3, 25, 28),
            ],
        )

    def test_rejects_bad_quantum(self):
        with self.assertRaises(ValueError):
            round_robin(samples.get("A"), 0)


class TestMetrics(unittest.TestCase):
    def test_turnaround_and_waiting_relationship(self):
        for result in (
            fcfs(samples.get("B")),
            sjn(samples.get("B")),
            round_robin(samples.get("B"), 3),
        ):
            for row in result.rows:
                self.assertEqual(
                    row["turnaround"], row["completion"] - row["arrival"]
                )
                self.assertEqual(row["waiting"], row["turnaround"] - row["burst"])

    def test_cpu_utilization_ignores_idle_time(self):
        result = fcfs([Process(1, "P1", 4, 6)])
        self.assertAlmostEqual(result.cpu_utilization, 60.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
