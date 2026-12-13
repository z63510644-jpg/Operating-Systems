/*
scheduler.js
------------
The three CPU scheduling algorithms, in JavaScript, so the dashboard can run
them in the browser. They follow exactly the same rules as scheduler.py:

    FCFS  First Come First Serve - the process that arrives first runs first
    SJN   Shortest Job Next      - the shortest ready process runs next
    RR    Round Robin            - every process gets the CPU for one quantum

A process is a plain object:  { name, arrival, burst }
A result is:                  { algorithm, quantum, rows, timeline }

    rows      one object of metrics per process, in the order they were given
    timeline  [{ name, start, end }], name is null while the CPU is idle

The metrics are the textbook ones:

    completion  the time the process finished
    turnaround  completion - arrival
    waiting     turnaround - burst    (time spent waiting in the ready queue)
    response    first start - arrival
*/

const DEFAULT_QUANTUM = 3;

/* The processes sorted by arrival time. The sort is stable, so processes that
   arrive together keep the order they were typed in. */
function byArrival(processes) {
  return processes
    .map((p, i) => ({ p, i }))
    .sort((a, b) => a.p.arrival - b.p.arrival || a.i - b.i)
    .map((x) => x.p);
}

function metrics(p, start, completion) {
  const turnaround = completion - p.arrival;
  return {
    name: p.name,
    arrival: p.arrival,
    burst: p.burst,
    start: start,
    completion: completion,
    turnaround: turnaround,
    waiting: turnaround - p.burst,
    response: start - p.arrival,
  };
}

function makeResult(algorithm, processes, rows, timeline, quantum) {
  const rank = new Map(processes.map((p, i) => [p.name, i]));
  rows.sort((a, b) => rank.get(a.name) - rank.get(b.name));
  return {
    algorithm: algorithm,
    quantum: quantum === undefined ? null : quantum,
    rows: rows,
    timeline: timeline,
  };
}

function label(result) {
  return result.quantum === null ? result.algorithm : result.algorithm + " (q=" + result.quantum + ")";
}

/* The time the last process finished. */
function makespan(result) {
  return result.timeline.length ? result.timeline[result.timeline.length - 1].end : 0;
}

/* Time the CPU was doing work. */
function busy(result) {
  let total = 0;
  for (const block of result.timeline) {
    if (block.name !== null) total += block.end - block.start;
  }
  return total;
}

/* Percentage of the makespan during which the CPU was busy. */
function utilization(result) {
  const span = makespan(result);
  return span ? (100 * busy(result)) / span : 0;
}

/* The mean of one metric over all processes. */
function average(result, metric) {
  let total = 0;
  for (const row of result.rows) total += row[metric];
  return total / result.rows.length;
}

function fcfs(processes) {
  const rows = [];
  const timeline = [];
  let time = 0;

  for (const p of byArrival(processes)) {
    if (time < p.arrival) {                       // nothing to run yet
      timeline.push({ name: null, start: time, end: p.arrival });
      time = p.arrival;
    }
    rows.push(metrics(p, time, time + p.burst));
    timeline.push({ name: p.name, start: time, end: time + p.burst });
    time += p.burst;
  }

  return makeResult("FCFS", processes, rows, timeline);
}

function sjn(processes) {
  const pending = byArrival(processes);
  const rows = [];
  const timeline = [];
  let time = 0;

  while (pending.length) {
    const ready = pending.filter((p) => p.arrival <= time);
    if (!ready.length) {                          // wait for the next arrival
      timeline.push({ name: null, start: time, end: pending[0].arrival });
      time = pending[0].arrival;
      continue;
    }

    // the shortest burst wins; a tie goes to the process that arrived first
    let pick = 0;
    for (let i = 1; i < ready.length; i++) {
      if (ready[i].burst < ready[pick].burst) pick = i;
    }
    const p = ready[pick];
    pending.splice(pending.indexOf(p), 1);

    rows.push(metrics(p, time, time + p.burst));
    timeline.push({ name: p.name, start: time, end: time + p.burst });
    time += p.burst;
  }

  return makeResult("SJN", processes, rows, timeline);
}

function roundRobin(processes, quantum) {
  if (!(quantum > 0)) throw new Error("the time quantum must be greater than zero");

  const order = byArrival(processes);
  const remaining = new Map(processes.map((p) => [p.name, p.burst]));
  const firstStart = new Map();
  const rows = [];
  const timeline = [];
  const queue = [];
  let time = 0;
  let i = 0;                                     // next process that has not arrived

  while (i < order.length && order[i].arrival <= time) {
    queue.push(order[i]);
    i++;
  }

  while (queue.length || i < order.length) {
    if (!queue.length) {                         // ready queue empty: jump to the next arrival
      timeline.push({ name: null, start: time, end: order[i].arrival });
      time = order[i].arrival;
      while (i < order.length && order[i].arrival <= time) {
        queue.push(order[i]);
        i++;
      }
    }

    const p = queue.shift();
    if (!firstStart.has(p.name)) firstStart.set(p.name, time);

    const run = Math.min(quantum, remaining.get(p.name));
    timeline.push({ name: p.name, start: time, end: time + run });
    time += run;
    remaining.set(p.name, remaining.get(p.name) - run);

    // processes that arrived during this slice enter the queue first
    while (i < order.length && order[i].arrival <= time) {
      queue.push(order[i]);
      i++;
    }

    if (remaining.get(p.name) > 0) queue.push(p); // not finished: back of the queue
    else rows.push(metrics(p, firstStart.get(p.name), time));
  }

  return makeResult("RR", processes, rows, timeline, quantum);
}

/* Run one algorithm by name: "fcfs", "sjn" or "rr". */
function run(processes, algorithm, quantum) {
  if (algorithm === "fcfs") return fcfs(processes);
  if (algorithm === "sjn") return sjn(processes);
  if (algorithm === "rr") return roundRobin(processes, quantum === undefined ? DEFAULT_QUANTUM : quantum);
  throw new Error("unknown algorithm: " + algorithm);
}

/* Run the three algorithms on the same processes. */
function compare(processes, quantum) {
  const q = quantum === undefined ? DEFAULT_QUANTUM : quantum;
  return [fcfs(processes), sjn(processes), roundRobin(processes, q)];
}

/* Node (used by the tests) can import the functions; the browser just uses them. */
if (typeof module !== "undefined" && module.exports) {
  module.exports = {
    DEFAULT_QUANTUM, byArrival, fcfs, sjn, roundRobin, run, compare,
    label, makespan, busy, utilization, average,
  };
}
