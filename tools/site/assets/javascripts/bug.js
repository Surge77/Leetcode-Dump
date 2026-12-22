/* Bug replay player (zensical.toml extra_javascript, after trace-draw.js): the `.nb-bugs` box that
 * tools/site/bug_page.py puts at the end of a note's Bugs to Watch section.
 *
 * For each bug (a tab), the correct code and the copy with the bug run side by side on the same input, one step
 * at a time; the changed line is marked green in one and red in the other. Under them, every variable in both
 * runs, the rows that differ marked, and what each run's last line did. "Jump to the split" goes to the first
 * step where the runs differ; the end says how each run finished (a wrong answer, a crash, a loop that never
 * ends). Arrow keys step, space plays, Home restarts.
 */
(function () {
  "use strict";

  var D = window.NBTraceDraw;

  function states(run) {
    var vars = {}, nodes = {}, out = [];
    run.steps.forEach(function (s) {
      vars = Object.assign({}, vars, s.v);
      if (s.n) nodes = Object.assign({}, nodes, s.n);
      out.push({ line: s.l, vars: vars, nodes: nodes });
    });
    out.push({ line: null, vars: vars, nodes: nodes, done: true });
    return out;
  }

  function sayInto(node, lead, text) {
    node.textContent = "";
    node.appendChild(D.el("strong", null, lead));
    String(text || "").split("`").forEach(function (part, i) {
      if (part) node.appendChild(i % 2 ? D.el("code", null, part) : document.createTextNode(part));
    });
  }

  function button(label, text) {
    var b = D.el("button", "nb-tb", text);
    b.type = "button";
    b.title = label;
    b.setAttribute("aria-label", label);
    return b;
  }

  function player(bug, holder) {
    var runs = bug.runs.map(function (run, r) {
      var col = D.el("div", "nb-bug__col nb-bug__col--" + (r ? "bad" : "good"));
      col.appendChild(D.el("p", "nb-bug__label", run.label));
      var code = D.codePanel(run.code);
      code.rows[bug.line - 1].classList.add("nb-bug__changed");
      col.appendChild(code.root);
      var say = D.el("p", "nb-bug__say");
      col.appendChild(say);
      return { data: run, all: states(run), code: code, say: say, col: col };
    });
    var cols = D.el("div", "nb-bug__cols");
    runs.forEach(function (r) { cols.appendChild(r.col); });
    var banner = D.el("p", "nb-bug__banner");
    banner.setAttribute("aria-live", "polite");
    var table = D.el("table", "nb-bug__vars");
    var bar = D.el("div", "nb-trace__bar");
    var restart = button("Restart (Home)", "⏮ Restart"), back = button("Back (Left arrow)", "◀ Back");
    var play = button("Play (Space)", "▶ Play"), fwd = button("Next (Right arrow)", "Next ▶");
    var jump = button("Jump to the split: the first step where the runs differ", "Jump to the split");
    play.classList.add("nb-tb--main");
    var last = Math.max(runs[0].all.length, runs[1].all.length) - 1;
    var scrub = D.el("input", "nb-trace__scrub"), label = D.el("span", "nb-trace__label");
    scrub.type = "range";
    scrub.min = "0";
    scrub.max = String(last);
    scrub.setAttribute("aria-label", "Step");
    [restart, back, play, fwd, jump, scrub, label].forEach(function (n) { bar.appendChild(n); });
    holder.textContent = "";
    [cols, banner, table, bar].forEach(function (n) { holder.appendChild(n); });

    var k = 0, timer = null;
    function at(r) { return r.all[Math.min(k, r.all.length - 1)]; }

    function render() {
      runs.forEach(function (r) {
        var s = at(r);
        r.code.rows.forEach(function (row, i) { row.classList.toggle("nb-tc__line--now", s.line === i + 1); });
        if (s.line) r.code.root.scrollTop = Math.max(0, r.code.rows[s.line - 1].offsetTop - r.code.root.clientHeight / 2);
        var step = Math.min(k, r.all.length - 1);
        if (s.done) sayInto(r.say, r.data.end.indexOf("returns") === 0 ? "Finished: " : "Stopped: it ", r.data.end + ".");
        else if (step === 0) sayInto(r.say, "Start: ", "line " + s.line + " runs first.");
        else sayInto(r.say, "What just happened: ", r.data.say[step]);
      });
      var a = at(runs[0]), b = at(runs[1]);
      var differ = 0;
      table.textContent = "";
      var head = D.el("tr");
      ["Variable", runs[0].data.label, runs[1].data.label].forEach(function (t) { head.appendChild(D.el("th", null, t)); });
      table.appendChild(head);
      Object.keys(Object.assign({}, a.vars, b.vars)).forEach(function (name) {
        var x = name in a.vars ? D.fmt(a.vars[name], a.nodes) : "", y = name in b.vars ? D.fmt(b.vars[name], b.nodes) : "";
        if (x !== y) differ += 1;
        var row = D.el("tr", x !== y ? "nb-bug__diff" : null);
        [name, x, y].forEach(function (t) { row.appendChild(D.el("td", null, t)); });
        table.appendChild(row);
      });
      if (k === last) {
        sayInto(banner, bug.split === last ? "They differ only in the answer. " : "Result: ", "the correct code " +
          runs[0].data.end + "; with the bug it " + runs[1].data.end + ".");
      } else if (k === bug.split) {
        sayInto(banner, "They split here. ", "Until now both runs did the same thing. " + (differ
          ? "Now they hold different values (marked in the table)."
          : "Now they go to different lines next (highlighted in each panel)."));
      } else if (k < bug.split) {
        sayInto(banner, "Same so far. ", "The runs split at step " + bug.split + ". Step on, or jump straight there.");
      } else {
        sayInto(banner, "After the split. ", "Compare what each run does with the values below.");
      }
      banner.classList.toggle("nb-bug__banner--split", k === bug.split);  /* at the end too, when only the answer differs */
      scrub.value = String(k);
      label.textContent = "Step " + k + " of " + last;
      back.disabled = restart.disabled = k === 0;
      fwd.disabled = k === last;
      if (k === last) stop();
    }
    function go(n) { k = Math.max(0, Math.min(last, n)); render(); }
    function stop() { if (timer) clearInterval(timer); timer = null; play.textContent = "▶ Play"; }
    function start() {
      if (k === last) go(0);
      play.textContent = "❚❚ Pause";
      timer = setInterval(function () {
        if (!document.body.contains(holder)) return stop();
        go(k + 1);
        if (k === bug.split) stop();  /* pause where it matters */
      }, 800);
    }
    restart.addEventListener("click", function () { stop(); go(0); });
    back.addEventListener("click", function () { stop(); go(k - 1); });
    fwd.addEventListener("click", function () { stop(); go(k + 1); });
    jump.addEventListener("click", function () { stop(); go(bug.split); });
    play.addEventListener("click", function () { if (timer) stop(); else start(); });
    scrub.addEventListener("input", function () { stop(); go(Number(scrub.value)); });
    render();
    return { keys: { ArrowRight: fwd, ArrowLeft: back, Home: restart, " ": play }, stop: stop };
  }

  function build(box) {
    var data = JSON.parse(box.dataset.bugs);
    var head = D.el("div", "nb-trace__head");
    head.appendChild(D.el("strong", null, "Bug replay"));
    head.appendChild(D.el("span", "nb-trace__src", "the correct code and a copy with one bug, side by side"));
    var tabs = D.el("div", "nb-ct__tabs"), about = D.el("div", "nb-bug__about"), holder = D.el("div");
    box.textContent = "";
    box.tabIndex = 0;
    box.setAttribute("role", "group");
    box.setAttribute("aria-label", "Bug replay");
    [head, tabs, about, holder].forEach(function (n) { box.appendChild(n); });
    var current = null;
    function show(i) {
      var bug = data.bugs[i];
      if (current) current.stop();
      about.textContent = "";
      var what = D.el("p");
      sayInto(what, "The bug: ", "line " + bug.line + " `" + bug.from + "` becomes `" + bug.to + "`.");
      var why = D.el("p", "nb-bug__watch");
      sayInto(why, "From Bugs to Watch: ", bug.watch);
      var input = D.el("p");
      sayInto(input, "Input: ", "`" + bug.input + "`");
      [what, why, input].forEach(function (n) { about.appendChild(n); });
      current = player(bug, holder);
      Array.prototype.forEach.call(tabs.children, function (t, j) { t.setAttribute("aria-pressed", String(i === j)); });
    }
    data.bugs.forEach(function (bug, i) {
      var t = D.el("button", "nb-tb nb-ct__tab", "Bug " + (i + 1) + ": line " + bug.line);
      t.type = "button";
      t.addEventListener("click", function () { show(i); });
      tabs.appendChild(t);
    });
    box.addEventListener("keydown", function (event) {
      if (event.target.tagName === "BUTTON" && (event.key === " " || event.key === "Enter")) return;  /* press it */
      if (event.target.tagName === "INPUT" && event.key !== " ") return;
      var b = current && current.keys[event.key];
      if (b) { b.click(); event.preventDefault(); }
    });
    show(0);
  }

  function init() {
    document.querySelectorAll(".nb-bugs[data-bugs]").forEach(function (box) {
      if (box.dataset.nbBuilt) return;
      box.dataset.nbBuilt = "1";
      try { build(box); } catch (e) { box.hidden = true; }
    });
  }

  if (window.document$ && typeof window.document$.subscribe === "function") window.document$.subscribe(init);
  else if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
