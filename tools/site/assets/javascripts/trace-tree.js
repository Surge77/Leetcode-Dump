/* Call tree player (zensical.toml extra_javascript): replays the calls tools/site/tree_run.py recorded for a
 * note's recursive solution, inside the `.nb-calls` box tools/site/tree_page.py puts under its Dry Run heading.
 *
 * Each step is one event: a call starts (its node appears, the calls still open are the active path), a call
 * returns (its value shows under it and flows up), or a memo answers a call at once (a grey node: the branch
 * that is never explored). A dashed node returns a value already computed by an earlier call with the same
 * arguments: plain recursion solving it again. With two recursive solutions, tabs switch between them.
 * Arrow keys step, space plays, Home restarts.
 */
(function (root) {
  "use strict";

  var NS = "http://www.w3.org/2000/svg";
  var COL = 74, ROW = 58, BOX_W = 66, BOX_H = 34, PAD = 8, LABEL = 11;

  /* The state after the first `k` events: which nodes show, which have returned, the open calls, the last one. */
  function stateAt(events, k) {
    var shown = {}, done = {}, open = [], last = null;
    for (var i = 0; i < k; i++) {
      var kind = events[i][0], id = events[i][1];
      shown[id] = true;
      last = id;
      if (kind === "c") open.push(id);
      else if (kind === "r") { done[id] = true; open.splice(open.lastIndexOf(id), 1); }
      else done[id] = true;
    }
    return { shown: shown, done: done, open: open, last: last };
  }

  /* What the step did, in words: "fib(n=3) returns 2". */
  function describe(tree, events, k) {
    if (k === 0) return "Press ▶ Play or Next to make the first call. Each box is one call; its value appears " +
      "under it when the call returns.";
    var e = events[k - 1], node = tree.nodes[e[1]], call = tree.name + "(" + node.args + ")";
    if (e[0] === "c") return "Call " + call + (node.parent === null ? "" : ", from " + tree.name + "(" +
      tree.nodes[node.parent].args + ")") + ".";
    if (e[0] === "h") return call + " is in the memo: " + node.ret + " at once, no calls below it.";
    return call + " returns " + node.ret + (node.repeat ? ", the same answer as an earlier call: solved again." : ".");
  }

  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function svg(tag, attrs, text) {
    var node = document.createElementNS(NS, tag);
    Object.keys(attrs).forEach(function (k) { node.setAttribute(k, attrs[k]); });
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function cut(text) { return text.length > LABEL ? text.slice(0, LABEL - 1) + "…" : text; }

  function drawing(tree) {
    var width = tree.leaves * COL + PAD * 2, height = (tree.depth + 1) * ROW + PAD;
    var pic = svg("svg", { "class": "nb-ct__svg", width: width, height: height, viewBox: "0 0 " + width + " " + height,
                           role: "img", "aria-label": "Calls of " + tree.name });
    var at = function (n) { return [PAD + n.x * COL + COL / 2, PAD + n.depth * ROW + BOX_H / 2]; };
    var parts = tree.nodes.map(function (n) {
      var p = at(n), g = svg("g", { "class": "nb-ct__node" + (n.hit ? " nb-ct__node--hit" : "") });
      var edge = null;
      if (n.parent !== null) {
        var q = at(tree.nodes[n.parent]);
        edge = svg("line", { "class": "nb-ct__edge", x1: q[0], y1: q[1] + BOX_H / 2, x2: p[0], y2: p[1] - BOX_H / 2 });
        pic.appendChild(edge);
      }
      g.appendChild(svg("title", {}, tree.name + "(" + n.args + ")" + (n.ret !== undefined ? " = " + n.ret : "")));
      g.appendChild(svg("rect", { x: p[0] - BOX_W / 2, y: p[1] - BOX_H / 2, width: BOX_W, height: BOX_H, rx: 5 }));
      g.appendChild(svg("text", { "class": "nb-ct__args", x: p[0], y: p[1] - 3, "text-anchor": "middle" }, cut(n.args)));
      var ret = svg("text", { "class": "nb-ct__ret", x: p[0], y: p[1] + 11, "text-anchor": "middle" },
                    n.ret === undefined ? "" : "= " + cut(n.ret));
      g.appendChild(ret);
      return { g: g, edge: edge, ret: ret, x: p[0] };
    });
    parts.forEach(function (part) { pic.appendChild(part.g); });
    return { root: pic, parts: parts };
  }

  function button(label, text) {
    var b = el("button", "nb-tb", text);
    b.type = "button";
    b.title = label;
    b.setAttribute("aria-label", label);
    return b;
  }

  function player(box, tree, holder) {
    var pic = drawing(tree), scroll = el("div", "nb-ct__scroll"), say = el("p", "nb-ct__say");
    say.setAttribute("aria-live", "polite");
    scroll.appendChild(pic.root);
    var bar = el("div", "nb-trace__bar");
    var restart = button("Restart (Home)", "⏮ Restart"), back = button("Back (Left arrow)", "◀ Back");
    var play = button("Play (Space)", "▶ Play"), fwd = button("Forward (Right arrow)", "Next ▶");
    play.classList.add("nb-tb--main");
    var scrub = el("input", "nb-trace__scrub"), label = el("span", "nb-trace__label");
    scrub.type = "range";
    scrub.min = "0";
    scrub.max = String(tree.events.length);
    scrub.setAttribute("aria-label", "Step");
    [restart, back, play, fwd, scrub, label].forEach(function (n) { bar.appendChild(n); });
    holder.textContent = "";
    [scroll, say, bar].forEach(function (n) { holder.appendChild(n); });
    if (tree.cut) holder.appendChild(el("p", "nb-ct__note", "Drawing stops after " + tree.nodes.length +
      " calls; the run goes on past them."));

    var k = 0, timer = null;
    function render() {
      var s = stateAt(tree.events, k), open = {};
      s.open.forEach(function (id) { open[id] = true; });
      pic.parts.forEach(function (part, id) {
        part.g.style.display = s.shown[id] ? "" : "none";
        if (part.edge) part.edge.style.display = s.shown[id] ? "" : "none";
        part.g.classList.toggle("nb-ct__node--open", Boolean(open[id]));
        part.g.classList.toggle("nb-ct__node--now", id === s.last);
        part.ret.style.display = s.done[id] ? "" : "none";
        part.g.classList.toggle("nb-ct__node--repeat", Boolean(s.done[id] && tree.nodes[id].repeat));
      });
      if (s.last !== null) {
        var x = pic.parts[s.last].x;
        if (x < scroll.scrollLeft + COL || x > scroll.scrollLeft + scroll.clientWidth - COL) {
          scroll.scrollLeft = Math.max(0, x - scroll.clientWidth / 2);
        }
      }
      say.textContent = k === tree.events.length && tree.returned !== null
        ? "Done: the method returns " + tree.returned + "." : describe(tree, tree.events, k);
      scrub.value = String(k);
      label.textContent = "Step " + k + " of " + tree.events.length + " · depth " + s.open.length;
      back.disabled = restart.disabled = k === 0;
      fwd.disabled = k === tree.events.length;
      if (k === tree.events.length) stop();
    }
    function go(n) { k = Math.max(0, Math.min(tree.events.length, n)); render(); }
    function stop() { if (timer) clearInterval(timer); timer = null; play.textContent = "▶ Play"; }
    function start() {
      if (k === tree.events.length) go(0);
      play.textContent = "❚❚ Pause";
      timer = setInterval(function () { if (!document.body.contains(holder)) return stop(); go(k + 1); }, 700);
    }
    restart.addEventListener("click", function () { stop(); go(0); });
    back.addEventListener("click", function () { stop(); go(k - 1); });
    fwd.addEventListener("click", function () { stop(); go(k + 1); });
    play.addEventListener("click", function () { if (timer) stop(); else start(); });
    scrub.addEventListener("input", function () { stop(); go(Number(scrub.value)); });
    render();
    return { keys: { ArrowRight: fwd, ArrowLeft: back, Home: restart, " ": play }, stop: stop };
  }

  function build(box) {
    var data = JSON.parse(box.dataset.calls);
    var head = el("div", "nb-trace__head");
    head.appendChild(el("strong", null, "Call tree"));
    head.appendChild(el("code", null, data.input));
    head.appendChild(el("span", "nb-trace__src", data.source === "dry run" ? "the Dry Run input"
      : data.source === "bigger" ? "a bigger n than the example, so the tree has a shape" : "LeetCode's first example"));
    var tabs = el("div", "nb-ct__tabs"), holder = el("div"), legend = el("p", "nb-ct__legend");
    legend.textContent = "Accent: the calls still open. Grey: answered by the memo. Dashed: a value an earlier " +
      "call with the same arguments already returned, worked out again.";
    box.textContent = "";
    box.tabIndex = 0;
    box.setAttribute("role", "group");
    box.setAttribute("aria-label", "Call tree of the recursive solution");
    [head, tabs, holder, legend].forEach(function (n) { box.appendChild(n); });
    var current = null;
    function show(i) {
      if (current) current.stop();
      current = player(box, data.trees[i], holder);
      Array.prototype.forEach.call(tabs.children, function (t, j) { t.setAttribute("aria-pressed", String(i === j)); });
    }
    data.trees.forEach(function (tree, i) {
      var t = el("button", "nb-tb nb-ct__tab", tree.which + ": " + tree.name + "()");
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
    show(data.trees.length - 1);
  }

  function init() {
    document.querySelectorAll(".nb-calls[data-calls]").forEach(function (box) {
      if (box.dataset.nbBuilt) return;
      box.dataset.nbBuilt = "1";
      try { build(box); } catch (e) { box.hidden = true; }
    });
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { stateAt: stateAt, describe: describe };
    return;
  }
  if (root.document$ && typeof root.document$.subscribe === "function") root.document$.subscribe(init);
  else if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})(this);
