/* Metro map page (tools/site/metro_page.py draws the SVG; zensical.toml extra_javascript).
 *
 * Pan by dragging, zoom with the wheel, a pinch or the +/- buttons (station numbers appear up close); a card
 * describes the station under the pointer or keyboard focus. A key under the map, or a click on a track,
 * picks a line: the rest fades and the view fits the line. The search box marks matching stations (number
 * or words of the title) and Enter flies to the first. Esc or "Whole map" resets. Without JavaScript the map
 * is still a picture whose stations are links.
 */
(function () {
  "use strict";

  var NEAR = 1.8;  /* zoom at which station numbers show */
  var MAX_ZOOM = 8;

  function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }

  function setup(root) {
    var svg = root.querySelector(".nb-metro__map");
    var frame = root.querySelector(".nb-metro__frame");
    var card = root.querySelector(".nb-metro__card");
    var find = root.querySelector(".nb-metro__find");
    var count = root.querySelector(".nb-metro__count");
    var lines = JSON.parse(root.dataset.lines || "{}");
    var vb = svg.viewBox.baseVal;
    var base = { x: 0, y: 0, w: vb.width, h: vb.height };
    var view = { x: 0, y: 0, w: vb.width, h: vb.height };
    var keys = Array.prototype.slice.call(document.querySelectorAll(".nb-metro__key"));

    function apply() {
      svg.setAttribute("viewBox", [view.x, view.y, view.w, view.h].map(function (v) { return v.toFixed(1); }).join(" "));
      root.classList.toggle("is-near", base.w / view.w >= NEAR);
    }

    function toMap(clientX, clientY) {
      var pt = svg.createSVGPoint();
      pt.x = clientX;
      pt.y = clientY;
      return pt.matrixTransform(svg.getScreenCTM().inverse());
    }

    function zoomAt(factor, cx, cy) {
      var w = clamp(view.w / factor, base.w / MAX_ZOOM, base.w * 1.25), k = w / view.w;
      view = { x: cx - (cx - view.x) * k, y: cy - (cy - view.y) * k, w: w, h: view.h * k };
      apply();
    }

    function fit(box, pad) {
      var aspect = base.w / base.h, w = box.width + 2 * pad, h = box.height + 2 * pad;
      if (w / h < aspect) w = h * aspect; else h = w / aspect;
      w = Math.max(w, base.w / MAX_ZOOM);
      h = w / aspect;
      view = { x: box.x + box.width / 2 - w / 2, y: box.y + box.height / 2 - h / 2, w: w, h: h };
      apply();
    }

    /* ---------- hover card ---------- */

    function show(st) {
      var line = lines[st.dataset.line] || {}, via = st.dataset.via && lines[st.dataset.via];
      card.textContent = "";
      var title = document.createElement("strong");
      title.textContent = st.dataset.n + ". " + st.dataset.t;
      var meta = document.createElement("span");
      meta.textContent = (line.name || st.dataset.line) + " · " + st.dataset.d + " · "
        + (st.classList.contains("mm-st--solved") ? "solved" : "to solve");
      card.appendChild(title);
      card.appendChild(meta);
      if (via) {
        var change = document.createElement("span");
        change.textContent = "Interchange with " + via.name;
        change.style.display = "block";
        card.appendChild(change);
      }
      card.style.setProperty("--c", line.color || "");
      card.hidden = false;
      var r = st.getBoundingClientRect(), box = root.getBoundingClientRect();
      var left = r.left - box.left + r.width / 2 + 14, top = r.top - box.top + r.height / 2 + 14;
      if (left + card.offsetWidth > box.width - 8) left = r.left - box.left - card.offsetWidth - 10;
      if (top + card.offsetHeight > box.height - 8) top = r.top - box.top - card.offsetHeight - 10;
      card.style.left = Math.max(8, left) + "px";
      card.style.top = Math.max(8, top) + "px";
    }

    function hide() { card.hidden = true; }

    svg.addEventListener("pointerover", function (e) { var st = e.target.closest(".mm-st"); if (st) show(st); });
    svg.addEventListener("pointerout", function (e) { if (e.target.closest(".mm-st")) hide(); });
    svg.addEventListener("focusin", function (e) { var st = e.target.closest(".mm-st"); if (st) show(st); });
    svg.addEventListener("focusout", hide);

    /* ---------- line focus ---------- */

    function focusLine(code) {
      var same = root.dataset.focus === code;
      hide();
      root.querySelectorAll(".is-on").forEach(function (n) { n.classList.remove("is-on"); });
      keys.forEach(function (k) { k.setAttribute("aria-pressed", "false"); });
      if (!code || same) {
        delete root.dataset.focus;
        return;
      }
      root.dataset.focus = code;
      root.querySelectorAll('[data-line="' + code + '"], .mm-st[data-via="' + code + '"]').forEach(function (n) {
        n.classList.add("is-on");
      });
      keys.forEach(function (k) { if (k.dataset.line === code) k.setAttribute("aria-pressed", "true"); });
      var group = svg.querySelector('.mm-line[data-line="' + code + '"]');
      if (group) fit(group.getBBox(), 50);
    }

    keys.forEach(function (k) {
      k.addEventListener("click", function () {
        focusLine(k.dataset.line);
        root.scrollIntoView({ block: "nearest", behavior: "smooth" });
      });
    });

    /* ---------- search ---------- */

    function search(go) {
      var q = find.value.trim().toLowerCase(), hits = [];
      root.querySelectorAll(".mm-st").forEach(function (st) {
        var hit = q && (/^\d+$/.test(q) ? st.dataset.n === q
          : q.split(/\s+/).every(function (w) { return st.dataset.t.toLowerCase().indexOf(w) !== -1; }));
        st.classList.toggle("is-hit", Boolean(hit));
        if (hit) hits.push(st);
      });
      count.textContent = q ? hits.length + (hits.length === 1 ? " station" : " stations") : "";
      root.classList.toggle("is-searching", Boolean(q));
      if (go && hits.length) {
        var c = hits[0].querySelector("circle");
        fit({ x: +c.getAttribute("cx") - 60, y: +c.getAttribute("cy") - 40, width: 120, height: 80 }, 40);
        show(hits[0]);
      }
    }

    find.addEventListener("input", function () { search(false); });
    find.addEventListener("keydown", function (e) { if (e.key === "Enter") { search(true); e.preventDefault(); } });

    /* ---------- pan and zoom ---------- */

    var pointers = {}, dragged = false, pinch = 0;

    frame.addEventListener("wheel", function (e) {
      e.preventDefault();
      hide();
      var p = toMap(e.clientX, e.clientY);
      zoomAt(Math.pow(1.0015, -e.deltaY), p.x, p.y);
    }, { passive: false });

    frame.addEventListener("pointerdown", function (e) {
      if (e.button !== 0) return;
      pointers[e.pointerId] = { x: e.clientX, y: e.clientY };
      dragged = false;
      pinch = 0;
    });

    frame.addEventListener("pointermove", function (e) {
      var last = pointers[e.pointerId];
      if (!last) return;
      var ids = Object.keys(pointers), scale = view.w / svg.getBoundingClientRect().width;
      if (ids.length === 1) {
        var dx = e.clientX - last.x, dy = e.clientY - last.y;
        if (!dragged && Math.abs(dx) + Math.abs(dy) < 4) return;
        if (!dragged) { frame.setPointerCapture(e.pointerId); frame.classList.add("is-dragging"); hide(); }
        dragged = true;
        view.x -= dx * scale;
        view.y -= dy * scale;
        apply();
      } else if (ids.length === 2) {
        var other = pointers[ids[0] === String(e.pointerId) ? ids[1] : ids[0]];
        var dist = Math.hypot(e.clientX - other.x, e.clientY - other.y);
        if (pinch) {
          var mid = toMap((e.clientX + other.x) / 2, (e.clientY + other.y) / 2);
          zoomAt(dist / pinch, mid.x, mid.y);
        }
        pinch = dist;
        dragged = true;
      }
      pointers[e.pointerId] = { x: e.clientX, y: e.clientY };
    });

    function release(e) {
      delete pointers[e.pointerId];
      if (!Object.keys(pointers).length) frame.classList.remove("is-dragging");
      pinch = 0;
    }

    frame.addEventListener("pointerup", release);
    frame.addEventListener("pointercancel", release);
    /* A drag that ends on a station is not a click on it; a click on a track picks that line. */
    frame.addEventListener("click", function (e) {
      if (dragged) { e.preventDefault(); e.stopPropagation(); dragged = false; return; }
      var track = e.target.closest(".mm-line");
      if (track) focusLine(track.dataset.line);
    }, true);

    root.querySelectorAll("[data-zoom]").forEach(function (b) {
      b.addEventListener("click", function () {
        var kind = b.dataset.zoom;
        if (kind === "reset") {
          view = { x: base.x, y: base.y, w: base.w, h: base.h };
          focusLine(null);
          find.value = "";
          search(false);
          apply();
          return;
        }
        zoomAt(kind === "in" ? 1.5 : 1 / 1.5, view.x + view.w / 2, view.y + view.h / 2);
      });
    });

    root.addEventListener("keydown", function (e) {
      if (e.key === "Escape") root.querySelector('[data-zoom="reset"]').click();
    });
    apply();
  }

  function init() {
    document.querySelectorAll(".nb-metro").forEach(function (root) {
      if (root.dataset.nbBuilt) return;
      root.dataset.nbBuilt = "1";
      setup(root);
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
