"""
test_scheduler.py
-----------------
Tests for the three scheduling algorithms and for the dashboard page.

The expected timelines and averages below were worked out by hand. The Round
Robin tests also compare the implementation with a second, independent
simulation that runs the CPU one time unit at a time.

The dashboard calculates in the browser, in scheduler.js, so the last tests
check that the page is still one self contained file and that the JavaScript
gives exactly the same answers as the Python (they need node, and are skipped
when it is not installed).

Run with:  python test_scheduler.py
"""

import json
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

import dashboard
import examples
from scheduler import Process, compare, fcfs, sjn, round_robin

HERE = pathlib.Path(__file__).resolve().parent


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


class TestThePage(unittest.TestCase):
    """The dashboard is one static file: no server, no images, no internet."""

    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        path = os.path.join(cls.folder.name, "dashboard.html")
        dashboard.write_dashboard(path)
        cls.page = pathlib.Path(path).read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_it_is_one_file_that_needs_nothing_else(self):
        self.assertNotIn("<script src", self.page)
        self.assertNotIn("<link", self.page)
        self.assertNotIn("http://", self.page)
        self.assertNotIn("https://", self.page)

    def test_it_carries_the_three_algorithms_and_both_examples(self):
        for function in ("function fcfs", "function sjn", "function roundRobin"):
            self.assertIn(function, self.page)
        for key in examples.keys():
            self.assertIn(f'"{key}": {{', self.page)
            for process in examples.get(key):
                self.assertIn(f'"burst": {process.burst}', self.page)

    def test_it_opens_with_an_empty_table(self):
        self.assertIn('<tbody id="rows"></tbody>', self.page)
        self.assertIn('id="fill-A"', self.page)

    def test_the_default_quantum_matches_examples_py(self):
        self.assertIn(f"const DEFAULT_QUANTUM = {examples.DEFAULT_QUANTUM};", self.page)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestTheJavaScriptAgreesWithPython(unittest.TestCase):
    """The page calculates in JavaScript; it must give the Python answers."""

    HARNESS = """
const scheduler = require(process.argv[2]);
const workloads = JSON.parse(process.argv[3]);
const quantum = Number(process.argv[4]);
const out = {};
for (const key of Object.keys(workloads)) {
  out[key] = scheduler.compare(workloads[key], quantum).map((r) => ({
    label: scheduler.label(r),
    waiting: scheduler.average(r, "waiting"),
    turnaround: scheduler.average(r, "turnaround"),
    response: scheduler.average(r, "response"),
    rows: r.rows,
  }));
}
process.stdout.write(JSON.stringify(out));
"""

    def run_node(self, workloads, quantum):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as handle:
            handle.write(self.HARNESS)
            path = handle.name
        try:
            done = subprocess.run(
                [shutil.which("node"), path, str(HERE / "scheduler.js"),
                 json.dumps(workloads), str(quantum)],
                capture_output=True, text=True, check=True)
        finally:
            os.unlink(path)
        return json.loads(done.stdout)

    def test_both_examples_for_every_quantum(self):
        workloads = {
            key: [{"name": p.name, "arrival": p.arrival, "burst": p.burst} for p in examples.get(key)]
            for key in examples.keys()
        }
        for quantum in (1, 2, 3, 4, 7):
            answer = self.run_node(workloads, quantum)
            for key in examples.keys():
                python = compare(examples.get(key), quantum)
                self.assertEqual(len(answer[key]), len(python))
                for javascript, result in zip(answer[key], python):
                    self.assertEqual(javascript["label"], result.label)
                    self.assertAlmostEqual(javascript["waiting"], result.average("waiting"))
                    self.assertAlmostEqual(javascript["turnaround"], result.average("turnaround"))
                    self.assertAlmostEqual(javascript["response"], result.average("response"))
                    for row, expected in zip(javascript["rows"], result.rows):
                        self.assertEqual(row, expected)

    def test_a_workload_with_idle_time(self):
        workload = [{"name": "P1", "arrival": 5, "burst": 3},
                    {"name": "P2", "arrival": 20, "burst": 1},
                    {"name": "P3", "arrival": 20, "burst": 4}]
        answer = self.run_node({"X": workload}, 2)["X"]
        python = compare([Process(p["name"], p["arrival"], p["burst"]) for p in workload], 2)
        for javascript, result in zip(answer, python):
            self.assertEqual(javascript["label"], result.label)
            self.assertAlmostEqual(javascript["turnaround"], result.average("turnaround"))
            for row, expected in zip(javascript["rows"], result.rows):
                self.assertEqual(row, expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
