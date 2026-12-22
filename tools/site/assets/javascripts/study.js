/* LeetCode-Dump study features (zensical.toml extra_javascript), copied into site_src/ by build_site.py.
 *
 * Practice mode: on a note, a toggle in the header row blurs the sections that give the answer away; click a
 *   blurred section to reveal it. The choice is remembered (localStorage).
 * Dry-run stepper: every table under "Dry Run" gets Step / Previous / Next / Show all, one row at a time.
 * Problem lists: tables with a "Problem" column sort by a header click, and a filter box narrows the rows.
 * Runs on every page load, including Zensical's instant navigation (document$).
 */
(function () {
  "use strict";

  var ANSWER_SECTIONS = ["Recognition Signal", "Approach Ladder", "Why It Works", "Dry Run", "Bugs to Watch",
    "Follow-ups & Variations", "Solutions", "Code, line by line", "Approach", "Solution",
    "Dialect Differences", "Traps",
    /* extra sections of the older notes */
    "Common Misconceptions", "Key Takeaways", "Interview Tips", "Complexity", "Edge Cases", "Example Walkthrough",
    "Alternative Data Structures", "Further Notes", "Notes on the First Draft", "More Related Problems"];
  var ANSWER_STARTS = ["Code Snippet", "Test Trace Example", "Decision Guide", "5 Whys", "Alternative: "];
  var PRACTICE_KEY = "nb-practice";

  function headingText(h) {
    return h.textContent.replace(/¶/g, "").trim();
  }

  /* The elements after an h2, up to the next h2. */
  function sectionOf(h2) {
    var out = [];
    for (var el = h2.nextElementSibling; el && el.tagName !== "H2"; el = el.nextElementSibling) {
      out.push(el);
    }
    return out;
  }

  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text) node.textContent = text;
    return node;
  }

  /* ---------- practice mode ---------- */

  function applyPractice(content, on) {
    content.classList.toggle("nb-practice", on);
    var button = content.querySelector(".nb-practice-toggle");
    if (button) {
      button.setAttribute("aria-pressed", on ? "true" : "false");
      button.textContent = on ? "Practice mode: on" : "Practice mode";
    }
  }

  function setupPractice(content) {
    var meta = content.querySelector(".nb-meta > p");
    if (!meta || meta.querySelector(".nb-practice-toggle")) return;
    content.querySelectorAll("h2").forEach(function (h2) {
      var name = headingText(h2);
      var hide = ANSWER_SECTIONS.indexOf(name) !== -1 ||
        ANSWER_STARTS.some(function (start) { return name.indexOf(start) === 0; });
      if (!hide) return;
      var parts = sectionOf(h2);
      parts.forEach(function (part) {
        part.classList.add("nb-hide");
        part.addEventListener("click", function (event) {
          if (!content.classList.contains("nb-practice") || part.classList.contains("nb-shown")) return;
          event.preventDefault();
          event.stopPropagation();
          parts.forEach(function (p) { p.classList.add("nb-shown"); });
        }, true);
      });
    });
    var button = el("button", "nb-practice-toggle", "Practice mode");
    button.type = "button";
    button.title = "Blur the answer sections; click a blurred section to reveal it";
    button.addEventListener("click", function () {
      var on = !content.classList.contains("nb-practice");
      try { localStorage.setItem(PRACTICE_KEY, on ? "1" : "0"); } catch (e) { /* private mode */ }
      content.querySelectorAll(".nb-shown").forEach(function (p) { p.classList.remove("nb-shown"); });
      applyPractice(content, on);
    });
    meta.appendChild(button);
    var stored = "0";
    try { stored = localStorage.getItem(PRACTICE_KEY) || "0"; } catch (e) { /* private mode */ }
    applyPractice(content, stored === "1");
  }

  /* ---------- dry-run stepper ---------- */

  function setupStepper(table) {
    var rows = Array.prototype.slice.call(table.querySelectorAll("tbody tr"));
    if (rows.length < 2 || table.dataset.nbStepper) return;
    table.dataset.nbStepper = "1";
    var bar = el("div", "nb-stepper");
    var start = el("button", "nb-step-start", "Step through");
    var prev = el("button", null, "Previous");
    var next = el("button", null, "Next");
    var all = el("button", null, "Show all");
    var label = el("span", "nb-step-label");
    [start, prev, next, all].forEach(function (b) { b.type = "button"; });
    var step = 0;  /* 0 = every row shown */

    function render() {
      var stepping = step > 0;
      rows.forEach(function (row, i) {
        row.classList.toggle("nb-step-hidden", stepping && i >= step);
        row.classList.toggle("nb-step-current", stepping && i === step - 1);
      });
      start.hidden = stepping;
      prev.hidden = next.hidden = all.hidden = label.hidden = !stepping;
      prev.disabled = step <= 1;
      next.disabled = step >= rows.length;
      label.textContent = "Row " + step + " of " + rows.length;
    }

    start.addEventListener("click", function () { step = 1; render(); next.focus(); });
    prev.addEventListener("click", function () { step = Math.max(1, step - 1); render(); });
    next.addEventListener("click", function () { step = Math.min(rows.length, step + 1); render(); });
    all.addEventListener("click", function () { step = 0; render(); start.focus(); });
    bar.addEventListener("keydown", function (event) {
      if (!step) return;
      if (event.key === "ArrowRight") { next.click(); event.preventDefault(); }
      if (event.key === "ArrowLeft") { prev.click(); event.preventDefault(); }
    });
    [start, label, prev, next, all].forEach(function (b) { bar.appendChild(b); });
    var anchor = table.closest(".md-typeset__scrollwrap") || table;
    anchor.parentNode.insertBefore(bar, anchor);
    render();
  }

  function setupDryRun(content) {
    content.querySelectorAll("h2").forEach(function (h2) {
      if (headingText(h2) !== "Dry Run") return;
      sectionOf(h2).forEach(function (part) {
        (part.tagName === "TABLE" ? [part] : part.querySelectorAll("table")).forEach(setupStepper);
      });
    });
  }

  /* ---------- sortable, filterable problem lists ---------- */

  var DIFFICULTY = { easy: 1, medium: 2, hard: 3 };

  function sortKey(text) {
    var t = text.trim().toLowerCase();
    if (DIFFICULTY[t]) return [0, DIFFICULTY[t]];
    var n = parseFloat(t.replace(/,/g, ""));
    return isNaN(n) || !/^[\d.,\s-]+$/.test(t) ? [1, t] : [0, n];
  }

  function compare(a, b) {
    if (a[0] !== b[0]) return a[0] - b[0];
    return a[1] < b[1] ? -1 : a[1] > b[1] ? 1 : 0;
  }

  function makeSortable(table) {
    var tbody = table.tBodies[0];
    if (!tbody || table.dataset.nbSortable) return;
    table.dataset.nbSortable = "1";
    table.querySelectorAll("thead th").forEach(function (th, col) {
      th.classList.add("nb-sortable");
      th.tabIndex = 0;
      th.setAttribute("aria-sort", "none");
      function sort() {
        var asc = th.getAttribute("aria-sort") !== "ascending";
        table.querySelectorAll("thead th").forEach(function (o) { o.setAttribute("aria-sort", "none"); });
        th.setAttribute("aria-sort", asc ? "ascending" : "descending");
        var rows = Array.prototype.slice.call(tbody.rows);
        rows.sort(function (r1, r2) {
          var c = compare(sortKey(r1.cells[col] ? r1.cells[col].textContent : ""),
                          sortKey(r2.cells[col] ? r2.cells[col].textContent : ""));
          return asc ? c : -c;
        });
        rows.forEach(function (r) { tbody.appendChild(r); });
      }
      th.addEventListener("click", sort);
      th.addEventListener("keydown", function (event) {
        if (event.key === "Enter" || event.key === " ") { sort(); event.preventDefault(); }
      });
    });
  }

  function setupLists(content) {
    var tables = Array.prototype.filter.call(content.querySelectorAll("table"), function (table) {
      return Array.prototype.some.call(table.querySelectorAll("thead th"), function (th) {
        return th.textContent.trim() === "Problem";
      });
    });
    if (!tables.length || content.querySelector(".nb-filter")) return;
    tables.forEach(makeSortable);
    var box = el("div", "nb-filter");
    var input = el("input");
    input.type = "search";
    input.placeholder = "Filter problems: e.g. medium dp, or review";
    input.setAttribute("aria-label", "Filter the problems on this page");
    var count = el("span", "nb-filter-count");
    box.appendChild(input);
    box.appendChild(count);
    var first = tables[0].closest(".md-typeset__scrollwrap") || tables[0];
    first.parentNode.insertBefore(box, first);
    input.addEventListener("input", function () {
      var words = input.value.toLowerCase().split(/\s+/).filter(Boolean);
      var shown = 0, total = 0;
      tables.forEach(function (table) {
        Array.prototype.forEach.call(table.tBodies[0] ? table.tBodies[0].rows : [], function (row) {
          var text = row.textContent.toLowerCase();
          var match = words.every(function (w) { return text.indexOf(w) !== -1; });
          row.hidden = !match;
          total += 1;
          shown += match ? 1 : 0;
        });
      });
      count.textContent = words.length ? shown + " of " + total + " shown" : "";
    });
  }

  function init() {
    var content = document.querySelector(".md-content");
    if (!content) return;
    setupPractice(content);
    setupDryRun(content);
    setupLists(content);
  }

  if (window.document$ && typeof window.document$.subscribe === "function") {
    window.document$.subscribe(init);
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
