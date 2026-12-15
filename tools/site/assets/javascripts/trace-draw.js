/* Views for the pointer animation (trace.js plays them), from the data tools/site/trace_run.py records.
 *
 * array: cells with their indexes, one lane of pointer arrows per pointer, a band between window pointers,
 *   or a grid with (row, column) cell pointers when the value is a list of lists.
 * list: linked-list nodes (one row per input list, nodes made during the run above them), their `next`
 *   arrows, and the variables that point at them.
 * range: a number line for a lo/hi pair of integers (binary search on the answer), with its midpoint.
 * codePanel: numbered, highlighted code lines (the players' left panel).
 * Each view keeps its elements between steps, so pointers slide (CSS transitions) instead of jumping.
 */
(function () {
  "use strict";

  var PALETTE = 5;  /* pointer colours: .nb-tp--0 ... --4 in trace.css */

  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined && text !== null) node.textContent = text;
    return node;
  }

  function fmt(v, nodes) {
    if (v === null || v === undefined) return "None";
    if (typeof v === "boolean") return v ? "True" : "False";
    if (typeof v === "string") return "'" + v + "'";
    if (Array.isArray(v)) return "[" + v.map(function (x) { return fmt(x, nodes); }).join(", ") + "]";
    if (typeof v === "object" && "r" in v) return v.r;
    if (typeof v === "object" && "n" in v) {
      var node = nodes && nodes[v.n];
      return node ? "node(" + fmt(node[0]) + ")" : "node";
    }
    return String(v);
  }

  var KEYWORDS = /\b(def|class|for|while|if|elif|else|return|in|not|and|or|is|None|True|False|break|continue|lambda|yield|with|as|import|from|pass|nonlocal|global)\b/g;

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
    var pre = el("pre", "nb-tc");
    var rows = lines.map(function (line, i) {
      var row = el("span", "nb-tc__line");
      row.appendChild(el("i", "nb-tc__no", String(i + 1)));
      var text = el("span");
      text.innerHTML = highlight(line) || " ";
      row.appendChild(text);
      pre.appendChild(row);
      return row;
    });
    return { root: pre, rows: rows };
  }

  function cellText(v) {
    if (typeof v === "string") return v === " " ? "␣" : v;
    return fmt(v);
  }

  function isInt(v) { return typeof v === "number" && Math.floor(v) === v; }

  /* One arrow per pointer name, each in its own lane so two pointers on one cell never overlap. */
  function Pointers(names, host, offset) {
    this.items = names.map(function (name, k) {
      var tag = el("span", "nb-tp nb-tp--" + ((k + offset) % PALETTE), name);
      tag.style.top = (k * 1.25) + "rem";
      host.appendChild(tag);
      return { name: name, tag: tag, color: (k + offset) % PALETTE };
    });
    host.style.height = (names.length * 1.25 + 0.2) + "rem";
  }

  /* The value of a pointer label: `i`, or `i - 1` / `i + 1` for an index written with a constant offset. */
  function pointerValue(label, vars) {
    var m = /^(\w+)(?: ([+-]) (\d+))?$/.exec(label), v = m ? vars[m[1]] : undefined;
    if (!m || !isInt(v) || !m[2]) return v;
    return m[2] === "+" ? v + Number(m[3]) : v - Number(m[3]);
  }

  Pointers.prototype.place = function (vars, length, pitch) {
    return this.items.map(function (p) {
      var i = pointerValue(p.name, vars);
      var shown = isInt(i) && i >= -1 && i <= length;
      p.tag.hidden = !shown;
      if (shown) p.tag.style.left = "calc(" + i + " * " + pitch + " + " + pitch + " / 2)";
      return shown ? { index: i, color: p.color } : null;
    }).filter(Boolean);
  };

  function ArrayView(spec, offset) {
    this.spec = spec;
    this.root = el("div", "nb-tv nb-tv--array");
    this.root.appendChild(el("div", "nb-tv__name", spec.name));
    this.track = el("div", "nb-tv__track");
    this.band = el("div", "nb-tv__band");
    this.cells = el("div", "nb-tv__cells");
    this.lanes = el("div", "nb-tv__lanes");
    this.grid = el("div", "nb-tv__grid");
    this.track.appendChild(this.band);
    this.track.appendChild(this.cells);
    this.track.appendChild(this.lanes);
    this.root.appendChild(this.track);
    this.root.appendChild(this.grid);
    this.pointers = new Pointers(spec.pointers, this.lanes, offset);
  }

  ArrayView.prototype.update = function (state, prev) {
    var value = state.vars[this.spec.name];
    var before = prev ? prev.vars[this.spec.name] : undefined;
    var is2d = Array.isArray(value) && value.length && Array.isArray(value[0]);
    this.track.hidden = is2d;
    this.grid.hidden = !is2d;
    if (is2d) return this.updateGrid(value, before, state.vars);
    var items = typeof value === "string" ? value.split("") : Array.isArray(value) ? value : [];
    var old = typeof before === "string" ? before.split("") : Array.isArray(before) ? before : [];
    while (this.cells.children.length < items.length) {
      var cell = el("span", "nb-tv__cell");
      cell.appendChild(el("i", "nb-tv__index", String(this.cells.children.length)));
      cell.appendChild(el("b"));
      this.cells.appendChild(cell);
    }
    while (this.cells.children.length > items.length) this.cells.removeChild(this.cells.lastChild);
    var marks = this.pointers.place(state.vars, items.length, "var(--nb-pitch)");
    var win = this.spec.window;
    var lo = win ? state.vars[win[0]] : null, hi = win ? state.vars[win[1]] : null;
    /* A half-open window [lo, hi) stops before hi, and is empty once lo reaches hi. */
    var a = isInt(lo) && isInt(hi) ? Math.max(0, Math.min(lo, hi)) : 0;
    var b = isInt(lo) && isInt(hi) ? Math.min(items.length - 1, Math.max(lo, hi) - (this.spec.open ? 1 : 0)) : -1;
    var banded = items.length && b >= a;
    if (banded) {
      this.band.style.left = "calc(" + a + " * var(--nb-pitch))";
      this.band.style.width = "calc(" + Math.max(0, b - a + 1) + " * var(--nb-pitch) - var(--nb-gap) + 0.4rem)";
    }
    this.band.hidden = !banded;
    Array.prototype.forEach.call(this.cells.children, function (cell, i) {
      var text = cellText(items[i]);
      var changed = prev && i < old.length && cellText(old[i]) !== text || prev && i >= old.length;
      cell.lastChild.textContent = text;
      cell.classList.toggle("nb-flash", Boolean(changed));
      var mark = marks.filter(function (m) { return m.index === i; })[0];
      cell.dataset.ptr = mark ? String(mark.color) : "";
    });
  };

  ArrayView.prototype.updateGrid = function (rows, before, vars) {
    var pairs = (this.spec.cells || []).map(function (rc) {
      return [pointerValue(rc[0], vars), pointerValue(rc[1], vars)];
    });
    var rowPtr = this.spec.pointers.map(function (n) { return pointerValue(n, vars); });
    this.grid.textContent = "";
    this.grid.style.gridTemplateColumns = "repeat(" + rows[0].length + ", var(--nb-cell))";
    rows.forEach(function (row, r) {
      row.forEach(function (v, c) {
        var cell = el("span", "nb-tv__cell", cellText(v));
        var old = before && before[r] ? before[r][c] : v;
        if (cellText(old) !== cellText(v)) cell.classList.add("nb-flash");
        pairs.forEach(function (p, k) { if (p[0] === r && p[1] === c) cell.dataset.ptr = String(k); });
        if (!cell.dataset.ptr && rowPtr.indexOf(r) !== -1 && !pairs.length) cell.classList.add("nb-tv__row");
        this.grid.appendChild(cell);
      }, this);
    }, this);
  };

  window.NBTraceDraw = { el: el, fmt: fmt, isInt: isInt, ArrayView: ArrayView, Pointers: Pointers,
                         codePanel: codePanel };
})();
