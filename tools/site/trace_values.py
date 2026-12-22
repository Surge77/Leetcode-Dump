"""Read a recorded run (trace_run.py): its values as text, the state before each step, and what each line changes.
Used by the narration (trace_say.py), the bug replay (bug_run.py) and the call tree (tree_run.py).
"""
import ast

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
