"""
test_scheduler.py
-----------------
Tests for the three scheduling algorithms.

The expected timelines and averages below were worked out by hand. The Round
Robin tests also compare the implementation with a second, independent
simulation that runs the CPU one time unit at a time.

Run with:  python test_scheduler.py
"""

import unittest

import examples
from scheduler import Process, fcfs, sjn, round_robin


def tick_round_robin(processes, quantum):
    """Independent Round Robin simulation, one time unit per step.

    Used only to cross-check round_robin(). Returns the blocks without idle
    time, and the completion time of every process.
    """
    order = sorted(processes, key=lambda p: p.arrival)
    remaining = {p.name: p.burst for p in order}
    queue, blocks, completion = [], [], {}
    time = 0
    i = 0

    while i < len(order) and order[i].arrival <= time:
        queue.append(order[i])
        i += 1

    while queue or i < len(order):
        if not queue:
            time = order[i].arrival
            while i < len(order) and order[i].arrival <= time:
                queue.append(order[i])
                i += 1
        p = queue.pop(0)
        start = time
        ran = 0
        while ran < quantum and remaining[p.name] > 0:
            remaining[p.name] -= 1
            time += 1
            ran += 1
        while i < len(order) and order[i].arrival <= time:
            queue.append(order[i])
            i += 1
        blocks.append((p.name, start, time))
        if remaining[p.name] == 0:
            completion[p.name] = time
        else:
            queue.append(p)

    return blocks, completion


def blocks(result):
    """The timeline without the idle blocks."""
    return [block for block in result.timeline if block[0] is not None]


class TestFCFS(unittest.TestCase):
    def test_example_a(self):
        result = fcfs(examples.get("A"))
        # P1 0-8, P2 8-12, P3 12-21, P4 21-26, P5 26-28
        self.assertEqual(blocks(result), [
            ("P1", 0, 8), ("P2", 8, 12), ("P3", 12, 21), ("P4", 21, 26), ("P5", 26, 28)])
        self.assertAlmostEqual(result.average("waiting"), 13.4)
        self.assertAlmostEqual(result.average("turnaround"), 19.0)

    def test_example_b(self):
        result = fcfs(examples.get("B"))
        # P1 0-7, P2 7-11, P3 11-12, P4 12-16, P5 16-19
        self.assertEqual(blocks(result), [
            ("P1", 0, 7), ("P2", 7, 11), ("P3", 11, 12), ("P4", 12, 16), ("P5", 16, 19)])
        self.assertAlmostEqual(result.average("waiting"), 5.4)
        self.assertAlmostEqual(result.average("turnaround"), 9.2)

    def test_idle_time_before_the_first_arrival(self):
        result = fcfs([Process("P1", 5, 3)])
        self.assertEqual(result.timeline[0], (None, 0, 5))
        self.assertEqual(result.makespan, 8)
        self.assertEqual(result.row("P1")["waiting"], 0)


class TestSJN(unittest.TestCase):
    def test_example_a(self):
        result = sjn(examples.get("A"))
        # shortest first: P5(2), P2(4), P4(5), P1(8), P3(9)
        self.assertEqual([block[0] for block in blocks(result)], ["P5", "P2", "P4", "P1", "P3"])
        self.assertAlmostEqual(result.average("waiting"), 7.6)
        self.assertAlmostEqual(result.average("turnaround"), 13.2)

    def test_example_b(self):
        result = sjn(examples.get("B"))
        # P1 0-7, then P3 (1 unit), then P5, then the tie P2/P4 by arrival
        self.assertEqual(blocks(result), [
            ("P1", 0, 7), ("P3", 7, 8), ("P5", 8, 11), ("P2", 11, 15), ("P4", 15, 19)])
        self.assertAlmostEqual(result.average("waiting"), 4.4)

    def test_never_starts_a_process_before_it_arrives(self):
        result = sjn([Process("P1", 0, 10), Process("P2", 9, 1)])
        self.assertEqual(result.row("P2")["start"], 10)


class TestRoundRobin(unittest.TestCase):
    def test_example_a_quantum_3(self):
        result = round_robin(examples.get("A"), 3)
        self.assertEqual(blocks(result), [
            ("P1", 0, 3), ("P2", 3, 6), ("P3", 6, 9), ("P4", 9, 12), ("P5", 12, 14),
            ("P1", 14, 17), ("P2", 17, 18), ("P3", 18, 21), ("P4", 21, 23),
            ("P1", 23, 25), ("P3", 25, 28)])
        self.assertAlmostEqual(result.average("waiting"), 16.0)
        self.assertAlmostEqual(result.average("turnaround"), 21.6)
        self.assertAlmostEqual(result.average("response"), 6.0)

    def test_example_b_quantum_3(self):
        result = round_robin(examples.get("B"), 3)
        self.assertEqual(blocks(result), [
            ("P1", 0, 3), ("P2", 3, 6), ("P1", 6, 9), ("P3", 9, 10), ("P4", 10, 13),
            ("P2", 13, 14), ("P5", 14, 17), ("P1", 17, 18), ("P4", 18, 19)])
        self.assertAlmostEqual(result.average("waiting"), 8.0)

    def test_a_quantum_larger_than_every_burst_is_fcfs(self):
        for key in examples.keys():
            self.assertEqual(blocks(round_robin(examples.get(key), 20)),
                             blocks(fcfs(examples.get(key))))

    def test_matches_the_independent_simulation(self):
        for key in examples.keys():
            for quantum in (1, 2, 3, 4, 7):
                result = round_robin(examples.get(key), quantum)
                expected_blocks, completion = tick_round_robin(examples.get(key), quantum)
                self.assertEqual(blocks(result), expected_blocks,
                                 msg=f"example {key}, quantum {quantum}")
                for name, finished in completion.items():
                    self.assertEqual(result.row(name)["completion"], finished)

    def test_rejects_a_quantum_of_zero(self):
        with self.assertRaises(ValueError):
            round_robin(examples.get("A"), 0)


class TestMetrics(unittest.TestCase):
    def test_the_definitions_hold(self):
        for result in (fcfs(examples.get("B")), sjn(examples.get("B")),
                       round_robin(examples.get("B"), 3)):
            for row in result.rows:
                self.assertEqual(row["turnaround"], row["completion"] - row["arrival"])
                self.assertEqual(row["waiting"], row["turnaround"] - row["burst"])
                self.assertEqual(row["response"], row["start"] - row["arrival"])

    def test_utilization_counts_idle_time(self):
        result = fcfs([Process("P1", 0, 4), Process("P2", 20, 3)])
        self.assertEqual(result.makespan, 23)
        self.assertAlmostEqual(result.utilization, 100.0 * 7 / 23)


if __name__ == "__main__":
    unittest.main(verbosity=2)
