"""Record one run of a note's optimized solution for the pointer animation on its site page (trace_page.py).

The solution runs under sys.settrace on the input trace_code.py picks. Each line the solution method reaches
is a step holding the variables that changed since the step before (`v`), and, when it works on a linked
list, the nodes whose value or `next` changed (`n`). A note gets an animation (views) when there is something
to draw:
* array: a list or string with pointers into it, drawn as cells, with a window between left/right-style
  pairs; a two-dimensional one is drawn as a grid with its (row, column) cell pointers;
* list: linked-list nodes, with the variables that point at them;
* range: no array, but a lo/hi-style pair of integers (binary search on the answer), drawn on a number line.
A run with nothing to draw still gets the player (code and variables only) when quiz mode has at least
MIN_QUIZ questions for it (trace_quiz.py).
"""
import copy
import json
import math
import random
import sys
from pathlib import Path

import trace_code
import trace_quiz
import trace_say

VERIFY = Path(__file__).resolve().parents[1] / "verify"
if str(VERIFY) not in sys.path:
    sys.path.insert(0, str(VERIFY))

import harness  # noqa: E402

MAX_STEPS = 300
MAX_CELLS = 24  # longer arrays stay text in the variables panel
MAX_GRID = 10
MAX_NODES = 30
MAX_VIEWS = 4
MIN_QUIZ = 2  # questions a run needs to get the player without anything to draw
WINDOW_PAIRS = trace_code.WINDOW_PAIRS


class TooLong(Exception):
    pass


def is_node(value):
    return hasattr(value, "next") and hasattr(value, "val") and not isinstance(value, type)


def is_tree(value):
    return isinstance(value, harness.TreeNode)


def scalar(value):
    return value is None or isinstance(value, (bool, int, str)) or (isinstance(value, float) and math.isfinite(value))


class Recorder:
    """Turns frame variables into JSON, giving every linked-list node a stable number."""

    def __init__(self):
        self.ids: dict[int, int] = {}
        self.keep: list = []  # holds the nodes, so an id() is never reused during the run
        self.nodes: dict[int, str] = {}

    def node_id(self, node):
        if id(node) not in self.ids:
            self.ids[id(node)] = len(self.keep)
            self.keep.append(node)
        return self.ids[id(node)]

    def plain(self, value):
        if is_node(value):
            return {"n": self.node_id(value)}
        if isinstance(value, float) and not math.isfinite(value):
            return {"r": "inf" if value > 0 else "-inf" if value < 0 else "nan"}
        if scalar(value):
            return value if not isinstance(value, str) or len(value) <= 60 else {"r": repr(value[:57]) + "..."}
        if isinstance(value, (list, tuple)) and len(value) <= 60 and all(map(scalar, value)):
            return list(value)
        if (isinstance(value, list) and 0 < len(value) <= MAX_GRID and all(
                isinstance(row, list) and len(row) <= MAX_GRID and all(map(scalar, row)) for row in value)):
            return [list(row) for row in value]
        text = repr(value)
        return {"r": text if len(text) <= 80 else text[:77] + "..."}

    def changed_nodes(self, values):
        """{node: [val, next node]} for every node reachable from `values` whose state changed."""
        out, seen = {}, set()
        for value in values:
            node = value
            while is_node(node) and id(node) not in seen and len(seen) < MAX_NODES:
                seen.add(id(node))
                nxt = node.next
                state = [self.plain(node.val), self.node_id(nxt) if is_node(nxt) else None]
                key = self.node_id(node)
                if self.nodes.get(key) != json.dumps(state):
                    self.nodes[key] = json.dumps(state)
                    out[str(key)] = state
                node = nxt
        return out

    def returned(self, value):
        if is_node(value):
            vals, seen = [], set()
            while is_node(value) and id(value) not in seen and len(vals) < MAX_NODES:
                seen.add(id(value))
                vals.append(value.val)
                value = value.next
            return {"r": repr(vals)}
        if is_tree(value):
            return {"r": repr(harness.tree_to_list(value))}  # a returned tree reads as its level order
        return self.plain(value)


INNER_STEPS = 50  # with partial=True, lines run in helpers may be this many times max_steps before the run stops


def record(code, method, args, max_steps=MAX_STEPS, partial=False):
    """(steps, returned value, whether linked-list nodes appeared) for one call of Solution().method(**args).

    With partial=True a run that raises or passes max_steps (a bug that loops forever) keeps its steps, and the
    returned value says how it ended: {"r": "IndexError: ...", "stop": "error"} or {"r": ..., "stop": "loop"};
    lines run inside helpers count towards the limit too, so a helper that loops forever is stopped as well.
    """
    ns = harness.ns_from(code)
    target = getattr(ns["Solution"], method).__code__
    rec, steps, last, outer, result = Recorder(), [], {}, [], {}
    inner = [0]

    def helper(frame, event, arg):
        if event == "line":
            inner[0] += 1
            if inner[0] > INNER_STEPS * max_steps:
                raise TooLong
        return helper

    def local(frame, event, arg):
        if frame is not outer[0]:
            return None
        if event == "line":
            if len(steps) >= max_steps:
                raise TooLong
            values = {k: v for k, v in frame.f_locals.items() if k != "self" and not callable(v)}
            now = {k: json.dumps(rec.plain(v)) for k, v in values.items()}
            step = {"l": frame.f_lineno, "v": {k: json.loads(v) for k, v in now.items() if last.get(k) != v}}
            nodes = rec.changed_nodes(values.values())
            if nodes:
                step["n"] = nodes
            last.clear()
            last.update(now)
            steps.append(step)
        elif event == "return":
            result["value"] = rec.returned(arg)
        return local

    def tracer(frame, event, arg):
        if frame.f_code is target and not outer:
            outer.append(frame)
            return local
        return helper if partial and frame.f_code.co_filename == "<md>" else None

    random.seed(0)
    sys.settrace(tracer)
    try:
        getattr(ns["Solution"](), method)(**args)
    except Exception as error:  # noqa: BLE001 - kept only when asked for
        if not partial:
            raise
        if isinstance(error, (TooLong, RecursionError)):
            result["value"] = {"r": "never finishes" if isinstance(error, TooLong) else "recurses forever",
                               "stop": "loop"}
        else:
            text = f"{type(error).__name__}: {error}"
            result["value"] = {"r": text if len(text) <= 80 else text[:77] + "...", "stop": "error"}
    finally:
        sys.settrace(None)
    return steps, result.get("value"), bool(rec.keep)


def values_of(steps, name):
    return [s["v"][name] for s in steps if name in s["v"]]


def drawable(steps, name):
    """Whether `name` is ever a short list or string (cells) or a small list of lists (grid)."""
    return any(isinstance(v, (list, str)) and 1 < len(v) <= MAX_CELLS for v in values_of(steps, name))


def views_for(func, steps, linked):
    found, cells = trace_code.pointers(func)
    views = []
    if linked:
        held = [k for k in dict.fromkeys(k for s in steps for k, v in s["v"].items() if isinstance(v, dict) and "n" in v)]
        views.append({"kind": "list", "pointers": held[:5]})
    for name in dict.fromkeys(list(found) + list(cells)):  # parameters first, then locals as they are made
        if drawable(steps, name):
            ptrs = found.get(name, [])
            window = next(([a, b] for a, b in WINDOW_PAIRS if a in ptrs and b in ptrs), None)
            ptrs = ((window or []) + [p for p in ptrs if p not in (window or [])])[:4]  # the pair first, in order
            view = {"kind": "array", "name": name, "pointers": ptrs, "cells": cells.get(name, [])[:2], "window": window}
            if window and window[1] in trace_code.open_ends(func):
                view["open"] = True  # [lo, hi): the band stops before hi
            views.append(view)
    if not views:
        ints = {n for s in steps for n, v in s["v"].items() if isinstance(v, int) and not isinstance(v, bool)}
        pair = next(([a, b] for a, b in WINDOW_PAIRS if a in ints and b in ints), None)
        if pair:
            mid = trace_code.midpoint(func, *pair)
            views.append({"kind": "range", "pair": pair, "mid": mid if mid in ints else None})
    return views[:MAX_VIEWS]


def trace_note(path, entry):
    """The animation data for one note, or None when it has nothing to draw."""
    text = Path(path).read_text(encoding="utf-8")
    blocks = harness.blocks_of(path)
    if not blocks:
        return None
    code = blocks[-1]
    func = trace_code.solution_method(code, (entry or {}).get("method"))
    if func is None:
        return None
    params = [a.arg for a in func.args.args[1:]]
    source = "dry run"
    args = trace_code.dry_run_input(text, params)
    if args is None:
        source, args = "example", trace_code.example_input(entry, params)
    if args is None:
        return None
    types = dict(zip(params, (entry or {}).get("params", [])))
    linked = trace_code.list_params(func) | {p for p, t in types.items() if t == "ListNode"}
    trees = trace_code.tree_params(func) | {p for p, t in types.items() if t == "TreeNode"}
    shown = trace_code.show_input(args)  # before the run: a solution may change its input in place
    build = {**{k: harness.build_list for k in linked}, **{k: harness.build_tree for k in trees}}
    call = {k: build[k](v) if k in build and isinstance(v, list) else copy.deepcopy(v) for k, v in args.items()}
    try:
        steps, returned, nodes = record(code, func.name, call)
    except Exception:  # noqa: BLE001 - over MAX_STEPS, or an input this solution was never meant for
        return None
    views = views_for(func, steps, nodes)
    quiz = trace_quiz.questions(code, func, steps, returned)
    if len(steps) < 3 or not views and len(quiz) < MIN_QUIZ:
        return None
    data = {"input": shown, "source": source, "code": code.rstrip("\n").split("\n"),
            "views": views, "steps": steps, "returned": returned}
    if quiz:
        data["quiz"] = quiz
    data["say"] = trace_say.narrate(code, func, steps, returned)
    return data
