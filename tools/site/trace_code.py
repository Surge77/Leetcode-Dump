"""Read a note's optimized solution for the pointer animation (trace_run.py): what to draw, and on what input.

Arrays and the pointers into them come from the method's code, not from naming conventions:
* a name used as an index points into that array: `nums[left]` gives pointer `left`, `s[i - 1]` gives
  `i - 1` (unless `s[i]` appears too), `nums[i + k]` gives nothing;
* `grid[r][c]` makes (r, c) a cell pointer into a two-dimensional array (`grid[r - 1][c]` keeps its offset);
* a loop variable of `enumerate(arr)`, or of a `range(...)` built from `len(arr)`, points into `arr`;
* a name set from an expression on `len(arr)`, as in `right = len(nums) - 1`, points into `arr` (a name set
  to `len(arr)` itself is a length, `n = len(nums)`, unless it is the right end of a WINDOW_PAIRS pair);
* the partner of a WINDOW_PAIRS pointer (`lo` for `hi`) points into the same array.
Only parameters and names the method assigns count as arrays, so `List[int]` in an annotation does not.

The input is the first line under the note's `## Dry Run` heading when it names every parameter
(`nums = [0,1,1]`, `k = 1`), otherwise LeetCode's first example from tools/verify/official_examples.json.
"""
import ast
import json
import re

# LeetCode parameter types that are plain JSON: `integer[][]`, `list<list<string>>`, a linked list as its values,
# a binary tree in level order.
JSON_TYPES = re.compile(r"^(list<)*(integer|long|double|boolean|string|character|ListNode|TreeNode)(\[\])*(>)*$")
DRY_RUN_RE = re.compile(r"^## Dry Run\s*$", re.M)
# Pointer pairs that bound a window or search space; the second of each may be set to len(arr) itself.
WINDOW_PAIRS = (("left", "right"), ("l", "r"), ("lo", "hi"), ("low", "high"), ("start", "end"))


def index_name(node):
    """The variable an index is built on: `i`, `i + 1`, `right - k`; None for anything else."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub)) and isinstance(node.left, ast.Name):
        return node.left.id if isinstance(node.right, (ast.Constant, ast.Name)) else None
    return None


def index_label(node):
    """`i` for nums[i], `i - 1` for nums[i - 1] (a constant offset); None for anything else, such as i + k."""
    if isinstance(node, ast.Name):
        return node.id
    if (isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub)) and isinstance(node.left, ast.Name)
            and isinstance(node.right, ast.Constant) and isinstance(node.right.value, int)):
        return f"{node.left.id} {'+' if isinstance(node.op, ast.Add) else '-'} {node.right.value}"
    return None


def collapse(labels):
    """Pointer labels with one per variable: a bare `i` wins over `i - 1`; otherwise the first offset seen."""
    bare = {label for label in labels if " " not in label}
    out, seen = [], set()
    for label in labels:
        name = label.split(" ")[0]
        if name in seen or (" " in label and name in bare):
            continue
        seen.add(name)
        out.append(label)
    return out


def len_of(node):
    """`arr` when the expression contains len(arr)."""
    for sub in ast.walk(node):
        if (isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name) and sub.func.id == "len"
                and sub.args and isinstance(sub.args[0], ast.Name)):
            return sub.args[0].id
    return None


def assigned(targets, value):
    """(name, value expression) for `a = x` and `a, b = x, y`; value is None when it cannot be paired."""
    for target in targets:
        if isinstance(target, ast.Name):
            yield target.id, value
        elif isinstance(target, (ast.Tuple, ast.List)):
            values = value.elts if isinstance(value, ast.Tuple) and len(value.elts) == len(target.elts) else None
            for k, t in enumerate(target.elts):
                if isinstance(t, ast.Name):
                    yield t.id, values[k] if values else None


def body_nodes(func):
    """Every node of the function except its annotations, in source order."""
    skip = {id(a.annotation) for a in func.args.args if a.annotation} | ({id(func.returns)} if func.returns else set())
    out, stack = [], list(reversed(func.body))
    while stack:
        node = stack.pop()
        if id(node) in skip or isinstance(node, (ast.FunctionDef, ast.Lambda)):
            continue
        out.append(node)
        stack += reversed([c for c in ast.iter_child_nodes(node) if not (isinstance(node, ast.AnnAssign)
                                                                        and c is node.annotation)])
    return out


def names_of(func, nodes):
    """Parameters and every name the function assigns."""
    names = {a.arg for a in func.args.args[1:]}
    for node in nodes:
        if isinstance(node, ast.Assign):
            names |= {name for name, _ in assigned(node.targets, node.value)}
        elif isinstance(node, (ast.AugAssign, ast.AnnAssign)) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
    return names


RIGHT_ENDS = {b for _, b in WINDOW_PAIRS}


def pointers(func):
    """({array: [pointer names]}, {array: [[row name, column name]]}) in order of first use."""
    nodes = body_nodes(func)
    arrays = names_of(func, nodes)
    found: dict[str, list[str]] = {}
    cells: dict[str, list[list[str]]] = {}

    def add(array, name):
        if array in arrays and name and name.split(" ")[0] not in (array, "_"):
            found.setdefault(array, [])
            if name not in found[array]:
                found[array].append(name)

    for node in nodes:
        if isinstance(node, ast.Subscript):
            inner = node.value
            if isinstance(inner, ast.Name):
                add(inner.id, index_label(node.slice))
            elif isinstance(inner, ast.Subscript) and isinstance(inner.value, ast.Name):
                row, col = index_label(inner.slice), index_label(node.slice)
                if inner.value.id in arrays and row and col and [row, col] not in cells.setdefault(inner.value.id, []):
                    cells[inner.value.id].append([row, col])
        elif isinstance(node, (ast.For, ast.comprehension)):
            it, target = node.iter, node.target
            if not isinstance(it, ast.Call) or not isinstance(it.func, ast.Name):
                continue
            if (it.func.id == "enumerate" and len(it.args) == 1 and not it.keywords  # enumerate(a, 1) counts from 1
                    and isinstance(it.args[0], ast.Name)
                    and isinstance(target, ast.Tuple) and target.elts and isinstance(target.elts[0], ast.Name)):
                add(it.args[0].id, target.elts[0].id)
            elif it.func.id == "range" and isinstance(target, ast.Name) and len_of(it):
                add(len_of(it), target.id)
        elif isinstance(node, ast.Assign):
            for name, value in assigned(node.targets, node.value):
                bare = isinstance(value, ast.Call) and isinstance(value.func, ast.Name) and value.func.id == "len"
                if value is not None and len_of(value) and (not bare or name in RIGHT_ENDS):
                    add(len_of(value), name)
    for array, names in found.items():
        for pair in WINDOW_PAIRS:
            for k in (0, 1):
                if pair[k] in names and pair[1 - k] in arrays and pair[1 - k] not in names:
                    names.append(pair[1 - k])
        names[:] = collapse(names)
    order = {name: k for k, name in enumerate(a.arg for a in func.args.args[1:])}
    for node in nodes:  # then the locals, in the order they are first assigned
        for target in node.targets if isinstance(node, ast.Assign) else []:
            for sub in ast.walk(target):
                if isinstance(sub, ast.Name):
                    order.setdefault(sub.id, len(order))
    rank = lambda name: order.get(name, len(order))  # noqa: E731
    for pairs in cells.values():  # grid[r][c] before grid[r - 1][c]
        pairs.sort(key=lambda rc: " " in rc[0] or " " in rc[1])
    return dict(sorted(found.items(), key=lambda kv: rank(kv[0]))), \
        {k: v for k, v in sorted(cells.items(), key=lambda kv: rank(kv[0])) if v}


def open_ends(func):
    """Right ends of a WINDOW_PAIRS pair set to len(arr) itself: the window is [lo, hi), hi excluded."""
    out = set()
    for node in body_nodes(func):
        if isinstance(node, ast.Assign):
            for name, value in assigned(node.targets, node.value):
                if (name in RIGHT_ENDS and isinstance(value, ast.Call) and isinstance(value.func, ast.Name)
                        and value.func.id == "len"):
                    out.add(name)
    return out


def midpoint(func, low, high):
    """The name assigned from an expression using both `low` and `high`, as in `mid = (lo + hi) // 2`."""
    for node in body_nodes(func):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            used = {n.id for n in ast.walk(node.value) if isinstance(n, ast.Name)}
            if {low, high} <= used:
                return node.targets[0].id
    return None


def solution_method(code, name=None):
    """The Solution method called `name`, or its only public method when `name` is None."""
    tree = ast.parse(code)
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "Solution":
            methods = [m for m in node.body if isinstance(m, ast.FunctionDef) and not m.name.startswith("_")]
            if name is None:
                return methods[0] if len(methods) == 1 else None
            return next((m for m in methods if m.name == name), None)
    return None


def list_params(func):
    """Parameters annotated as a linked list."""
    return {a.arg for a in func.args.args[1:] if a.annotation and "ListNode" in ast.unparse(a.annotation)}


def tree_params(func):
    """Parameters annotated as a binary tree."""
    return {a.arg for a in func.args.args[1:] if a.annotation and "TreeNode" in ast.unparse(a.annotation)}


def dry_run_input(text, params):
    """{param: value} from the first line under ## Dry Run, or None when it does not name every parameter."""
    match = DRY_RUN_RE.search(text)
    if not match:
        return None
    line = next((line for line in text[match.end():].split("\n") if line.strip()), "")
    parts = re.findall(r"`([^`]+)`", line)
    if not parts:
        return None
    try:
        call = ast.parse(f"f({', '.join(parts)})", mode="eval").body
        if not isinstance(call, ast.Call):
            return None
        given = {kw.arg: ast.literal_eval(kw.value) for kw in call.keywords}
    except (SyntaxError, ValueError, TypeError):
        return None
    return given if set(given) == set(params) else None


def example_input(entry, params):
    """{param: value} from LeetCode's first example, or None when a parameter is not plain JSON."""
    if not entry or entry.get("kind") != "function" or not all(JSON_TYPES.match(t) for t in entry.get("params", [])):
        return None
    try:
        values = [json.loads(v) for v in entry["cases"][0]["input"]]
    except (ValueError, KeyError, IndexError):
        return None
    return dict(zip(params, values)) if len(values) == len(params) else None


def show_input(args):
    """The input as the note writes it: `nums = [1, 2], s = "ab"`."""
    return ", ".join(f"{k} = {json.dumps(v, ensure_ascii=False)}" for k, v in args.items())
