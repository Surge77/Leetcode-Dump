/* Linked-list and number-line views for the pointer animation (trace.js plays them; helpers in trace-draw.js).
 *
 * list: nodes are numbered by tools/site/trace_run.py in the order it first meets them. Each list reachable
 *   at the first step gets its own row, in parameter order; nodes made during the run (a dummy head, say)
 *   go on a row above. Arrows are redrawn every step, so a reversal shows them turning round.
 * range: lo/hi-style integers on a number line scaled to every value they take, the band between them
 *   being what is still to search.
 */
(function () {
  "use strict";

  var D = window.NBTraceDraw;
  var SVG = "http://www.w3.org/2000/svg";
  var W = 44, H = 30, GAP = 34, LANE = 17;

  function svg(tag, attrs) {
    var node = document.createElementNS(SVG, tag);
    Object.keys(attrs).forEach(function (k) { node.setAttribute(k, attrs[k]); });
    return node;
  }

  function layout(first, last) {
    var pos = {}, rows = 1, cols = [0];
    Object.keys(first.vars).forEach(function (name) {
      var v = first.vars[name], id = v && typeof v === "object" && "n" in v ? String(v.n) : null;
      if (id === null || pos[id]) return;
      cols[rows] = 0;
      while (id !== null && !pos[id]) {
        pos[id] = [rows, cols[rows]++];
        var state = first.nodes[id];
        id = state && state[1] !== null ? String(state[1]) : null;
      }
      rows += 1;
    });
    Object.keys(last.nodes).forEach(function (id) { if (!pos[id]) pos[id] = [0, cols[0]++]; });
    var top = cols[0] ? 0 : 1;
    Object.keys(pos).forEach(function (id) { pos[id] = [pos[id][0] - top, pos[id][1]]; });
    return { pos: pos, rows: rows - top, width: Math.max.apply(null, cols.concat([1])) };
  }

  function ListView(spec, states, offset) {
    this.root = D.el("div", "nb-tv nb-tv--list");
    this.box = D.el("div", "nb-tl");
    this.root.appendChild(this.box);
    this.map = layout(states[0], states[states.length - 1]);
    this.names = spec.pointers;
    this.pitch = H + 18 + this.names.length * LANE;
    var width = (this.map.width + 1) * (W + GAP);
    this.box.style.width = width + "px";
    this.box.style.height = this.map.rows * this.pitch + "px";
    this.svg = svg("svg", { width: width, height: this.map.rows * this.pitch, "aria-hidden": "true" });
    this.box.appendChild(this.svg);
    this.nodes = {};
    Object.keys(this.map.pos).forEach(function (id) {
      var node = D.el("span", "nb-tl__node");
      node.style.left = this.x(id) + "px";
      node.style.top = this.y(id) + "px";
      this.box.appendChild(node);
      this.nodes[id] = node;
    }, this);
    this.none = D.el("span", "nb-tl__none", "None");
    this.none.style.left = this.map.width * (W + GAP) + "px";
    this.none.style.top = "0px";
    this.box.appendChild(this.none);
    this.tags = this.names.map(function (name, k) {
      var tag = D.el("span", "nb-tp nb-tp--" + ((k + offset) % 5), name);
      this.box.appendChild(tag);
      return tag;
    }, this);
  }

  ListView.prototype.x = function (id) { return this.map.pos[id][1] * (W + GAP); };
  ListView.prototype.y = function (id) { return this.map.pos[id][0] * this.pitch; };

  ListView.prototype.arrow = function (from, to, k) {
    var x1 = this.x(from) + W, y1 = this.y(from) + H / 2, x2 = this.x(to), y2 = this.y(to) + H / 2, d;
    var back = this.map.pos[to][1] <= this.map.pos[from][1] && y1 === y2;
    if (y1 === y2 && this.map.pos[to][1] === this.map.pos[from][1] + 1) {
      d = "M" + x1 + " " + (y1 - 4) + " L" + (x2 - 2) + " " + (y2 - 4);
    } else if (back) {
      x1 -= W; x2 += W;
      var dip = this.map.pos[from][1] - this.map.pos[to][1] === 1 ? 10 : 22;
      d = "M" + (x1 + 6) + " " + (y1 + 8) + " C" + (x1 - 4) + " " + (y1 + dip) + " " + (x2 + 4) + " " + (y2 + dip)
        + " " + (x2 - 6) + " " + (y2 + 10);
    } else {
      var lift = y1 === y2 ? -24 : 0;
      d = "M" + x1 + " " + y1 + " C" + (x1 + 30) + " " + (y1 + lift) + " " + (x2 - 30) + " " + (y2 + lift)
        + " " + (x2 - 2) + " " + y2;
    }
    this.svg.appendChild(svg("path", { d: d, class: "nb-tl__arrow" + (k ? " nb-tl__arrow--new" : ""),
      "marker-end": "url(#nb-tl-head)" }));
  };

  ListView.prototype.update = function (state, prev) {
    while (this.svg.firstChild) this.svg.removeChild(this.svg.firstChild);
    this.svg.appendChild(svg("defs", {})).appendChild(svg("marker", {
      id: "nb-tl-head", viewBox: "0 0 8 8", refX: "7", refY: "4", markerWidth: "7", markerHeight: "7",
      orient: "auto-start-reverse" })).appendChild(svg("path", { d: "M0 0 L8 4 L0 8 z", class: "nb-tl__head" }));
    var changed = state.changedNodes || [];
    Object.keys(this.nodes).forEach(function (id) {
      var data = state.nodes[id], node = this.nodes[id];
      node.hidden = !data;
      if (!data) return;
      node.textContent = D.fmt(data[0]);
      node.classList.toggle("nb-flash", Boolean(prev) && changed.indexOf(id) !== -1);
      if (data[1] === null) {
        var stub = svg("text", { x: this.x(id) + W + 4, y: this.y(id) + H / 2 - 6, class: "nb-tl__null" });
        stub.textContent = "∅";
        this.svg.appendChild(stub);
      } else if (this.map.pos[String(data[1])]) {
        this.arrow(id, String(data[1]), Boolean(prev) && changed.indexOf(id) !== -1);
      }
    }, this);
    var used = false;
    this.names.forEach(function (name, k) {
      var v = state.vars[name], tag = this.tags[k];
      var id = v && typeof v === "object" && "n" in v ? String(v.n) : null;
      var isNone = name in state.vars && v === null;
      tag.hidden = !(id && this.map.pos[id]) && !isNone;
      if (tag.hidden) return;
      used = used || isNone;
      var left = isNone ? this.map.width * (W + GAP) : this.x(id);
      var top = (isNone ? 0 : this.y(id)) + H + 6 + k * LANE;
      tag.style.left = (left + W / 2) + "px";
      tag.style.top = top + "px";
    }, this);
    this.none.hidden = !used;
  };

  function RangeView(spec, states) {
    this.spec = spec;
    var names = spec.pair.concat(spec.mid ? [spec.mid] : []);
    var seen = [];
    states.forEach(function (s) { names.forEach(function (n) { if (D.isInt(s.vars[n])) seen.push(s.vars[n]); }); });
    this.min = Math.min.apply(null, seen);
    this.max = Math.max.apply(null, seen);
    this.root = D.el("div", "nb-tv nb-tv--range");
    this.line = D.el("div", "nb-tr");
    this.band = D.el("div", "nb-tr__band");
    this.line.appendChild(this.band);
    this.line.appendChild(D.el("span", "nb-tr__end nb-tr__end--min", String(this.min)));
    this.line.appendChild(D.el("span", "nb-tr__end nb-tr__end--max", String(this.max)));
    this.marks = names.map(function (name, k) {
      var mark = D.el("span", "nb-tp nb-tp--" + k + " nb-tr__mark");
      mark.style.top = (k === 2 ? -1.7 : 1.1 + k * 1.25) + "rem";
      this.line.appendChild(mark);
      return { name: name, mark: mark };
    }, this);
    this.root.appendChild(this.line);
  }

  RangeView.prototype.at = function (v) {
    return this.max === this.min ? 50 : (v - this.min) / (this.max - this.min) * 100;
  };

  RangeView.prototype.update = function (state) {
    var lo = state.vars[this.spec.pair[0]], hi = state.vars[this.spec.pair[1]];
    var both = D.isInt(lo) && D.isInt(hi);
    this.band.hidden = !both;
    if (both) {
      this.band.style.left = this.at(Math.min(lo, hi)) + "%";
      this.band.style.width = Math.abs(this.at(hi) - this.at(lo)) + "%";
    }
    this.marks.forEach(function (m) {
      var v = state.vars[m.name];
      m.mark.hidden = !D.isInt(v);
      if (D.isInt(v)) {
        m.mark.style.left = this.at(v) + "%";
        m.mark.textContent = m.name + " = " + v;
      }
    }, this);
  };

  D.ListView = ListView;
  D.RangeView = RangeView;
})();
