"""Record the calls of a note's recursive function for the call tree under its Dry Run heading (tree_page.py).

A function is recursive when its own body calls it: `dfs(...)` inside `def dfs`, or `self.solve(...)` inside the
method `solve`. The brute force and the optimized solution each run once under sys.settrace on the input the
pointer animation uses, if they recurse, and every call of the first such function becomes a node: the arguments
that vary between calls, and the value it returns. Calls from outside it (the grid loop that starts a DFS at each
cell) are roots side by side. Drawing stops after MAX_CALLS calls (`cut`), which still shows the shape.
A call that returns a value with the same arguments as an earlier finished call is a repeat: plain recursion
solves it again (backtracking, which returns None and keeps its state outside the arguments, has none).
A call answered by a memo is a hit: a call that functools.cache / lru_cache answers (they are swapped for a
recording copy during the run, since the real ones answer in C without a frame), or a call that returns without
calling further after its arguments were seen before, in a function that checks a memo (`if key in memo`).
`events` replays the run: ["c", id] a call starts, ["r", id] it returns, ["h", id] a memo answers it.
When the input is a lone number (fib(n), climbStairs(n)) and the trees are tiny, the next bigger numbers are
tried (`source` "bigger"). Each node also gets a place: x (leaves left to right, a parent above the middle of
its children) and its depth.
"""
import ast
import copy
import functools
import random
import sys
from pathlib import Path

import trace_code
import trace_values
import trace_run

harness = trace_run.harness

MAX_CALLS = 120
MIN_CALLS = 3
SMALL_TREE = 8  # with a lone number as input, a smaller drawing is retried with a bigger number
MAX_LABEL = 22
MEMO_NAMES = {"memo", "cache", "dp", "seen", "visited_memo"}


class TooMany(Exception):
    pass


def recursive_functions(code):
    """[(name, first line)] of functions that call themselves; first line as co_firstlineno counts it."""
    out = []
    for node in ast.walk(ast.parse(code)):
        if not isinstance(node, ast.FunctionDef):
            continue
        for call in ast.walk(node):
            if not isinstance(call, ast.Call) or call is node:
                continue
            f = call.func
            if ((isinstance(f, ast.Name) and f.id == node.name) or (isinstance(f, ast.Attribute) and f.attr == node.name
                                                                     and isinstance(f.value, ast.Name)
                                                                     and f.value.id == "self")):
                first = min([node.lineno] + [d.lineno for d in node.decorator_list])
                out.append((node.name, first, uses_memo(node)))
                break
    return out


def uses_memo(func):
    """Whether the function looks a key up in a memo: `if key in memo`."""
    return any(isinstance(n, ast.Compare) and any(isinstance(op, ast.In) for op in n.ops)
               and any(isinstance(c, ast.Name) and c.id in MEMO_NAMES for c in n.comparators)
               for n in ast.walk(func))


def text(value):
    shown = trace_values.fmt(trace_run.Recorder().plain(value), {})
    return shown if len(shown) <= MAX_LABEL else shown[:MAX_LABEL - 1] + "…"


class Calls:
    """The nodes and events of one run."""

    def __init__(self):
        self.nodes, self.events, self.stack, self.done = [], [], [], {}
        self.name, self.returned_value, self.cut = "", None, False

    def add(self, args, hit=False, value=None):
        if len(self.nodes) >= MAX_CALLS:
            raise TooMany
        node = {"id": len(self.nodes), "parent": self.stack[-1] if self.stack else None, "args": args}
        self.nodes.append(node)
        if hit:
            node.update(hit=True, ret=text(value))
            self.events.append(["h", node["id"]])
        else:
            self.stack.append(node["id"])
            self.events.append(["c", node["id"]])
        return node

    def returned(self, value, memo):
        node = self.nodes[self.stack.pop()]
        node["ret"] = text(value)
        key = repr(sorted(node["args"].items()))
        if key in self.done:
            if memo and not any(n["parent"] == node["id"] for n in self.nodes):
                node["hit"] = True
            elif value is not None:  # backtracking returns None and keeps its state outside the arguments
                node["repeat"] = True
        self.done.setdefault(key, node["id"])
        self.events.append(["r", node["id"]])


def recording_cache(calls, params_of, real):
    """A stand-in for functools.cache / lru_cache that records the calls it answers in the note's own code
    (anything else, such as the typing module's caches, gets the real one)."""
    def cache(fn=None, **kwargs):
        if fn is None or isinstance(fn, int):  # @lru_cache(None), @lru_cache(maxsize=None)
            return cache
        if getattr(getattr(fn, "__code__", None), "co_filename", "") != "<md>":
            return real(**kwargs)(fn) if kwargs else real(fn)
        memo = {}

        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            key = (args, tuple(sorted(kwargs.items())))
            if key in memo:
                calls.add(params_of(fn.__code__, args), hit=True, value=memo[key])
                return memo[key]
            memo[key] = fn(*args, **kwargs)
            return memo[key]

        wrapper.cache_clear = memo.clear  # type: ignore[attr-defined]
        return wrapper
    return cache


def arguments(code, values):
    names = [n for n in code.co_varnames[:code.co_argcount] if n != "self"]
    return {n: text(values[k]) for k, n in enumerate(names) if k < len(values)}


def record(code, method, args):
    """The Calls of Solution().method(**args), or None when nothing in it recurses."""
    found = recursive_functions(code)
    if not found:
        return None
    name, first, memo = found[0]
    calls = Calls()
    root = None

    def local(frame, event, arg):
        if event == "return":
            calls.returned(arg, memo)
        return local

    def tracer(frame, event, arg):
        code_ = frame.f_code
        if code_.co_filename != "<md>" or code_.co_name != name or code_.co_firstlineno != first:
            return None
        names = [n for n in code_.co_varnames[:code_.co_argcount] if n != "self"]
        calls.add({n: text(frame.f_locals.get(n)) for n in names})
        return local

    def params_of(code_, values):
        return arguments(code_, values[1:] if code_.co_varnames[:1] == ("self",) else values)

    saved = functools.cache, functools.lru_cache
    functools.cache = functools.lru_cache = recording_cache(calls, params_of, saved[1])  # type: ignore[assignment]
    try:
        ns = harness.ns_from(code)
        random.seed(0)
        sys.settrace(tracer)
        try:
            root = getattr(ns["Solution"](), method)(**args)
        except TooMany:
            calls.cut = True
        finally:
            sys.settrace(None)
    finally:
        functools.cache, functools.lru_cache = saved
    calls.returned_value, calls.name = root, name
    return calls


def varying(nodes):
    """Keep only the arguments whose value changes between calls (all of them if none does)."""
    names = list(dict.fromkeys(k for n in nodes for k in n["args"]))
    vary = [k for k in names if len({n["args"].get(k) for n in nodes}) > 1] or names
    for n in nodes:
        n["args"] = ", ".join(f"{k}={n['args'][k]}" for k in vary if k in n["args"])


def layout(nodes):
    """x for each node: leaves in call order, a parent over the middle of its children; depth from the root."""
    kids = {n["id"]: [] for n in nodes}
    roots = []
    for n in nodes:
        (kids[n["parent"]] if n["parent"] is not None else roots).append(n["id"])
    nxt = [0]

    def place(i, depth):
        nodes[i]["depth"] = depth
        if not kids[i]:
            nodes[i]["x"] = nxt[0]
            nxt[0] += 1
        else:
            for k in kids[i]:
                place(k, depth + 1)
            nodes[i]["x"] = (nodes[kids[i][0]]["x"] + nodes[kids[i][-1]]["x"]) / 2

    sys.setrecursionlimit(max(sys.getrecursionlimit(), MAX_CALLS * 3))
    for r in roots:
        place(r, 0)
    return nxt[0]


def one_tree(code, method, call):
    """The drawing data for one solution's calls, or None when it does not recurse on this input."""
    try:
        calls = record(code, method, call())
    except Exception:  # noqa: BLE001 - an input this solution was never meant for
        return None
    if calls is None or len(calls.nodes) < MIN_CALLS or not any(n["parent"] is not None for n in calls.nodes):
        return None  # no call, or separate calls that never go deeper
    if calls.stack and not calls.cut:
        return None
    varying(calls.nodes)
    leaves = layout(calls.nodes)
    return {"name": calls.name, "leaves": leaves, "depth": max(n["depth"] for n in calls.nodes), "cut": calls.cut,
            "nodes": calls.nodes, "events": calls.events,
            "returned": None if calls.cut else text(calls.returned_value)}


def tree_note(path, entry):
    """{"input", "source", "trees": [{"which": "Brute force" | "Optimized", ...}]} for the solutions of one note
    that recurse on its input, or None when neither does."""
    blocks = harness.blocks_of(path)
    if not blocks:
        return None
    func = trace_code.solution_method(blocks[-1], (entry or {}).get("method"))
    if func is None:
        return None
    params = [a.arg for a in func.args.args[1:]]
    source, args = "dry run", trace_code.dry_run_input(Path(path).read_text(encoding="utf-8"), params)
    if args is None:
        source, args = "example", trace_code.example_input(entry, params)
    if args is None:
        return None
    types = dict(zip(params, (entry or {}).get("params", [])))
    linked = trace_code.list_params(func) | {p for p, t in types.items() if t == "ListNode"}
    trees = trace_code.tree_params(func) | {p for p, t in types.items() if t == "TreeNode"}
    build = {**{k: harness.build_list for k in linked}, **{k: harness.build_tree for k in trees}}

    def call():
        return {k: build[k](v) if k in build and isinstance(v, list) else copy.deepcopy(v) for k, v in args.items()}

    found = trees_for(blocks, func.name, call)
    lone = next(iter(args)) if len(args) == 1 and isinstance(next(iter(args.values())), int) else None
    if lone and sum(len(t["nodes"]) for t in found) < SMALL_TREE:  # fib(2) draws three calls: try a bigger n
        for n in range(args[lone] + 1, args[lone] + 8):
            args[lone] = n
            found = trees_for(blocks, func.name, call)
            if sum(len(t["nodes"]) for t in found) >= SMALL_TREE:
                source = "bigger"
                break
    return {"input": trace_code.show_input(args), "source": source, "trees": found} if found else None


def trees_for(blocks, method, call):
    found = []
    for which, code in (("Brute force", blocks[0]), ("Optimized", blocks[-1])) if len(blocks) > 1 else ():
        tree = one_tree(code, method, call)
        if tree:
            found.append({"which": which, **tree})
    return found
