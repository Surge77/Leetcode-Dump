/* Quiz mode for the pointer animation (trace.js): predict the next step before the player shows it.
 *
 * tools/site/trace_quiz.py picks the questions: whether a test is True, what a variable holds after a line,
 * what the method returns. With "Quiz me" on, the player stops on each question's step with the line about to
 * run highlighted; it cannot move past the question until it is answered (digits 1-4 answer from the keyboard).
 * An answer is marked right or wrong, explained from the variables on screen, and the player steps forward so
 * the line's effect shows. At the end: the score and the best score for the page (localStorage). The choice of
 * quiz mode is remembered for every note.
 */
(function (root) {
  "use strict";

  var ON_KEY = "nb-quiz";
  var BEST_KEY = "nb-quiz-best:";

  /* Where the player may go from `at` towards `k`: never past a question not yet answered. */
  function clamp(questions, answered, at, k) {
    if (k <= at) return k;
    for (var i = 0; i < questions.length; i++) {
      if (answered[i] === undefined && questions[i].at >= at && questions[i].at < k) return questions[i].at;
    }
    return k;
  }

  /* The index of the question asked at step `at`, or -1. */
  function questionAt(questions, at) {
    for (var i = 0; i < questions.length; i++) if (questions[i].at === at) return i;
    return -1;
  }

  function prompt(q, lineNo) {
    if (q.kind === "branch") return "Line " + lineNo + " checks this. Is it True?";
    if (q.kind === "value") return "After line " + lineNo + " runs, what is " + q.name + "?";
    return "What does it return?";
  }

  /* Why the answer is right, from the variables before (`now`) and after (`next`) the line. */
  function explain(q, now, next, fmt) {
    var right = q.options[q.answer];
    if (q.kind === "branch") {
      var values = q.uses.map(function (n) { return n + " = " + fmt(now.vars[n], now.nodes); }).join(", ");
      var then = right === "True" ? (q.loop ? "the loop body runs" : "its block runs")
        : (q.loop ? "the loop ends" : "its block is skipped");
      return values + ", so it is " + right + ": " + then + " (line " + next.line + " is next).";
    }
    if (q.kind === "value") {
      var before = now.vars[q.name];
      return before === undefined ? q.name + " is now " + right + "."
        : q.name + " was " + fmt(before, now.nodes) + " and is now " + right + ".";
    }
    return "It returns " + right + ".";
  }

  function store(key, value) {
    try {
      if (value === undefined) return localStorage.getItem(key);
      localStorage.setItem(key, value);
    } catch (e) { /* private mode */ }
    return null;
  }

  /* Quiz mode for one player. `api`: el, fmt, go(k), stop(), states, controls (buttons to disable). */
  function create(data, api) {
    var questions = data.quiz, answered = [], on = false, shown = -1;
    var toggle = api.el("button", "nb-tb nb-quiz-toggle", "Quiz me");
    toggle.type = "button";
    toggle.title = "Predict each step before it runs";
    var tally = api.el("span", "nb-quiz-tally");
    var panel = api.el("div", "nb-quiz");
    panel.setAttribute("role", "group");
    panel.setAttribute("aria-label", "Question");
    panel.hidden = true;
    var live = api.el("p", "nb-quiz__live");
    live.setAttribute("aria-live", "polite");

    function score() {
      return answered.filter(function (a, i) { return a === questions[i].answer; }).length;
    }

    function updateTally() {
      var count = answered.filter(function (a) { return a !== undefined; }).length;
      tally.textContent = on ? score() + " / " + count + " right" : "";
    }

    function setOn(value) {
      on = value;
      toggle.setAttribute("aria-pressed", on ? "true" : "false");
      store(ON_KEY, on ? "1" : "0");
      answered = [];
      updateTally();
      api.go(0);
    }

    function intro() {
      panel.textContent = "";
      panel.appendChild(api.el("p", "nb-quiz__ask", "The player stops " + questions.length + " times to ask what happens next."));
      panel.appendChild(api.el("p", "nb-quiz__why", "Press Play (Space) or Forward (Right arrow) to start; answer with a click or 1-4."));
    }

    /* The score, under the last verdict when `keep` is true. */
    function finish(keep) {
      var right = score(), best = null, path = BEST_KEY + location.pathname;
      try { best = JSON.parse(store(path) || "null"); } catch (e) { best = null; }
      if (!best || right > best.right) {
        best = { right: right, of: questions.length };
        store(path, JSON.stringify(best));
      }
      if (!keep) panel.textContent = "";
      panel.appendChild(api.el("p", "nb-quiz__ask", "You got " + right + " of " + questions.length + " right."));
      panel.appendChild(api.el("p", "nb-quiz__why", "Best on this note: " + best.right + " of " + best.of + "."));
      var again = api.el("button", "nb-tb", "Try again");
      again.type = "button";
      again.addEventListener("click", function () { setOn(true); });
      panel.appendChild(again);
    }

    function showQuestion(i, at) {
      var q = questions[i], now = api.states[at], chosen = answered[i];
      panel.textContent = "";
      panel.appendChild(api.el("p", "nb-quiz__ask", prompt(q, now.line)));
      if (q.kind === "branch") panel.appendChild(api.el("code", "nb-quiz__expr", q.expr));
      var list = api.el("div", "nb-quiz__options");
      q.options.forEach(function (text, k) {
        var b = api.el("button", "nb-quiz__option", (k + 1) + ". " + text);
        b.type = "button";
        if (chosen !== undefined) {
          b.disabled = true;
          if (k === q.answer) b.classList.add("nb-quiz__option--right");
          else if (k === chosen) b.classList.add("nb-quiz__option--wrong");
        } else {
          b.addEventListener("click", function () { answer(i, k, at); });
        }
        list.appendChild(b);
      });
      panel.appendChild(list);
      if (chosen !== undefined) {
        var verdict = chosen === q.answer ? "Right. " : "Not quite. ";
        panel.appendChild(api.el("p", "nb-quiz__why", verdict + explain(q, now, api.states[at + 1], api.fmt)));
      }
    }

    function answer(i, k, at) {
      answered[i] = k;
      updateTally();
      live.textContent = (k === questions[i].answer ? "Right" : "Not quite") + ": " + questions[i].options[questions[i].answer];
      shown = i;
      api.go(at + 1);
    }

    /* Called by the player after each render; returns true while a question blocks the way forward. */
    function render(at) {
      panel.hidden = !on;
      api.controls.forEach(function (c) { c.classList.remove("nb-quiz-wait"); });
      if (!on) return false;
      var i = questionAt(questions, at), open = i !== -1 && answered[i] === undefined, last = api.states.length - 1;
      if (i !== -1) {
        showQuestion(i, at);
        shown = -1;
      } else if (shown !== -1 && questions[shown].at === at - 1) {
        showQuestion(shown, at - 1);  /* keep the verdict up while its line's effect shows */
        if (at === last) finish(true);
      } else if (at === last) {
        finish(false);
      } else if (at === 0) {
        intro();
      } else {
        panel.hidden = true;
      }
      if (open) api.controls.forEach(function (c) { c.classList.add("nb-quiz-wait"); });
      return open;
    }

    function key(event, at) {
      var i = questionAt(questions, at), n = Number(event.key);
      if (!on || i === -1 || answered[i] !== undefined || !(n >= 1 && n <= questions[i].options.length)) return false;
      answer(i, n - 1, at);
      return true;
    }

    toggle.addEventListener("click", function () { setOn(!on); });
    on = store(ON_KEY) === "1";
    toggle.setAttribute("aria-pressed", on ? "true" : "false");
    return {
      toggle: toggle, tally: tally, panel: panel, live: live, render: render, key: key,
      clamp: function (at, k) { return on ? clamp(questions, answered, at, k) : k; }
    };
  }

  var api = { create: create, clamp: clamp, questionAt: questionAt, explain: explain, prompt: prompt };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.NBTraceQuiz = api;
})(this);
