"""Say in words what each step of the pointer animation did, for its "What just happened" line (trace.js).

`narrate` returns one sentence per player state: state k (k >= 1) tells what line `steps[k - 1]["l"]` did, read
from what the run recorded next, so it is never a guess:
* a test (`if`, `elif`, `while`): its values and whether it was True, and so which line runs next;
* a `for` header: the loop's next values, or that the loop is over;
* any other line: each variable it changed (`zeros 0 → 1`, or `best = 0` when new), linked-list nodes it
  relinked, or that the variable it sets kept its value;
* the last state: what the method returned.
State 0 has None: the player shows how to start instead.
"""
import ast

import trace_values

MAX_VALUE = 30
MAX_QUOTE = 40
MAX_CHANGES = 3


def short(text, limit=MAX_VALUE):
    return text if len(text) <= limit else text[:limit - 1] + "…"


def value(v, nodes):
    return short(trace_values.fmt(v, nodes))


def quote(code_lines, line):
    """`zeros += value == 0` for line 8, without its comment; empty when too long to read in a sentence."""
    text = code_lines[line - 1].strip()
    hash_at = text.find("  #")
    text = text[:hash_at].rstrip() if hash_at != -1 else text
    return f" `{text}`" if len(text) <= MAX_QUOTE else ""


def names_in(target):
    return [n.id for n in ast.walk(target) if isinstance(n, ast.Name)]


def branch(code, node, line, nxt, before, nodes):
    test = ast.get_source_segment(code, node.test) or "the test"
    names = sorted((n for n in ast.walk(node.test) if isinstance(n, ast.Name) and n.id in before),
                   key=lambda n: n.col_offset)
    uses = list(dict.fromkeys(n.id for n in names))
    taken = nxt == node.body[0].lineno
    if isinstance(node, ast.While):
        then = "the loop body runs" if taken else "it moves on past the loop"
    elif taken:
        then = "its block runs"
    elif node.orelse and nxt == node.orelse[0].lineno:
        elif_ = isinstance(node.orelse[0], ast.If) and node.orelse[0].lineno == nxt
        then = "the elif below is checked" if elif_ else "the else block runs"
    else:
        then = "its block is skipped"
    values = ", ".join(f"{n} = {value(before[n], nodes)}" for n in uses[:MAX_CHANGES])
    return f"Line {line} checks `{short(test, MAX_QUOTE)}`" + (f" with {values}" if values else "") + \
        f": {taken}, so {then}."


def loop(node, line, nxt, after, nodes, first):
    if nxt != node.body[0].lineno:
        return f"Line {line}: nothing left to loop over, so the loop ends."
    shown = ", ".join(f"{n} = {value(after[n], nodes)}" for n in names_in(node.target) if n in after)
    return f"Line {line} starts the {'first' if first else 'next'} pass of the loop" + (f": {shown}." if shown else ".")


def changes(step, before, after_nodes, before_nodes):
    out = []
    for name, new in step["v"].items():
        if name in before:
            out.append(f"{name} {value(before[name], before_nodes)} → {value(new, after_nodes)}")
        else:
            out.append(f"{name} = {value(new, after_nodes)}")
    for key, (val, nxt) in step.get("n", {}).items():
        if key in before_nodes:  # a node seen before whose value or link changed
            target = "None" if nxt is None else value({"n": nxt}, after_nodes)
            out.append(f"node({value(val, after_nodes)}).next → {target}")
    return out


def narrate(code, func, steps, returned):
    """[None, sentence for state 1, ..., sentence for the end] for a run recorded by trace_run.record."""
    if not steps:
        return []
    lines, by_line, all_states = code.split("\n"), trace_values.statements(func), trace_values.states(steps)
    out: list[str | None] = [None]
    looped = set()
    for k in range(1, len(steps) + 1):
        line = steps[k - 1]["l"]
        node = (by_line.get(line) or [None])[0]
        before, before_nodes = all_states[k - 1]
        if k == len(steps):
            if isinstance(node, ast.Return) and node.value is not None:
                out.append(f"Line {line} returns {value(returned, before_nodes)}. Done.")
            else:
                out.append(f"Line {line} ran and the method ended. Done.")
            continue
        after, after_nodes = all_states[k]
        nxt = steps[k]["l"]
        if isinstance(node, (ast.If, ast.While)) and node.body[0].lineno != node.lineno \
                and node.test.end_lineno == node.lineno:
            out.append(branch(code, node, line, nxt, before, before_nodes))
            continue
        if isinstance(node, ast.For) and node.body[0].lineno != node.lineno:
            out.append(loop(node, line, nxt, after, after_nodes, line not in looped))
            looped.add(line)
            continue
        said = changes(steps[k], before, after_nodes, before_nodes)
        targets = trace_values.target_names(node) if node is not None else []
        if said:
            out.append(f"Line {line}{quote(lines, line)}: " + ", ".join(said[:MAX_CHANGES]) +
                       (" and more" if len(said) > MAX_CHANGES else "") + ".")
        elif targets and targets[0] in before:
            kept = value(before[targets[0]], before_nodes)
            out.append(f"Line {line}{quote(lines, line)}: {targets[0]} stays {kept}.")
        else:
            out.append(f"Line {line}{quote(lines, line)} ran; no variable changed.")
    return out
