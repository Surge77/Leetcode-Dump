/* Pointer animation player (zensical.toml extra_javascript): plays the run tools/site/trace_run.py recorded
 * for a note, inside the `.nb-trace` box tools/site/trace_page.py puts under the note's Dry Run heading.
 *
 * Left: the optimized solution with the next line to run highlighted. Right: the views (trace-draw.js,
 * trace-nodes.js) and every other variable, the ones that just changed flashing. Below: restart, back,
 * play/pause, forward, a scrubber and the speed. Arrow keys step, space plays, Home restarts.
 * Each step holds only the variables that changed; the full state of every step is rebuilt once here.
 * A run with questions (data.quiz) gets a "Quiz me" button: trace-quiz.js stops the player on each one.
 * "Full code" stacks the code above the drawing at full width, with no scrolling inside it; the choice is
 * remembered for every note (localStorage). Under the drawing, "What just happened" says in words what the last
 * line did (data.say, from tools/site/trace_say.py); "?" opens the key to the drawing (trace-help.js).
 */
(function () {
  "use strict";

  var D = window.NBTraceDraw;
  var KEYWORDS = /\b(def|class|for|while|if|elif|else|return|in|not|and|or|is|None|True|False|break|continue|lambda|yield|with|as|import|from|pass|nonlocal|global)\b/g;
  var SPEEDS = [0.5, 1, 2, 4];
  var WIDE_KEY = "nb-trace-wide";

  function stored(key, value) {
    try {
      if (value === undefined) return localStorage.getItem(key);
      localStorage.setItem(key, value);
    } catch (e) { /* private mode */ }
    return null;
  }

  function states(data) {
    var vars = {}, nodes = {}, out = [];
    data.steps.forEach(function (s) {
      vars = Object.assign({}, vars, s.v);
      if (s.n) nodes = Object.assign({}, nodes, s.n);
      out.push({ line: s.l, vars: vars, nodes: nodes, changed: Object.keys(s.v), changedNodes: Object.keys(s.n || {}) });
    });
    out.push({ line: null, vars: vars, nodes: nodes, changed: [], changedNodes: [], done: true });
    return out;
  }

  function escapeHtml(text) {
    return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  function highlight(line) {
    var hash = line.indexOf("#"), code = hash === -1 ? line : line.slice(0, hash);
    var html = escapeHtml(code).replace(KEYWORDS, '<span class="nb-tc__kw">$1</span>')
      .replace(/\b(\d+)\b/g, '<span class="nb-tc__num">$1</span>');
    return html + (hash === -1 ? "" : '<span class="nb-tc__cm">' + escapeHtml(line.slice(hash)) + "</span>");
  }

  function codePanel(lines) {
    var pre = D.el("pre", "nb-tc");
    var rows = lines.map(function (line, i) {
      var row = D.el("span", "nb-tc__line");
      row.appendChild(D.el("i", "nb-tc__no", String(i + 1)));
      var text = D.el("span");
      text.innerHTML = highlight(line) || " ";
      row.appendChild(text);
      pre.appendChild(row);
      return row;
    });
    return { root: pre, rows: rows };
  }

  /* "What just happened" text with `code` spans, built as nodes (no HTML parsing of recorded values). */
  function sayInto(node, lead, text) {
    node.textContent = "";
    if (lead) node.appendChild(D.el("strong", null, lead));
    text.split("`").forEach(function (part, i) {
      if (part) node.appendChild(i % 2 ? D.el("code", null, part) : document.createTextNode(part));
    });
  }

  function button(label, text) {
    var b = D.el("button", "nb-tb", text);
    b.type = "button";
    b.setAttribute("aria-label", label);
    b.title = label;
    return b;
  }

  function build(box) {
    var data = JSON.parse(box.dataset.trace);
    var all = states(data);
    var drawn = {};
    var views = data.views.map(function (spec, k) {
      if (spec.kind === "list") {
        Object.keys(all[all.length - 1].vars).forEach(function (n) { if (spec.pointers.indexOf(n) !== -1) drawn[n] = 1; });
        return new D.ListView(spec, all, k * 2);
      }
      if (spec.kind === "range") return new D.RangeView(spec, all);
      drawn[spec.name] = 1;
      return new D.ArrayView(spec, k * 2);
    });

    var Q = window.NBTraceQuiz, quiz = null, H = window.NBTraceHelp;
    var head = D.el("div", "nb-trace__head");
    var wide = D.el("button", "nb-tb nb-trace__wide", "Full code");
    wide.type = "button";
    wide.title = "Show the whole code above the drawing";
    head.appendChild(D.el("strong", null, "Watch it run"));
    head.appendChild(D.el("code", null, data.input));
    head.appendChild(D.el("span", "nb-trace__src", data.source === "dry run" ? "the Dry Run input"
      : "LeetCode's first example"));
    var code = codePanel(data.code);
    var stage = D.el("div", "nb-trace__stage");
    views.forEach(function (v) { stage.appendChild(v.root); });
    var vars = D.el("dl", "nb-trace__vars");
    var result = D.el("p", "nb-trace__result");
    stage.appendChild(vars);
    stage.appendChild(result);
    var body = D.el("div", "nb-trace__body");
    body.appendChild(code.root);
    body.appendChild(stage);

    var bar = D.el("div", "nb-trace__bar");
    var restart = button("Restart (Home)", "⏮ Restart"), back = button("Back (Left arrow)", "◀ Back");
    var play = button("Play (Space)", "▶ Play"), fwd = button("Forward (Right arrow)", "Next ▶");
    play.classList.add("nb-tb--main");
    var say = D.el("p", "nb-trace__say");
    say.setAttribute("aria-live", "polite");
    var scrub = D.el("input", "nb-trace__scrub");
    scrub.type = "range";
    scrub.min = "0";
    scrub.max = String(all.length - 1);
    scrub.setAttribute("aria-label", "Step");
    var label = D.el("span", "nb-trace__label");
    var speed = button("Speed", "1×");
    [restart, back, play, fwd, scrub, label, speed].forEach(function (n) { bar.appendChild(n); });
    head.appendChild(wide);
    var help = H ? H.create(data, D.el) : null;
    if (help) head.appendChild(help.button);
    function setWide(on) {
      box.classList.toggle("nb-trace--wide", on);
      wide.setAttribute("aria-pressed", on ? "true" : "false");
    }
    wide.addEventListener("click", function () {
      var on = !box.classList.contains("nb-trace--wide");
      stored(WIDE_KEY, on ? "1" : "0");
      setWide(on);
      render();
    });
    setWide(stored(WIDE_KEY) === "1");
    if (Q && data.quiz && data.quiz.length) {
      quiz = Q.create(data, { el: D.el, fmt: D.fmt, states: all, controls: [play, fwd],
                              go: function (k) { go(k); }, stop: function () { stop(); } });
      head.appendChild(quiz.toggle);
      head.appendChild(quiz.tally);
    }

    box.textContent = "";
    box.tabIndex = 0;
    box.setAttribute("role", "group");
    box.setAttribute("aria-label", "Animated run of the optimized solution");
    [head].concat(help ? [help.panel] : [], [body, say], quiz ? [quiz.panel, bar, quiz.live] : [bar])
      .forEach(function (n) { box.appendChild(n); });

    var at = 0, timer = null, rate = 1;

    function render() {
      var state = all[at], prev = at ? all[at - 1] : null;
      code.rows.forEach(function (row, i) { row.classList.toggle("nb-tc__line--now", state.line === i + 1); });
      var now = state.line ? code.rows[state.line - 1] : null;
      if (now) code.root.scrollTop = Math.max(0, now.offsetTop - code.root.clientHeight / 2);
      views.forEach(function (v) { v.update(state, prev); });
      vars.textContent = "";
      Object.keys(state.vars).forEach(function (name) {
        if (drawn[name]) return;
        var text = D.fmt(state.vars[name], state.nodes), item = D.el("div", text.length > 14 ? "nb-wide" : null);
        item.appendChild(D.el("dt", null, name));
        item.appendChild(D.el("dd", null, text));
        if (prev && state.changed.indexOf(name) !== -1) item.classList.add("nb-flash");
        vars.appendChild(item);
      });
      result.hidden = !state.done;
      result.textContent = state.done ? "Returns " + D.fmt(data.returned, state.nodes) : "";
      scrub.value = String(at);
      label.textContent = state.done ? "Done" : at === 0 ? "Ready · " + (all.length - 1) + " steps"
        : "Step " + (at + 1) + " of " + (all.length - 1) + " · line " + state.line;
      if (at === 0) sayInto(say, "Start here: ", "press ▶ Play or Next to run the code one line at a time. " +
        "The highlighted line is the one that runs next.");
      else sayInto(say, "What just happened: ", (data.say || [])[at] || "line " + all[at - 1].line + " ran.");
      back.disabled = restart.disabled = at === 0;
      fwd.disabled = at === all.length - 1;
      if (at === all.length - 1) stop();
      if (quiz && quiz.render(at)) stop();
    }

    function go(k) { at = Math.max(0, Math.min(all.length - 1, quiz ? quiz.clamp(at, k) : k)); render(); }

    function stop() {
      if (timer) clearInterval(timer);
      timer = null;
      play.textContent = "▶ Play";
      play.setAttribute("aria-label", "Play (Space)");
    }

    function start() {
      if (at === all.length - 1) go(0);
      play.textContent = "❚❚ Pause";
      play.setAttribute("aria-label", "Pause (Space)");
      timer = setInterval(function () {
        if (!document.body.contains(box)) return stop();
        go(at + 1);
      }, 900 / rate);
    }

    restart.addEventListener("click", function () { stop(); go(0); });
    back.addEventListener("click", function () { stop(); go(at - 1); });
    fwd.addEventListener("click", function () { stop(); go(at + 1); });
    play.addEventListener("click", function () { if (timer) stop(); else start(); });
    scrub.addEventListener("input", function () { stop(); go(Number(scrub.value)); });
    speed.addEventListener("click", function () {
      rate = SPEEDS[(SPEEDS.indexOf(rate) + 1) % SPEEDS.length];
      speed.textContent = rate + "×";
      if (timer) { stop(); start(); }
    });
    box.addEventListener("keydown", function (event) {
      if (quiz && quiz.key(event, at)) return event.preventDefault();
      if (event.target.tagName === "INPUT" && event.key !== " ") return;
      var keys = { ArrowRight: fwd, ArrowLeft: back, Home: restart, " ": play };
      if (keys[event.key]) { keys[event.key].click(); event.preventDefault(); }
    });
    render();
  }

  function init() {
    document.querySelectorAll(".nb-trace[data-trace]").forEach(function (box) {
      if (box.dataset.nbBuilt) return;
      box.dataset.nbBuilt = "1";
      try { build(box); } catch (e) { box.hidden = true; }
    });
  }

  if (window.document$ && typeof window.document$.subscribe === "function") {
    window.document$.subscribe(init);
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
