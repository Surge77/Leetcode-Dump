"""Measure a note's brute force against its optimized solution, for the box under its Approach Ladder
(race_page.py).

* same: both solutions on the input its pointer animation uses (the Dry Run line or LeetCode's first example),
  counted in steps: lines of the note's own code run (sys.settrace on every frame compiled from the note, so
  helpers and recursion count), the unit the animation steps in. A built-in such as max() over a slice is one
  step however much it loops; race_page.py says so where a solution has one (hidden_loops).
* points: both on inputs grown from it (race_inputs.py) at n = 4, 8, 16, ..., timed without tracing (best of
  REPEATS batches), so work inside built-ins counts. Each size is first run traced, as a guard: a solution stops
  growing once a run passes MAX_LINES steps or MAX_SECONDS, takes more than BLOWUP times the steps of the size
  before (exponential: the next size could run for hours, maybe inside a built-in), or raises. A size counts
  only where both solutions return the same answer (in any order), since a grown input can break the problem's
  rules. The chart needs MIN_POINTS such sizes over which the slower solution's time grows at least MIN_GROWTH
  times (a search that finds its answer at once on every input shows nothing); shaped inputs are tried first,
  then tiled ones. A chart where the optimized solution's time grows faster than the brute force's (by more
  than SLOPE_SLACK in the exponent) is dropped: random inputs let that brute force stop early, or blew up the
  numbers, and the picture would teach the opposite of the truth. A bigger input that takes a solution fewer
  steps than the size before let it stop early (the target sat near the front): other random inputs of that size
  are tried, and a chart where a line still drops by more than DIP is not shown.
race_pool.py runs every note in worker processes.
"""
import copy
import gc
import math
import random
import sys
import time
from pathlib import Path

import race_inputs
import trace_code

TOOLS = Path(__file__).resolve().parents[1]
VERIFY = TOOLS / "verify"
for _path in (TOOLS, VERIFY):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import harness  # noqa: E402

SIZES = (4, 8, 16, 32, 64, 128, 256, 512, 1024)
MAX_LINES = 100_000
MAX_SECONDS = 1.0  # one traced run
REPEATS = 5
BATCH_SECONDS = 0.003
BLOWUP = 12  # more than n^3 growth per doubling (8x) plus noise
MIN_POINTS = 3
MIN_GROWTH = 4
SLOPE_SLACK = 0.3
TRIES = 6  # random inputs tried per size before an early stop is accepted
DIP = 0.5  # a size this much faster than the one before measured luck, not growth


class TooLong(Exception):
    pass


def count_lines(code, method, args, limit=MAX_LINES):
    """(lines run, returned value) for Solution().method(**args) from `code`."""
    ns = harness.ns_from(code)
    filename = "<md>"  # harness.ns_from compiles every note block under this name
    count = [0]

    def local(frame, event, arg):
        if event == "line":
            count[0] += 1
            if count[0] > limit:
                raise TooLong
        return local

    def tracer(frame, event, arg):
        return local if frame.f_code.co_filename == filename else None

    solver = ns["Solution"]()
    random.seed(0)
    sys.settrace(tracer)
    try:
        out = getattr(solver, method)(**args)
    finally:
        sys.settrace(None)
    return count[0], out


def plain(value):
    if isinstance(value, harness.ListNode):
        return harness.list_to_py(value)
    if isinstance(value, harness.TreeNode):
        return harness.tree_to_list(value)
    if isinstance(value, (list, tuple)):
        return [plain(v) for v in value]
    if isinstance(value, (set, frozenset)):
        return sorted(map(repr, value))
    return value


def unordered(value):
    return sorted((unordered(v) for v in value), key=repr) if isinstance(value, list) else value


def agree(a, b):
    a, b = plain(a), plain(b)
    return a == b or unordered(a) == unordered(b)


class Note:
    """A note's two solutions and how to call them."""

    def __init__(self, path, entry):
        blocks = harness.blocks_of(path)
        self.ok = len(blocks) >= 2
        if not self.ok:
            return
        self.brute, self.code = blocks[0], blocks[-1]
        func = trace_code.solution_method(self.code, (entry or {}).get("method"))
        self.ok = func is not None
        if func is None:
            return
        self.method = func.name
        params = [a.arg for a in func.args.args[1:]]
        types = dict(zip(params, (entry or {}).get("params", [])))
        self.linked = trace_code.list_params(func) | {p for p, t in types.items() if t == "ListNode"}
        self.trees = trace_code.tree_params(func) | {p for p, t in types.items() if t == "TreeNode"}
        self.args = trace_code.dry_run_input(Path(path).read_text(encoding="utf-8"), params)
        self.source = "dry run"
        if self.args is None:
            self.source, self.args = "example", trace_code.example_input(entry, params)
        self.ok = self.args is not None

    def call(self, args):
        build = {**{k: harness.build_list for k in self.linked}, **{k: harness.build_tree for k in self.trees}}
        return {k: build[k](v) if k in build and isinstance(v, list) else copy.deepcopy(v) for k, v in args.items()}

    def run(self, which, args):
        """(steps, answer, seconds) of one traced run; steps is None when it went past a limit or raised."""
        start = time.perf_counter()
        try:
            lines, out = count_lines(self.brute if which == "brute" else self.code, self.method, self.call(args))
        except Exception:  # noqa: BLE001 - TooLong, RecursionError, or a grown input it was never meant for
            return None, None, time.perf_counter() - start
        return lines, out, time.perf_counter() - start

    def timed(self, which, args):
        """Seconds per call without tracing: the best of REPEATS batches of fresh inputs and fresh objects, with
        the garbage collector off while a batch runs (as timeit does)."""
        cls = harness.ns_from(self.brute if which == "brute" else self.code)["Solution"]
        best, reps = math.inf, 1
        for _ in range(REPEATS):
            calls = [(getattr(cls(), self.method), self.call(args)) for _ in range(reps)]
            random.seed(0)
            gc.disable()
            try:
                start = time.perf_counter()
                for fn, kwargs in calls:
                    fn(**kwargs)
                took = time.perf_counter() - start
            finally:
                gc.enable()
            best = min(best, took / reps)
            reps = max(1, min(200, int(BATCH_SECONDS / max(best, 1e-7))))
        return best


def early_stop(got, last):
    """Whether a solution took fewer steps than on the size before."""
    return any(got[w][0] < last[w] for w in got if w in last)


def measure(note, args, live):
    """{which: (steps, answer, too slow to grow further)} of one traced run of each live solution on `args`."""
    out = {}
    for which in ("brute", "optimized"):
        if live[which]:
            lines, answer, seconds = note.run(which, args)
            out[which] = (lines, answer, lines is None or seconds > MAX_SECONDS)
    return out


def growth(note, mode, seed):
    """Yield the points so far, [[n, brute steps, optimized steps, brute seconds, optimized seconds]], as each
    size is measured (None where a solution has stopped growing)."""
    rng, points, live, last = random.Random(seed), [], {"brute": True, "optimized": True}, {}
    for n in SIZES:
        args = race_inputs.scaled(note.args, n, rng, mode)
        if args is None or not any(live.values()):
            return
        runs = measure(note, args, live)
        for _ in range(TRIES - 1 if mode == "shaped" else 0):  # a tiled input is the same every time
            if any(r[2] for r in runs.values()) or not early_stop(runs, last):
                break
            other = race_inputs.scaled(note.args, n, rng, mode)
            tried = measure(note, other, live)
            if any(r[2] for r in tried.values()):
                break
            if min(tried[w][0] / max(1, last.get(w, 1)) for w in tried) > \
                    min(runs[w][0] / max(1, last.get(w, 1)) for w in runs):
                args, runs = other, tried
        got = {}
        for which, (lines, out, slow) in runs.items():
            if slow or (which in last and lines > max(2000, BLOWUP * last[which])):
                live[which] = False
            if lines is not None:
                got[which] = (lines, out, note.timed(which, args))
                last[which] = lines
        if "brute" in got and "optimized" in got and not agree(got["brute"][1], got["optimized"][1]):
            return  # this input breaks the problem's rules: the sizes after it would mislead too
        if not got:
            return
        pick = [got.get(w, (None, None, None)) for w in ("brute", "optimized")]
        points.append([race_inputs.size_of(args), pick[0][0], pick[1][0], pick[0][2], pick[1][2]])
        yield points


def telling(points):
    """Whether the points can draw a chart: MIN_POINTS sizes timed for both, and time that grows."""
    if sum(p[3] is not None and p[4] is not None for p in points) < MIN_POINTS:
        return False
    runs = [[p[k] for p in points if p[k] is not None] for k in (3, 4)]
    return max(run[-1] / max(run[0], 1e-9) for run in runs) >= MIN_GROWTH


def per_doubling(points, k):
    """How many times column k (3 = brute force, 4 = optimized time) multiplies when n doubles, over the last
    (up to) four sizes it has; None with fewer than two."""
    run = [(p[0], p[k]) for p in points if p[k] is not None][-4:]
    if len(run) < 2 or run[0][0] == run[-1][0] or run[0][1] <= 0:
        return None
    return (run[-1][1] / run[0][1]) ** (1 / math.log2(run[-1][0] / run[0][0]))


def smooth(points):
    """Whether neither line drops by more than DIP from one size to the next."""
    return all(after[k] >= DIP * before[k] for before, after in zip(points, points[1:]) for k in (3, 4)
               if before[k] is not None and after[k] is not None)


def consistent(points):
    """Whether the chart tells the truth: smooth, and the brute force's time grows at least about as fast as the
    optimized solution's."""
    if not smooth(points):
        return False
    b, o = per_doubling(points, 3), per_doubling(points, 4)
    return not (b and o) or math.log2(o) <= math.log2(b) + SLOPE_SLACK


def race_note(path, entry, seed=0):
    """Yield the race for one note piece by piece: {"same": ...} first, then {"points": ..., "mode": ...} each
    time the chart has another size; nothing when the two solutions cannot run on the note's input."""
    note = Note(path, entry)
    if not note.ok:
        return
    brute, b_out, _ = note.run("brute", note.args)
    best, o_out, _ = note.run("optimized", note.args)
    if brute is None or best is None:
        return
    yield {"same": {"input": trace_code.show_input(note.args), "source": note.source, "brute": brute,
                    "optimized": best, "agree": agree(b_out, o_out)}}
    for mode in race_inputs.MODES:
        found = False
        for points in growth(note, mode, seed):
            if telling(points):
                found = True
                yield {"points": [list(p) for p in points], "mode": mode}
        if found:
            return
