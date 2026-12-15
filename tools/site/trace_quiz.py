"""Questions for quiz mode in the pointer animation: predict the next step before the player shows it.

The player (trace.js, trace-quiz.js) stops on a question's step `at`, where line `steps[at]["l"]` is about to run,
and asks one of:
* branch: an `if`, `elif` or `while` test is about to run. Is it True? The line recorded next gives the answer.
* value: an assignment, a `+=` or a call such as `seen.add(x)` is about to run. What does a variable it changes
  hold afterwards? The wrong options are values that variable really holds elsewhere in the run (its value before
  the line first), then one more and one less for an integer, so no option is made up.
* return: the method is about to return. What does it return?
Questions are spread over the run: the run is cut into equal parts, which take turns preferring a value and a
branch question, and each part gets its best moment of that kind: a test that turns out differently from the
last time it ran (the loop finally shrinks) beats one that repeats, and the first run of a line beats a repeat.
Options are display text, formatted as trace-draw.js formats values.
"""
import ast
import math

MAX_ASKED = 5  # questions inside the run; the return question comes on top
STEPS_PER_QUESTION = 8
MAX_OPTIONS = 4
MAX_OPTION_CHARS = 40
MUTATORS = {"append", "appendleft", "add", "pop", "popleft", "remove", "discard", "extend", "insert", "update",
            "clear", "sort", "reverse", "setdefault"}
HEAP_CALLS = {"heappush", "heappop", "heapify", "heappushpop", "heapreplace"}


def fmt(value, nodes):
    """The text trace-draw.js shows for a recorded value (its fmt function)."""
    if value is None:
        return "None"
    if isinstance(value, bool):
        return "True" if value else "False"
    if isinstance(value, str):
        return "'" + value + "'"
    if isinstance(value, float) and value.is_integer():
        return str(int(value))  # JSON 3.0 is the number 3 in JavaScript
    if isinstance(value, list):
        return "[" + ", ".join(fmt(v, nodes) for v in value) + "]"
    if isinstance(value, dict) and "r" in value:
        return value["r"]
    if isinstance(value, dict) and "n" in value:
        node = nodes.get(str(value["n"]))
        return "node(" + fmt(node[0], nodes) + ")" if node else "node"
    return str(value)


def states(steps):
    """[(variables, nodes)] before each step's line runs."""
    out, values, nodes = [], {}, {}
    for step in steps:
        values = {**values, **step["v"]}
        nodes = {**nodes, **step.get("n", {})}
        out.append((values, nodes))
    return out


def statements(func):
    """{line: [statements starting on it]} for the method's own body (nested functions excluded)."""
    found: dict[int, list[ast.stmt]] = {}
    stack = list(func.body)
    while stack:
        node = stack.pop()
        found.setdefault(node.lineno, []).append(node)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            continue
        for field in ("body", "orelse", "finalbody", "handlers"):
            stack += [n for n in getattr(node, field, []) if isinstance(n, (ast.stmt, ast.ExceptHandler))]
    for nodes in found.values():
        nodes.sort(key=lambda n: (n.col_offset, not isinstance(n, (ast.If, ast.While, ast.For))))
    return found


def target_names(node):
    """Variables a simple statement changes: `a`, `a, b`, `count[ch]`, `seen.add(x)`, `heappush(heap, x)`."""
    def base(t):
        while isinstance(t, (ast.Subscript, ast.Attribute)):
            t = t.value
        return [t.id] if isinstance(t, ast.Name) and t.id != "self" else []

    if isinstance(node, ast.Assign):
        out = []
        for t in node.targets:
            for sub in (t.elts if isinstance(t, (ast.Tuple, ast.List)) else [t]):
                out += base(sub)
        return out
    if isinstance(node, (ast.AugAssign, ast.AnnAssign)) and node.value is not None:
        return base(node.target)
    if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
        call = node.value.func
        if isinstance(call, ast.Attribute) and call.attr in MUTATORS:
            return base(call.value)
        name = call.attr if isinstance(call, ast.Attribute) else call.id if isinstance(call, ast.Name) else ""
        if name in HEAP_CALLS and node.value.args:
            return base(node.value.args[0])
    return []


def value_for(node, name):
    """The expression `name` gets: `hi` in `lo, hi = 0, len(a) - 1` gets `len(a) - 1`; otherwise the whole value."""
    if isinstance(node, ast.Assign) and isinstance(node.value, ast.Tuple):
        for target in node.targets:
            if isinstance(target, ast.Tuple) and len(target.elts) == len(node.value.elts):
                for t, v in zip(target.elts, node.value.elts):
                    if isinstance(t, ast.Name) and t.id == name:
                        return v
    return node.value


def worth_asking(node, name, known):
    """Whether `name`'s new value needs working out: `left = 0`, `seen = set()`, `n = len(nums)`, `curr = root`
    do not."""
    if isinstance(node, ast.AugAssign):
        return True  # x += 1 needs x
    value = value_for(node, name)
    if isinstance(node.value, ast.Name):
        return False  # curr = root: the answer is already on screen (a swap `a, b = b, a` is still asked)
    if value is None or not any(isinstance(n, ast.Name) and n.id in known for n in ast.walk(value)):
        return False
    parts = value.elts if isinstance(value, ast.Tuple) else [value]
    return not all(isinstance(p, ast.Call) and isinstance(p.func, ast.Name) and p.func.id == "len" for p in parts)


def ordered(options, answer):
    """(options sorted for display, index of the answer): numbers ascending, True before False, else by text."""
    def key(text):
        try:
            number = float(text)
        except ValueError:
            number = math.nan
        if not math.isnan(number):
            return (0, number, "")
        return (1 if text in ("True", "False") else 2, 0.0, text if text != "True" else "")
    out = sorted(dict.fromkeys(options), key=key)
    return out, out.index(answer)


def category(value):
    """A value's kind, so a wrong option never stands out by its form alone."""
    if isinstance(value, dict):
        return "node" if "n" in value else "text"
    return "number" if isinstance(value, (int, float)) and not isinstance(value, bool) else type(value).__name__


def choices(value, history, at, nodes_at):
    """(options, answer index): the answer, values from the history nearest in time to `at`, then answer +- 1."""
    right = fmt(value, nodes_at)
    wrong = []
    for _, past, nodes in sorted(history, key=lambda h: abs(h[0] - at)):
        if category(past) != category(value) and past is not None:
            continue
        text = fmt(past, nodes)
        if text != right and text not in wrong:
            wrong.append(text)
    if isinstance(value, bool):
        wrong = ["False" if value else "True"]
    elif isinstance(value, int):
        wrong += [str(value + 1), str(value - 1)]
    wrong = [w for w in dict.fromkeys(wrong) if w != right and len(w) <= MAX_OPTION_CHARS]
    if not wrong or len(right) > MAX_OPTION_CHARS:
        return None
    return ordered([right] + wrong[:MAX_OPTIONS - 1], right)


def history_of(name, all_states, skip):
    """[(step, value, nodes)] for every state where `name` holds a value other than at step `skip`."""
    return [(k, v[name], n) for k, (v, n) in enumerate(all_states) if name in v and k != skip]


def branch_question(code, node, at, steps, all_states):
    body = node.body[0].lineno
    if body == node.lineno or node.test.end_lineno != node.lineno:
        return None
    known = all_states[at][0]
    uses = [n.id for n in ast.walk(node.test) if isinstance(n, ast.Name) and n.id in known]
    if not uses:
        return None  # while True:
    taken = steps[at + 1]["l"] == body
    options, answer = ordered(["True", "False"], "True" if taken else "False")
    return {"at": at, "kind": "branch", "loop": isinstance(node, ast.While),
            "expr": ast.get_source_segment(code, node.test),
            "uses": list(dict.fromkeys(uses)), "options": options, "answer": answer, "taken": taken}


def value_question(node, at, steps, all_states):
    changed = steps[at + 1]["v"]
    name = next((n for n in target_names(node) if n in changed), None)
    if name is None or not worth_asking(node, name, all_states[at][0]):
        return None
    picked = choices(changed[name], history_of(name, all_states, at + 1), at + 1, all_states[at + 1][1])
    if picked is None:
        return None
    options, answer = picked
    step = isinstance(node, ast.AugAssign) and isinstance(node.value, ast.Constant)  # i += 1: little to predict
    return {"at": at, "kind": "value", "name": name, "options": options, "answer": answer, "step": step}


def return_question(node, steps, all_states, returned):
    if not isinstance(node, ast.Return) or node.value is None or returned is None:
        return None
    at = len(steps) - 1
    final = all_states[at]
    history = []
    if isinstance(node.value, ast.Name):
        history = history_of(node.value.id, all_states, -1)
    picked = choices(returned, history, at, final[1])
    if picked is None or len(picked[0]) < 3 and not isinstance(returned, bool):
        return None  # one wrong option, such as None for a list, gives the answer away
    options, answer = picked
    return {"at": at, "kind": "return", "options": options, "answer": answer}


def score(question, steps, seen_lines, outcomes):
    """How good a moment is: a test turning out unlike last time, then the first run of a line, then a repeat;
    `i += 1` ranks lower."""
    line = steps[question["at"]]["l"]
    if question["kind"] == "branch":
        last = outcomes.get(line)
        outcomes[line] = question["taken"]
        return 3 if last is not None and last != question["taken"] else 2 if last is None else 1
    first = line not in seen_lines
    seen_lines.add(line)
    return (2.5 if first else 1.5) - (1 if question.get("step") else 0)


def questions(code, func, steps, returned):
    """The quiz for one recorded run: up to MAX_ASKED moments spread over it, then the return value."""
    if len(steps) < 3:
        return []
    by_line = statements(func)
    all_states = states(steps)
    candidates, seen_lines, outcomes = [], set(), {}
    for at in range(len(steps) - 1):
        found = by_line.get(steps[at]["l"], [])
        if not found:
            continue
        node = found[0]
        if isinstance(node, (ast.If, ast.While)):
            q = branch_question(code, node, at, steps, all_states)
        elif len(found) == 1 and target_names(node):
            q = value_question(node, at, steps, all_states)
        else:
            q = None
        if q:
            candidates.append((score(q, steps, seen_lines, outcomes), q))
    wanted = min(MAX_ASKED, max(1, len(steps) // STEPS_PER_QUESTION))
    span = math.ceil(len(steps) / wanted)
    picked, asked = [], set()
    for part in range(wanted):  # parts alternate between preferring a value and a branch question
        here = [(s, q) for s, q in candidates if part * span <= q["at"] < (part + 1) * span]
        prefer = ("value", "branch")[part % 2]
        if here:
            best = max(here, key=lambda sq: (sq[1]["kind"] == prefer, steps[sq[1]["at"]]["l"] not in asked, sq[0],
                                             -sq[1]["at"]))[1]
            picked.append(best)
            asked.add(steps[best["at"]]["l"])
    last = by_line.get(steps[-1]["l"], [None])[0]
    end = return_question(last, steps, all_states, returned)
    for q in picked:
        q.pop("taken", None)
        q.pop("step", None)
    return picked + ([end] if end else [])
