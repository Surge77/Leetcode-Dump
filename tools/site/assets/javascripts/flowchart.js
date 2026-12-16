/* "Which algorithm?" on the Practice page: the flowchart from tools/site/flowchart.json, one question at a time,
 * ending at the patterns to try with example notes; and the constraints calculator, which turns the size of the
 * input into the slowest running time that still fits. Loads after practice.js and shares its data loader.
 *
 * The calculator uses the usual rule of thumb: about 10^8 simple steps a second in C++ or Java, about 10^7 in
 * Python, and judges a solution by its steps for the given n.
 */
(function (root) {
  "use strict";

  var RATES = { fast: 1e8, python: 1e7 };
  var ORDERS = [
    { name: "O(log n)", steps: function (n) { return Math.log2(Math.max(n, 2)); }, use: "binary search, math" },
    { name: "O(√n)", steps: function (n) { return Math.sqrt(n); }, use: "divisors, primality" },
    { name: "O(n)", steps: function (n) { return n; }, use: "one pass, two pointers, sliding window, prefix sums, hashing" },
    { name: "O(n log n)", steps: function (n) { return n * Math.log2(Math.max(n, 2)); }, use: "sorting, heaps, binary search per item" },
    { name: "O(n²)", steps: function (n) { return n * n; }, use: "all pairs, 2-D DP" },
    { name: "O(n³)", steps: function (n) { return n * n * n; }, use: "interval DP, Floyd-Warshall" },
    { name: "O(2ⁿ)", steps: function (n) { return Math.pow(2, n); }, use: "all subsets, bitmask DP" },
    { name: "O(n!)", steps: function (n) { var f = 1; for (var i = 2; i <= n && f < 1e300; i++) f *= i; return f; },
      use: "all permutations" }
  ];

  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  /* "10^5", "10⁵", "2×10^5", "1e5", "100,000" -> the number; NaN when it is not a size. */
  function parseSize(text) {
    var t = String(text).replace(/[,_\s]/g, "").replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹]+/g, function (s) {
      return "^" + s.split("").map(function (c) { return "⁰¹²³⁴⁵⁶⁷⁸⁹".indexOf(c); }).join("");
    });
    var m = /^(?:(\d+(?:\.\d+)?)[*×x])?10\^(\d+)$/.exec(t);
    if (m) return (m[1] ? Number(m[1]) : 1) * Math.pow(10, Number(m[2]));
    var n = Number(t);
    return n > 0 && isFinite(n) ? n : NaN;
  }

  /* For each order: its steps for n, and whether that fits in C++/Java and in Python. */
  function budget(n) {
    return ORDERS.map(function (o) {
      var s = o.steps(n);
      return { name: o.name, use: o.use, steps: s, fast: s <= RATES.fast, python: s <= RATES.python };
    });
  }

  /* The slowest order that fits in C++/Java, and the slowest that fits in Python. */
  function aim(n) {
    var rows = budget(n), fast = null, python = null;
    rows.forEach(function (r) { if (r.fast) fast = r; if (r.python) python = r; });
    return { fast: fast, python: python };
  }

  function shortNumber(s) {
    if (!isFinite(s) || s > 1e18) return "far too many";
    if (s < 1000) return String(Math.round(s));
    var e = Math.floor(Math.log10(s));
    return (s / Math.pow(10, e)).toFixed(1).replace(/\.0$/, "") + " × 10^" + e;
  }

  function buildFlow(box, data) {
    var flow = data.flow, trail = [], pat = flow.patterns;
    var crumbs = el("ol", "nb-flow__trail"), stage = el("div", "nb-flow__stage");
    box.textContent = "";
    box.appendChild(crumbs);
    box.appendChild(stage);

    function show(nodeId) {
      var node = flow.nodes[nodeId];
      stage.textContent = "";
      stage.appendChild(el("p", "nb-flow__q", node.q));
      var list = el("div", "nb-flow__answers");
      node.answers.forEach(function (a) {
        var b = el("button", "nb-flow__answer", a.label);
        b.type = "button";
        b.addEventListener("click", function () {
          trail.push({ node: nodeId, label: a.label });
          if (a.next) show(a.next);
          else result(a);
          drawTrail();
        });
        list.appendChild(b);
      });
      stage.appendChild(list);
    }

    function result(a) {
      stage.textContent = "";
      stage.appendChild(el("p", "nb-flow__q", "Try " + a.patterns.map(function (p) { return pat[p].title; }).join(", then ")));
      stage.appendChild(el("p", "nb-flow__say", a.say));
      a.patterns.forEach(function (p) {
        var card = el("div", "nb-flow__card"), head = el("p", "nb-flow__title"), link = el("a", null, pat[p].title);
        link.href = "../" + pat[p].u;
        head.appendChild(link);
        card.appendChild(head);
        card.appendChild(el("p", "nb-flow__cue", pat[p].cue));
        var ex = el("ul");
        pat[p].examples.forEach(function (e) {
          var li = el("li"), l = el("a", null, e.n + ". " + e.t);
          l.href = "../" + e.u;
          li.appendChild(l);
          li.appendChild(document.createTextNode(" · " + e.d));
          ex.appendChild(li);
        });
        card.appendChild(ex);
        stage.appendChild(card);
      });
      var again = el("button", "nb-tb", "Start over");
      again.type = "button";
      again.addEventListener("click", function () { trail = []; drawTrail(); show(flow.start); });
      stage.appendChild(again);
      stage.appendChild(el("p", "nb-flow__say", "Then check the constraints below: the input size says how fast it must be."));
    }

    function drawTrail() {
      crumbs.textContent = "";
      trail.forEach(function (step, i) {
        var li = el("li"), b = el("button", "nb-flow__crumb", step.label);
        b.type = "button";
        b.title = "Go back to: " + flow.nodes[step.node].q;
        b.addEventListener("click", function () { var to = trail[i].node; trail = trail.slice(0, i); drawTrail(); show(to); });
        li.appendChild(b);
        crumbs.appendChild(li);
      });
      crumbs.hidden = !trail.length;
    }

    drawTrail();
    show(flow.start);
  }

  function buildBudget(box) {
    var form = el("p", "nb-budget__form"), input = el("input", "nb-budget__n"), out = el("div", "nb-budget__out");
    input.type = "text";
    input.value = "10^5";
    input.setAttribute("aria-label", "The largest n in the constraints");
    form.appendChild(el("label", null, "Largest n in the constraints: "));
    form.appendChild(input);
    var presets = el("span", "nb-budget__presets");
    ["10", "20", "500", "5000", "10^5", "10^6", "10^9"].forEach(function (p) {
      var b = el("button", "nb-tb", p);
      b.type = "button";
      b.addEventListener("click", function () { input.value = p; draw(); });
      presets.appendChild(b);
    });
    form.appendChild(presets);
    box.textContent = "";
    box.appendChild(form);
    box.appendChild(out);

    function draw() {
      var n = parseSize(input.value);
      out.textContent = "";
      if (isNaN(n)) { out.appendChild(el("p", null, "Type a size such as 2000, 10^5 or 1e9.")); return; }
      var goal = aim(n), say = el("p", "nb-budget__aim");
      say.appendChild(el("strong", null, "Aim for " + (goal.fast ? goal.fast.name : "O(1) or O(log n)") + " or faster. "));
      say.appendChild(document.createTextNode(goal.fast ? "Typical: " + goal.fast.use + "." +
        (goal.python && goal.python.name !== goal.fast.name ? " In Python, " + goal.python.name + " is the safe choice." : "")
        : "Even one pass is too slow: look for a formula or a binary search on the answer."));
      out.appendChild(say);
      var table = el("table"), head = el("tr");
      ["Running time", "Steps for this n", "C++ / Java", "Python", "Typical techniques"].forEach(function (t) {
        head.appendChild(el("th", null, t));
      });
      table.appendChild(head);
      budget(n).forEach(function (r) {
        var tr = el("tr", r.fast ? (r.python ? "nb-budget--ok" : "nb-budget--tight") : "nb-budget--slow");
        [r.name, shortNumber(r.steps), r.fast ? "fits" : "too slow", r.python ? "fits" : "too slow", r.use]
          .forEach(function (t) { tr.appendChild(el("td", null, t)); });
        table.appendChild(tr);
      });
      out.appendChild(table);
      out.appendChild(el("p", "nb-flow__say", "Rule of thumb: about 10^8 simple steps a second in C++ or Java and 10^7 in " +
        "Python. Constant factors and the time limit move the line a little either way."));
    }
    input.addEventListener("input", draw);
    draw();
  }

  function init() {
    document.querySelectorAll(".nb-flow[data-src]").forEach(function (box) {
      if (box.dataset.nbBuilt) return;
      box.dataset.nbBuilt = "1";
      box.textContent = "Loading…";
      var load = root.NBPractice ? root.NBPractice.load : function (src) { return fetch(src).then(function (r) { return r.json(); }); };
      load(box.dataset.src).then(function (data) { buildFlow(box, data); })
        .catch(function () { box.textContent = "The flowchart could not be loaded."; });
    });
    document.querySelectorAll(".nb-budget").forEach(function (box) {
      if (box.dataset.nbBuilt) return;
      box.dataset.nbBuilt = "1";
      buildBudget(box);
    });
  }

  var api = { parseSize: parseSize, budget: budget, aim: aim };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; return; }
  if (root.document$ && typeof root.document$.subscribe === "function") root.document$.subscribe(init);
  else if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})(this);
