/*
page.js
-------
The dashboard itself: the input table, the checks, and the drawing.

scheduler.js does the three algorithms. This file only reads what the user
typed, says what is wrong with it, and writes the tables and the charts.
*/

(function () {
  "use strict";

  const COLOURS = ["#3B6FB6", "#E08A3C", "#4E9E5A", "#C0504D", "#8064A2", "#8C6D4F", "#D46A9F"];
  const WAITING_COLOUR = "#3B6FB6";
  const TURNAROUND_COLOUR = "#E08A3C";

  const rowsBody = document.getElementById("rows");
  const quantumInput = document.getElementById("quantum");
  const messages = document.getElementById("messages");
  const results = document.getElementById("results");

  /* ---------------- the input table ---------------- */

  function addRow(values) {
    values = values || {};
    const tr = document.createElement("tr");
    tr.innerHTML =
      '<td class="idx"></td>' +
      '<td><input class="name" type="text" placeholder="P1"></td>' +
      '<td><input class="arrival" type="text" inputmode="numeric" placeholder="0"></td>' +
      '<td><input class="burst" type="text" inputmode="numeric" placeholder="5"></td>' +
      '<td><button class="remove" type="button" title="Remove this process">&times;</button></td>';
    tr.querySelector(".name").value = values.name || "";
    tr.querySelector(".arrival").value = values.arrival === undefined ? "" : values.arrival;
    tr.querySelector(".burst").value = values.burst === undefined ? "" : values.burst;
    rowsBody.appendChild(tr);
    renumber();
  }

  function renumber() {
    const rows = rowsBody.querySelectorAll("tr");
    for (let i = 0; i < rows.length; i++) {
      rows[i].querySelector(".idx").textContent = i + 1;
      rows[i].querySelector(".name").placeholder = "P" + (i + 1);
    }
  }

  function clearRows(count) {
    rowsBody.innerHTML = "";
    for (let i = 0; i < count; i++) addRow();
  }

  function fillExample(key) {
    const example = EXAMPLES[key];
    rowsBody.innerHTML = "";
    example.processes.forEach((p) => addRow({ name: p.name, arrival: p.arrival, burst: p.burst }));
    quantumInput.value = DEFAULT_QUANTUM;
    render();
  }

  /* ---------------- reading and checking the input ---------------- */

  function wholeNumber(label, text, errors) {
    if (text === "") {
      errors.push(label + " is empty.");
      return null;
    }
    if (/^-\d+$/.test(text)) {
      errors.push(label + " cannot be negative.");
      return null;
    }
    if (!/^\d+$/.test(text)) {
      errors.push(label + ': "' + text + '" is not a whole number.');
      return null;
    }
    return Number(text);
  }

  /* What the user typed, as a process list, plus everything wrong with it. */
  function readWorkload() {
    const processes = [];
    const errors = [];
    const names = new Set();
    let used = 0;

    Array.from(rowsBody.querySelectorAll("tr")).forEach((tr, i) => {
      const name = tr.querySelector(".name").value.trim() || "P" + (i + 1);
      const arrivalText = tr.querySelector(".arrival").value.trim();
      const burstText = tr.querySelector(".burst").value.trim();
      if (arrivalText === "" && burstText === "") return;   // this row is not used

      used++;
      if (names.has(name)) {
        errors.push('Two processes are both called "' + name + '". Give each one its own name.');
      }
      names.add(name);

      const arrival = wholeNumber(name + ": arrival time", arrivalText, errors);
      const burst = wholeNumber(name + ": burst time", burstText, errors);
      if (burst === 0) errors.push(name + ": burst time must be at least 1.");
      if (arrival !== null && burst !== null && burst > 0) {
        processes.push({ name: name, arrival: arrival, burst: burst });
      }
    });

    let quantum = DEFAULT_QUANTUM;
    const quantumText = quantumInput.value.trim();
    if (!/^\d+$/.test(quantumText) || Number(quantumText) < 1) {
      errors.push("The Round Robin quantum must be a whole number of at least 1.");
    } else {
      quantum = Number(quantumText);
    }

    return { processes: processes, quantum: quantum, errors: errors, empty: used === 0 };
  }

  /* ---------------- drawing ---------------- */

  function esc(text) {
    return String(text)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function showMessages(errors) {
    if (!errors.length) {
      messages.innerHTML = "";
      return;
    }
    const items = errors.map((text) => "<li>" + esc(text) + "</li>").join("");
    messages.innerHTML =
      '<div class="card warning"><h2>These need fixing</h2><ul>' + items + "</ul>" +
      '<p class="desc">Nothing is drawn until the input makes sense.</p></div>';
  }

  function barChart(labels, series) {
    const W = 720;
    const H = 300;
    const left = 54;
    const right = 16;
    const top = 26;
    const bottom = 58;
    const plotW = W - left - right;
    const plotH = H - top - bottom;

    let peak = 0;
    series.forEach((s) => s.values.forEach((v) => { if (v > peak) peak = v; }));
    if (peak <= 0) peak = 1;
    const step = Math.max(1, Math.ceil((peak * 1.1) / 4));   // round grid lines, room for the labels
    const ceiling = step * 4;
    const scale = plotH / ceiling;

    const out = ['<svg viewBox="0 0 ' + W + " " + H + '" class="chart" role="img">'];
    for (let line = 0; line < 5; line++) {
      const value = step * line;
      const y = top + plotH - value * scale;
      out.push('<line x1="' + left + '" y1="' + y.toFixed(1) + '" x2="' + (left + plotW) +
               '" y2="' + y.toFixed(1) + '" class="grid"/>');
      out.push('<text x="' + (left - 8) + '" y="' + (y + 4).toFixed(1) +
               '" class="tick" text-anchor="end">' + value + "</text>");
    }

    const groupW = plotW / labels.length;
    const barW = Math.min(64, (groupW * 0.7) / series.length);
    labels.forEach((labelText, group) => {
      const centre = left + groupW * (group + 0.5);
      series.forEach((s, index) => {
        const value = s.values[group];
        const barH = value * scale;
        const x = centre + (index - (series.length - 1) / 2) * barW - barW / 2;
        const y = top + plotH - barH;
        out.push('<rect x="' + x.toFixed(1) + '" y="' + y.toFixed(1) + '" width="' + barW.toFixed(1) +
                 '" height="' + barH.toFixed(1) + '" rx="3" fill="' + s.colour + '"/>');
        out.push('<text x="' + (x + barW / 2).toFixed(1) + '" y="' + (y - 6).toFixed(1) +
                 '" class="value" text-anchor="middle">' + value.toFixed(2) + "</text>");
      });
      out.push('<text x="' + centre.toFixed(1) + '" y="' + (top + plotH + 22) +
               '" class="tick" text-anchor="middle">' + esc(labelText) + "</text>");
    });

    out.push('<line x1="' + left + '" y1="' + (top + plotH) + '" x2="' + (left + plotW) +
             '" y2="' + (top + plotH) + '" class="axis"/>');
    series.forEach((s, index) => {
      const x = left + index * 210;
      const y = H - 14;
      out.push('<rect x="' + x + '" y="' + (y - 10) + '" width="12" height="12" rx="2" fill="' + s.colour + '"/>');
      out.push('<text x="' + (x + 18) + '" y="' + y + '" class="tick">' + esc(s.title) + "</text>");
    });

    out.push("</svg>");
    return out.join("");
  }

  function gantt(result, colours) {
    const span = makespan(result) || 1;
    const blocks = result.timeline.map((block) => {
      const left = (100 * block.start) / span;
      const width = (100 * (block.end - block.start)) / span;
      if (block.name === null) {
        return '<div class="seg idle" style="left:' + left + "%;width:" + width + '%" title="idle ' +
               block.start + " to " + block.end + '">idle</div>';
      }
      const text = width > 4 ? esc(block.name) : "";
      return '<div class="seg" style="left:' + left + "%;width:" + width + "%;background:" +
             colours.get(block.name) + '" title="' + esc(block.name) + ": " + block.start +
             " to " + block.end + '">' + text + "</div>";
    }).join("");

    // one mark per time unit; fitTicks() hides the ones that would overlap
    const every = Math.max(1, Math.ceil(span / 200));
    let ticks = "";
    for (let t = 0; t <= span; t += every) {
      ticks += '<div class="tickmark" style="left:' + (100 * t) / span + '%">' + t + "</div>";
    }

    return '<div class="grow"><div class="glabel">time</div><div class="track">' + blocks + "</div></div>" +
           '<div class="grow"><div class="glabel"></div><div class="ticks axisline" data-span="' + span + '">' +
           ticks + "</div></div>";
  }

  function metricsTable(result) {
    const body = result.rows.map((row) =>
      "<tr><td>" + esc(row.name) + "</td><td>" + row.arrival + "</td><td>" + row.burst +
      "</td><td>" + row.start + "</td><td>" + row.completion + "</td><td>" + row.turnaround +
      "</td><td>" + row.waiting + "</td><td>" + row.response + "</td></tr>").join("");
    const foot = "<tr><td>average</td><td></td><td></td><td></td><td></td><td>" +
      average(result, "turnaround").toFixed(2) + "</td><td>" + average(result, "waiting").toFixed(2) +
      "</td><td>" + average(result, "response").toFixed(2) + "</td></tr>";
    return '<div class="tablewrap"><table><thead><tr><th>Process</th><th>Arrival</th><th>Burst</th>' +
      "<th>Start</th><th>Completion</th><th>Turnaround</th><th>Waiting</th><th>Response</th>" +
      "</tr></thead><tbody>" + body + "</tbody><tfoot>" + foot + "</tfoot></table></div>";
  }

  /* Hide the time marks that would sit on top of each other on a narrow screen. */
  function fitTicks() {
    document.querySelectorAll("#results .ticks").forEach((ticks) => {
      const span = Number(ticks.dataset.span) || 1;
      const width = ticks.clientWidth || 400;
      const perUnit = width / span;
      const step = Math.max(1, Math.ceil(26 / perUnit));
      Array.from(ticks.children).forEach((mark) => {
        mark.style.display = Number(mark.textContent) % step === 0 ? "" : "none";
      });
    });
  }

  function comparisonCard(runs) {
    const chart = '<div class="chartwrap">' + barChart(runs.map(label), [
      { title: "Average waiting time", colour: WAITING_COLOUR, values: runs.map((r) => average(r, "waiting")) },
      { title: "Average turnaround time", colour: TURNAROUND_COLOUR, values: runs.map((r) => average(r, "turnaround")) },
    ]) + "</div>";

    const body = runs.map((r) =>
      "<tr><td>" + esc(label(r)) + "</td><td>" + average(r, "waiting").toFixed(2) + "</td><td>" +
      average(r, "turnaround").toFixed(2) + "</td><td>" + average(r, "response").toFixed(2) +
      "</td><td>" + utilization(r).toFixed(1) + "%</td></tr>").join("");
    const table = '<div class="tablewrap"><table><thead><tr><th>Algorithm</th><th>Average waiting</th>' +
      "<th>Average turnaround</th><th>Average response</th><th>CPU utilization</th></tr></thead><tbody>" +
      body + "</tbody></table></div>";

    return '<div class="card"><h2>Comparison of the three algorithms</h2>' +
      '<p class="desc">The same processes, scheduled three ways, compared by waiting time and turnaround time.</p>' +
      chart + table + "</div>";
  }

  function algorithmCard(result, colours) {
    return '<div class="card"><h2>' + esc(label(result)) + " &middot; Gantt chart</h2>" +
      gantt(result, colours) +
      '<p class="desc">CPU utilization ' + utilization(result).toFixed(1) + "% &middot; makespan " +
      makespan(result) + " time units &middot; " + result.timeline.filter((b) => b.name !== null).length +
      " CPU bursts</p>" +
      "<h3>Process metrics</h3>" + metricsTable(result) + "</div>";
  }

  function emptyState() {
    return '<div class="card empty"><h2>Nothing to schedule yet</h2>' +
      '<p>Type an arrival time and a burst time for each process above, or press ' +
      "<strong>Load example A</strong> to fill in a sample workload. Everything is calculated here " +
      "in the page, so you can change any number and the results follow.</p></div>";
  }

  /* ---------------- putting it together ---------------- */

  function render() {
    const workload = readWorkload();
    showMessages(workload.errors);

    if (workload.empty) {
      results.innerHTML = emptyState();
      return;
    }
    if (workload.errors.length) {
      results.innerHTML = "";
      return;
    }

    const runs = compare(workload.processes, workload.quantum);
    const colours = new Map(workload.processes.map((p, i) => [p.name, COLOURS[i % COLOURS.length]]));
    results.innerHTML = comparisonCard(runs) + runs.map((r) => algorithmCard(r, colours)).join("");
    fitTicks();
  }

  let pending = 0;
  function scheduleRender() {
    window.clearTimeout(pending);
    pending = window.setTimeout(render, 150);      // wait for a pause in the typing
  }

  /* ---------------- the buttons ---------------- */

  document.getElementById("add").addEventListener("click", () => { addRow(); render(); });
  document.getElementById("calculate").addEventListener("click", render);
  document.getElementById("clear").addEventListener("click", () => {
    clearRows(3);
    quantumInput.value = DEFAULT_QUANTUM;
    render();
  });
  document.getElementById("fill-A").addEventListener("click", () => fillExample("A"));
  document.getElementById("fill-B").addEventListener("click", () => fillExample("B"));

  rowsBody.addEventListener("input", scheduleRender);
  rowsBody.addEventListener("click", (event) => {
    if (event.target.classList.contains("remove")) {
      event.target.closest("tr").remove();
      renumber();
      render();
    }
  });
  quantumInput.addEventListener("input", scheduleRender);
  window.addEventListener("resize", scheduleRender);

  /* ---------------- start with an empty table ---------------- */

  clearRows(3);
  render();
})();
