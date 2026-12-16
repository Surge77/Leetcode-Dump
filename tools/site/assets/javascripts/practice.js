/* "Which pattern?" on the Practice page (tools/site/practice_page.py): a problem statement with its title and
 * pattern hidden; pick the pattern from four. The answer reveals the note's recognition signal, highlights the
 * signal words in the statement, and links the note. Wrong options are patterns often confused with the right
 * one, never one the note also uses ("also fits"). Results stay in this browser (localStorage): accuracy per
 * pattern, a streak, and the problems missed last time, which "Missed before" brings back.
 * Keys: 1-4 answer, Enter or N next.
 */
(function (root) {
  "use strict";

  var KEY = "nb-patterns";
  var RECENT = 30;
  var loads = {};

  /* The page's data, fetched once per URL and shared with flowchart.js. */
  function load(src) {
    if (!loads[src]) {
      loads[src] = fetch(src).then(function (r) {
        if (!r.ok) throw new Error(r.status);
        return r.json();
      }).catch(function (error) { delete loads[src]; throw error; });  /* the next box tries again */
    }
    return loads[src];
  }

  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function shuffle(list, rand) {
    for (var i = list.length - 1; i > 0; i--) {
      var j = Math.floor(rand() * (i + 1)), t = list[i];
      list[i] = list[j];
      list[j] = t;
    }
    return list;
  }

  /* Four options: the answer, two confusable patterns, one other; none that the note also fits. */
  function options(item, all, rand) {
    var wrong = shuffle(item.x.slice(), rand).slice(0, 2);
    var others = shuffle(all.filter(function (p) {
      return p !== item.p && item.a.indexOf(p) === -1 && wrong.indexOf(p) === -1;
    }), rand);
    while (wrong.length < 3 && others.length) wrong.push(others.shift());
    return shuffle([item.p].concat(wrong), rand);
  }

  /* The next problem: not seen in the last RECENT, from the pool the mode allows. */
  function pick(items, mode, state, recent, rand) {
    var pool = items.filter(function (it) {
      if (mode === "missed") return state.missed.indexOf(it.n) !== -1;
      if (mode === "Easy" || mode === "Medium" || mode === "Hard") return it.d === mode;
      return true;
    });
    var fresh = pool.filter(function (it) { return recent.indexOf(it.n) === -1; });
    var from = fresh.length ? fresh : pool;
    return from.length ? from[Math.floor(rand() * from.length)] : null;
  }

  function record(state, item, right) {
    var p = state.byPattern[item.p] || (state.byPattern[item.p] = [0, 0]);
    p[right ? 0 : 1] += 1;
    var at = state.missed.indexOf(item.n);
    if (right && at !== -1) state.missed.splice(at, 1);
    if (!right && at === -1) state.missed.push(item.n);
    state.streak = right ? state.streak + 1 : 0;
    state.best = Math.max(state.best, state.streak);
    return state;
  }

  function fresh() { return { byPattern: {}, missed: [], streak: 0, best: 0 }; }

  function read() {
    try { return Object.assign(fresh(), JSON.parse(localStorage.getItem(KEY) || "{}")); } catch (e) { return fresh(); }
  }

  function save(state) { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* private mode */ } }

  /* Wrap the signal words in <mark> inside the statement's text (not inside tags). */
  function highlight(node, words) {
    if (!words.length) return;
    var re = new RegExp("(" + words.map(function (w) { return w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); })
      .join("|") + ")", "gi");
    var walker = document.createTreeWalker(node, NodeFilter.SHOW_TEXT), texts = [];
    while (walker.nextNode()) texts.push(walker.currentNode);
    texts.forEach(function (t) {
      if (!re.test(t.nodeValue)) return;
      re.lastIndex = 0;
      var span = document.createElement("span");
      span.innerHTML = t.nodeValue.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(re, "<mark>$1</mark>");
      t.parentNode.replaceChild(span, t);
    });
  }

  function build(box, data) {
    var names = Object.keys(data.patterns), state = read(), recent = [], current = null, answered = false;
    var bar = el("div", "nb-qp__bar"), mode = el("select", "nb-qp__mode"), score = el("span", "nb-qp__score");
    [["all", "All problems"], ["missed", "Missed before"], ["Easy", "Easy"], ["Medium", "Medium"], ["Hard", "Hard"]]
      .forEach(function (m) { var o = el("option", null, m[1]); o.value = m[0]; mode.appendChild(o); });
    mode.setAttribute("aria-label", "Which problems");
    bar.appendChild(mode);
    bar.appendChild(score);
    var card = el("div", "nb-qp__card"), meta = el("p", "nb-qp__meta"), statement = el("div", "nb-qp__statement");
    var choices = el("div", "nb-qp__choices"), reveal = el("div", "nb-qp__reveal");
    reveal.setAttribute("aria-live", "polite");
    var next = el("button", "nb-tb nb-tb--main nb-qp__next", "Next problem ▶");
    next.type = "button";
    [meta, statement, choices, reveal, next].forEach(function (n) { card.appendChild(n); });
    var stats = el("details", "nb-qp__stats"), summary = el("summary", null, "Accuracy by pattern"), table = el("table");
    var reset = el("button", "nb-tb", "Reset my results");
    reset.type = "button";
    [summary, table, reset].forEach(function (n) { stats.appendChild(n); });
    box.textContent = "";
    [bar, card, stats].forEach(function (n) { box.appendChild(n); });

    function showScore() {
      var right = 0, seen = 0;
      Object.keys(state.byPattern).forEach(function (p) { right += state.byPattern[p][0]; seen += state.byPattern[p][0] + state.byPattern[p][1]; });
      score.textContent = seen ? right + " of " + seen + " right · streak " + state.streak + " (best " + state.best + ")"
        + " · " + state.missed.length + " to retry" : "Pick the pattern each problem needs.";
      table.textContent = "";
      var head = el("tr");
      ["Pattern", "Right", "Accuracy"].forEach(function (t) { head.appendChild(el("th", null, t)); });
      table.appendChild(head);
      Object.keys(state.byPattern).map(function (p) {
        var r = state.byPattern[p];
        return { p: p, r: r[0], n: r[0] + r[1] };
      }).sort(function (a, b) { return a.r / a.n - b.r / b.n; }).forEach(function (row) {
        var tr = el("tr");
        tr.appendChild(el("td", null, data.patterns[row.p].title));
        tr.appendChild(el("td", null, row.r + " / " + row.n));
        tr.appendChild(el("td", null, Math.round(100 * row.r / row.n) + "%"));
        table.appendChild(tr);
      });
    }

    function ask() {
      var keep = box.contains(document.activeElement) && document.activeElement !== mode;
      current = pick(data.items, mode.value, state, recent, Math.random);
      answered = false;
      reveal.textContent = "";
      choices.textContent = "";
      next.hidden = true;
      if (!current) {
        statement.textContent = "";
        meta.textContent = "Nothing to retry: every problem you missed has since been answered right.";
        return;
      }
      recent.push(current.n);
      if (recent.length > RECENT) recent.shift();
      meta.textContent = current.d + " · title and pattern hidden";
      statement.innerHTML = current.s;
      options(current, names, Math.random).forEach(function (p, i) {
        var b = el("button", "nb-qp__choice", (i + 1) + ". " + data.patterns[p].title);
        b.type = "button";
        b.dataset.pattern = p;
        b.addEventListener("click", function () { answer(p); });
        choices.appendChild(b);
      });
      if (keep) box.focus();  /* Next is hidden now: keep the keys 1-4 working */
    }

    function answer(p) {
      if (answered || !current) return;
      answered = true;
      var right = p === current.p;
      save(record(state, current, right));
      Array.prototype.forEach.call(choices.children, function (b) {
        b.disabled = true;
        if (b.dataset.pattern === current.p) b.classList.add("nb-qp__choice--right");
        else if (b.dataset.pattern === p) b.classList.add("nb-qp__choice--wrong");
      });
      highlight(statement, current.k);
      reveal.textContent = "";
      var verdict = el("p", "nb-qp__verdict");
      verdict.appendChild(el("strong", null, right ? "Right: " : "Not quite. It needs "));
      var pattern = el("a", null, data.patterns[current.p].title);
      pattern.href = "../" + data.patterns[current.p].u;
      verdict.appendChild(pattern);
      verdict.appendChild(document.createTextNode(". "));
      var note = el("a", null, current.n + ". " + current.t);
      note.href = "../" + current.u;
      verdict.appendChild(document.createTextNode("The problem: "));
      verdict.appendChild(note);
      reveal.appendChild(verdict);
      var signal = el("div", "nb-qp__signal");
      signal.appendChild(el("p", "nb-qp__label", "Recognition signal"));
      var body = el("div");
      body.innerHTML = current.g;
      signal.appendChild(body);
      reveal.appendChild(signal);
      if (current.k.length) reveal.appendChild(el("p", null, "Signal words, marked in the statement: " + current.k.join(", ") + "."));
      if (current.a.length) reveal.appendChild(el("p", null, "Also fits: " + current.a.map(function (a) {
        return data.patterns[a].title;
      }).join(", ") + " (the solution uses it too)."));
      next.hidden = false;
      next.focus();
      showScore();
    }

    mode.addEventListener("change", ask);
    next.addEventListener("click", ask);
    reset.addEventListener("click", function () { state = fresh(); save(state); showScore(); });
    box.addEventListener("keydown", function (event) {
      if (event.target.tagName === "SELECT") return;
      var n = Number(event.key);
      if (!answered && n >= 1 && n <= choices.children.length) { answer(choices.children[n - 1].dataset.pattern); event.preventDefault(); }
      else if (answered && (event.key === "n" || event.key === "N" || (event.key === "Enter" && event.target.tagName !== "BUTTON"))) {
        ask();
        event.preventDefault();
      }
    });
    box.tabIndex = 0;
    showScore();
    ask();
  }

  function init() {
    document.querySelectorAll(".nb-quizp[data-src]").forEach(function (box) {
      if (box.dataset.nbBuilt) return;
      box.dataset.nbBuilt = "1";
      box.textContent = "Loading the problems…";
      load(box.dataset.src).then(function (data) { build(box, data); })
        .catch(function () { box.textContent = "The problems could not be loaded."; });
    });
  }

  var api = { load: load, options: options, pick: pick, record: record, fresh: fresh };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; return; }
  root.NBPractice = api;
  if (root.document$ && typeof root.document$.subscribe === "function") root.document$.subscribe(init);
  else if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})(this);
