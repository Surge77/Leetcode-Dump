/* Visuals switch (zensical.toml extra_javascript, after the players): on a note with a pointer animation, a call
 * tree, the brute force vs optimized box or a bug replay, a "Visuals" toggle in the header row next to Practice mode. Off folds
 * each of them to a one-line bar, so the note reads as text and code; a bar opens just that one. The choice is
 * remembered for every note (localStorage).
 */
(function () {
  "use strict";

  var KEY = "nb-visuals";
  var BOXES = [[".nb-trace", "Animation (watch it run)"], [".nb-calls", "Call tree"],
    [".nb-race", "Brute force vs optimized"], [".nb-bugs", "Bug replay"]];

  function boxesOf(content) {
    var out = [];
    BOXES.forEach(function (b) {
      content.querySelectorAll(b[0]).forEach(function (box) { out.push({ box: box, name: b[1] }); });
    });
    return out;
  }

  function bar(item) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = "nb-fold";
    b.setAttribute("aria-expanded", "false");
    b.addEventListener("click", function () {
      var open = item.box.classList.toggle("nb-folded") === false;
      b.setAttribute("aria-expanded", open ? "true" : "false");
      b.textContent = (open ? "▾ Hide: " : "▸ Show: ") + item.name;
    });
    item.box.parentNode.insertBefore(b, item.box);
    return b;
  }

  function apply(items, button, on) {
    button.setAttribute("aria-pressed", on ? "true" : "false");
    button.textContent = on ? "Visuals: on" : "Visuals: off";
    items.forEach(function (item) {
      item.box.classList.toggle("nb-folded", !on);
      item.bar.hidden = on;
      item.bar.setAttribute("aria-expanded", "false");
      item.bar.textContent = "▸ Show: " + item.name;
    });
  }

  function setup() {
    var content = document.querySelector(".md-content");
    var meta = content && content.querySelector(".nb-meta > p");
    if (!meta || meta.querySelector(".nb-visuals-toggle")) return;
    var items = boxesOf(content);
    if (!items.length) return;
    items.forEach(function (item) { item.bar = bar(item); });
    var button = document.createElement("button");
    button.type = "button";
    button.className = "nb-practice-toggle nb-visuals-toggle";
    button.title = "Fold the animation, call tree and brute force vs optimized boxes to one line each";
    button.addEventListener("click", function () {
      var on = button.getAttribute("aria-pressed") !== "true";
      try { localStorage.setItem(KEY, on ? "1" : "0"); } catch (e) { /* private mode */ }
      apply(items, button, on);
    });
    meta.appendChild(button);
    var stored = "1";
    try { stored = localStorage.getItem(KEY) || "1"; } catch (e) { /* private mode */ }
    apply(items, button, stored === "1");
  }

  if (window.document$ && typeof window.document$.subscribe === "function") window.document$.subscribe(setup);
  else if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", setup);
  else setup();
})();
