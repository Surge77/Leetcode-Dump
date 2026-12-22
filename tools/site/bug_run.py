"""Bug replay: a note's optimized solution next to a copy with one bug from its Bugs to Watch section.

A bug is one entry of tools/bug_replay.json under the note's number:
    {"watch": "lo <= hi", "from": "while lo < hi:", "to": "while lo <= hi:", "input": {"nums": [...], ...}}
`watch` is a piece of the Bugs to Watch bullet it shows, `from` a piece of one line of the optimized (last) python
block, found exactly once, and `to` what that piece becomes in the buggy copy. `input` is an input on which the
buggy copy really goes wrong: a different answer, an error, or a loop that never ends. find_input looks for one in
this order: the note's own Dry Run input (or LeetCode's first example), LeetCode's other examples, then small
random inputs shaped like it (race_inputs.py: sorted stays sorted, distinct stays distinct) on which the optimized
solution and the brute force agree, so the input keeps the problem's rules. The smallest random one wins. An input
written into the file by hand (a sorted matrix, numbers with a common factor) is checked the same way.

replay() runs both copies on the bug's input under trace_run.record and finds the step where they split: the first
step whose line or variables differ. tools/bug_replay.py fills in and checks the inputs; bug_page.py draws them.
"""
import ast
import json
import random
from pathlib import Path

import race_inputs
import race_run
import trace_code
import trace_values
import trace_run
import trace_say

harness = trace_run.harness

CHECK_STEPS = 3000  # enough for any correct run on a small input; a bug past it never finishes
REPLAY_STEPS = 200
SIZES = (2, 3, 4, 5, 6, 8)
TRIES = 25


class BadBug(Exception):
    """The entry does not apply to the note's code."""


def variant(code, frm, to):
    """The code with `frm` replaced by `to`; both must sit on one line and `frm` must occur exactly once."""
    if "\n" in frm or "\n" in to:
        raise BadBug(f"{frm!r} -> {to!r}: a bug changes one line")
    if code.count(frm) != 1:
        raise BadBug(f"{frm!r} occurs {code.count(frm)} times in the optimized code, not once")
    buggy = code.replace(frm, to)
    try:
        ast.parse(buggy)
    except SyntaxError as error:
        raise BadBug(f"{to!r} does not parse: {error}") from None
    return buggy


def changed_line(code, frm):
    return code[:code.index(frm)].count("\n") + 1


def ending(code, method, call, steps=CHECK_STEPS):
    """How a run ends: its JSON-ready returned value, or {"r": ..., "stop": "error" | "loop"}."""
    try:
        _, returned, _ = trace_run.record(code, method, call, max_steps=steps, partial=True)
    except Exception as error:  # noqa: BLE001 - an error before the method starts
        return {"r": f"{type(error).__name__}", "stop": "error"}
    return returned


def goes_wrong(path, entry, bug):
    """Whether the buggy copy ends differently from the correct code on the bug's stored input."""
    note = race_run.Note(path, entry)
    buggy = variant(note.code, bug["from"], bug["to"])
    good = ending(note.code, note.method, note.call(bug["input"]))
    return not (isinstance(good, dict) and "stop" in good) and not same(
        good, ending(buggy, note.method, note.call(bug["input"])))


def same(a, b):
    """Equal answers. Only a list of lists (groups, such as triplets) may come in another order; a flat list is
    positional ([row, column], [first, last]) and must match as it is."""
    if isinstance(a, dict) and "stop" in a or isinstance(b, dict) and "stop" in b:
        return False
    grouped = isinstance(a, list) and a and all(isinstance(x, list) for x in a)
    return a == b or bool(grouped) and race_run.unordered(a) == race_run.unordered(b)


def candidates(note, entry, params, seed):
    """Inputs to try, most familiar first: the note's own, LeetCode's examples, then small random ones."""
    yield note.args
    for case in (entry or {}).get("cases", []):
        try:
            values = [json.loads(v) for v in case["input"]]
        except (ValueError, KeyError):
            continue
        if len(values) == len(params):
            yield dict(zip(params, values))
    rng = random.Random(seed)
    for n in SIZES:
        for _ in range(TRIES):  # shaped only: a tiled copy of a sorted example is no longer sorted
            args = race_inputs.scaled(note.args, n, rng, "shaped")
            if args is not None:
                yield args


def find_input(path, entry, bug, seed=0):
    """(input, how the buggy copy ends) for the first input from candidates() that shows the bug, or None."""
    note = race_run.Note(path, entry)
    if not note.ok:
        raise BadBug("the note's solutions cannot run on its input")
    buggy = variant(note.code, bug["from"], bug["to"])
    params = list(note.args or {})
    for k, args in enumerate(candidates(note, entry, params, seed)):
        good = ending(note.code, note.method, note.call(args))
        if isinstance(good, dict) and "stop" in good:
            continue  # an input the correct code is not meant for
        if k > 0 and not shows_rules(note, args, good):
            continue
        bad = ending(buggy, note.method, note.call(args))
        if not same(good, bad):
            return args, bad
    return None


def shows_rules(note, args, good):
    """Whether a made-up input keeps the problem's rules: the brute force gives the same answer."""
    lines, out, _ = note.run("brute", args)
    return lines is not None and same(trace_run.Recorder().returned(out), good)


def run_data(code, method, call, label):
    func = trace_code.solution_method(code, method)
    assert func is not None
    steps, returned, _ = trace_run.record(code, method, call, max_steps=REPLAY_STEPS, partial=True)
    say: list[str | None] = list(trace_say.narrate(code, func, steps, returned)) if steps else [None]
    stop = returned.get("stop") if isinstance(returned, dict) else None
    reason = returned.get("r") if isinstance(returned, dict) else None
    if stop == "loop":
        say[-1] = "It never finishes: the replay stopped it while it was still looping."
        end = "never finishes (stopped while still looping)"
    elif stop == "error":
        say[-1] = f"It crashes: {reason}."
        end = f"crashes: {reason}"
    else:
        end = "returns " + trace_values.fmt(returned, {})
    return {"label": label, "code": code.rstrip("\n").split("\n"), "steps": steps, "say": say, "end": end}


def split_at(a, b):
    """The first player state (step index) where the two runs differ in line or variables."""
    sa, sb = trace_values.states(a), trace_values.states(b)
    for k in range(min(len(a), len(b))):
        if a[k]["l"] != b[k]["l"] or json.dumps(sa[k][0], sort_keys=True) != json.dumps(sb[k][0], sort_keys=True):
            return k
    return min(len(a), len(b))


def bullet(text, watch):
    """The Bugs to Watch bullet containing `watch`, without its Markdown list and alert markup."""
    for line in text.split("\n"):
        plain = line.lstrip("> ").lstrip("*- ").strip()
        if watch in plain:
            return plain
    raise BadBug(f"no Bugs to Watch bullet contains {watch!r}")


def replay(path, entry, bug):
    """The player data for one bug of one note."""
    note = race_run.Note(path, entry)
    if not note.ok:
        raise BadBug("the note's solutions cannot run on its input")
    buggy = variant(note.code, bug["from"], bug["to"])
    text = Path(path).read_text(encoding="utf-8")
    good = run_data(note.code, note.method, note.call(bug["input"]), "Correct")
    bad = run_data(buggy, note.method, note.call(bug["input"]), "With the bug")
    return {"watch": bullet(text, bug["watch"]), "line": changed_line(note.code, bug["from"]),
            "from": bug["from"].strip(), "to": bug["to"].strip(), "input": trace_code.show_input(bug["input"]),
            "runs": [good, bad], "split": split_at(good["steps"], bad["steps"])}
