/* "How to read this" for the pointer animation (trace.js): a short key to what is on screen, listing only what
 * this note's player draws. It opens by itself the first time someone meets the player (localStorage), and the
 * "?" button in the player's head opens and closes it after that.
 */
(function (root) {
  "use strict";

  var SEEN = "nb-trace-help-seen";

  /* [[what you see, what it means]] for this player's views. */
  function items(data) {
    var out = [["Highlighted line", "the line that runs next."]];
    var arrays = data.views.filter(function (v) { return v.kind === "array"; });
    if (arrays.length) out.push(["Boxes with small numbers", "an array or string; the small numbers are the indexes."]);
    var ptrs = [];
    arrays.forEach(function (v) { v.pointers.forEach(function (p) { if (ptrs.indexOf(p) === -1) ptrs.push(p); }); });
    if (ptrs.length) out.push(["Coloured tags", "variables used as indexes (" + ptrs.join(", ") + "): each points at a box."]);
    arrays.forEach(function (v) {
      if (v.window) out.push(["Shaded band", "the window from " + v.window[0] + " to " + v.window[1] +
        (v.open ? ", not counting " + v.window[1] : "") + "."]);
      if (v.cells && v.cells.length) out.push(["Outlined cell", "the cell [" + v.cells[0].join("][") + "] points at."]);
    });
    data.views.forEach(function (v) {
      if (v.kind === "list") out.push(["Boxes and arrows", "linked-list nodes; each arrow is a next link, and the tags show " +
        "which variable holds which node."]);
      if (v.kind === "range") out.push(["Number line", "the answers still possible, from " + v.pair[0] + " to " + v.pair[1] +
        (v.mid ? "; " + v.mid + " is the one being tried" : "") + "."]);
    });
    out.push(["Yellow flash", "a value the last line changed."]);
    out.push(["Variables", "every other variable and its value right now."]);
    out.push(["What just happened", "the last line's effect, in words."]);
    if (data.quiz && data.quiz.length) out.push(["Quiz me", "stops before key lines so you can predict them."]);
    out.push(["Keys", "→ next step, ← back, Space play or pause, Home back to the start."]);
    return out;
  }

  function seen(mark) {
    try {
      if (mark) localStorage.setItem(SEEN, "1");
      return localStorage.getItem(SEEN) === "1";
    } catch (e) { return true; /* private mode: do not nag */ }
  }

  /* {button, panel} for one player; `el` is trace-draw.js's element helper. */
  function create(data, el) {
    var button = el("button", "nb-tb nb-trace__help-btn", "?");
    button.type = "button";
    button.title = "How to read this";
    button.setAttribute("aria-label", "How to read this");
    var panel = el("div", "nb-trace__help");
    panel.appendChild(el("p", "nb-trace__help-title", "How to read this"));
    var list = el("dl");
    items(data).forEach(function (item) {
      var row = el("div");
      row.appendChild(el("dt", null, item[0]));
      row.appendChild(el("dd", null, item[1]));
      list.appendChild(row);
    });
    panel.appendChild(list);
    var ok = el("button", "nb-tb", "Got it");
    ok.type = "button";
    panel.appendChild(ok);
    function show(open) {
      panel.hidden = !open;
      button.setAttribute("aria-expanded", open ? "true" : "false");
      if (!open) seen(true);
    }
    button.addEventListener("click", function () { show(panel.hidden); });
    ok.addEventListener("click", function () { show(false); });
    show(!seen(false));
    return { button: button, panel: panel };
  }

  var api = { create: create, items: items };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.NBTraceHelp = api;
})(this);
