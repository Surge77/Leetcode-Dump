"""Pictures of the trees, grids and graphs that notes write as lists, drawn from the note's own example.

`root = [3,9,20,null,null,15,7]` is hard to read as a list. A binary tree and a grid become plain text, an edge list
becomes a Mermaid diagram. A picture stands between MARKERS, under the example in the Problem Statement and, when the
Dry Run uses another input, under the Dry Run's first line. Trees are found by themselves (a parameter or an answer
of type TreeNode); SPECS says how to read the grids and graphs. `python tools/pictures.py` writes the pictures and
tools/tests/test_pictures.py redraws them, so a picture always shows the input next to it.
"""
import ast
import re
from typing import Any, Callable

START, END = "<!-- generated:picture -->", "<!-- /generated:picture -->"
BLOCK_RE = re.compile(rf"\n*{re.escape(START)}\n.*?\n{re.escape(END)}", re.S)
EXAMPLE_RE = re.compile(r"^\* \*\*Example:\*\* (.+)$", re.M)
CONSTRAINTS_RE = re.compile(r"^\* \*\*Constraints:\*\* .+$", re.M)
DRY_RUN_RE = re.compile(r"^## Dry Run\n\n(.+)$", re.M)
VALUE_RE = re.compile(r"(\w+) = ")
TREE_NAMES = {"root", "root1", "root2", "subRoot", "p", "q"}  # a list under one of these names is a binary tree
WORDS = {"null": "None", "true": "True", "false": "False", "INF": "'INF'"}
MIN_NODES = 3  # one edge needs no picture


def literal(text):
    """The value of `[1,null,2]`, or None when the text is something else."""
    try:
        return ast.literal_eval(re.sub(r"\b(null|true|false|INF)\b", lambda m: WORDS[m.group(1)], text))
    except (SyntaxError, ValueError):
        return None


def named_values(text):
    """{name: value} from every `name = value, other = value` in backticks."""
    out = {}
    for part in re.findall(r"`([^`]+)`", text):
        pieces = VALUE_RE.split(part)  # ["", name, value, name, value, ...]
        for name, value in zip(pieces[1::2], pieces[2::2]):
            if not pieces[0] and literal(value.strip().rstrip(",")) is not None:
                out[name] = literal(value.strip().rstrip(","))
    return out


# ---------------------------------------------------------------- trees

def nest(values):
    """[3,9,20,null,null,15,7] -> (3, (9, None, None), (20, (15, ...), (7, ...))); None for an empty tree."""
    if not values or values[0] is None:
        return None
    nodes = [None if v is None else [v, None, None] for v in values]
    children = iter(nodes[1:])
    for node in filter(None, nodes):
        node[1], node[2] = next(children, None), next(children, None)
    return nodes[0]


def draw_node(node):
    """(lines, column where the value starts, column after it) of a node with everything below it."""
    label = str(node[0])
    left, right = (draw_node(child) if child else None for child in node[1:])
    if left is None and right is None:
        return [label], 0, len(label)
    lines, l_from, l_to = left or ([], 0, 0)
    r_lines, r_from, r_to = right or ([], 0, 0)
    width = max((len(line) for line in lines), default=0)
    start = width + 1 if left else 0
    # the arms: `_` from the value to a slash that stands above the middle of the child
    top, slashes = " " * start + label, ""
    if left:
        at = (l_from + l_to) // 2
        top = " " * (at + 1) + "_" * (start - at - 1) + label
        slashes = " " * at + "/"
    shift = start + len(label) + (1 if right else 0)
    if right:
        at = shift + (r_from + r_to - 1) // 2
        top += "_" * (at - start - len(label))
        slashes = slashes.ljust(at) + "\\"
    rows = max(len(lines), len(r_lines))
    below = [(lines[i] if i < len(lines) else "").ljust(shift) + (r_lines[i] if i < len(r_lines) else "")
             for i in range(rows)]
    return [top, slashes, *(line.rstrip() for line in below)], start, start + len(label)


def tree(values):
    root = nest(values)
    return draw_node(root)[0] if root else ["(empty)"]


def side_by_side(named):
    """Pictures next to each other, each under its name; a single one needs no name."""
    if len(named) == 1:
        return "\n".join(named[0][1])
    columns = []
    for name, lines in named:
        column = [f"{name}:", *lines]
        width = max(map(len, column))
        columns.append([line.ljust(width) for line in column])
    height = max(map(len, columns))
    rows = [[c[i] if i < len(c) else " " * len(c[0]) for c in columns] for i in range(height)]
    return "\n".join("     ".join(row).rstrip() for row in rows)


# ---------------------------------------------------------------- grids and graphs

def grid(rows, show: Callable[[Any], str] = str):
    cells = [[show(v) for v in row] for row in rows]
    width = max(len(c) for row in cells for c in row)
    return "\n".join(" ".join(c.rjust(width) for c in row) for row in cells)


def graph(edges, directed=False, nodes=(), names=None, down=False):
    """A Mermaid diagram of (from, to) or (from, to, weight) edges; `nodes` adds the ones without an edge."""
    order = list(dict.fromkeys([*nodes, *(v for e in edges for v in e[:2])]))
    if not edges or len(order) < MIN_NODES:
        return None
    ids = {v: f"n{i}" for i, v in enumerate(order)}
    lines = [f"graph {'TD' if down else 'LR'}"]
    lines += [f'    {ids[v]}(["{(names or {}).get(v, v)}"])' for v in order]
    arrow = "-->" if directed else "---"
    lines += [f"    {ids[e[0]]} {arrow}{f'|{e[2]}|' if len(e) > 2 else ''} {ids[e[1]]}" for e in edges]
    return "\n".join(lines)


def neighbors(lists, directed=False, first=0):
    """Edges of an adjacency list; an undirected edge stands in it twice and is drawn once."""
    pairs = [(u, v) for u, near in enumerate(lists, first) for v in near]
    return pairs if directed else [(u, v) for u, v in pairs if u < v]


def word_edges(a):
    words = list(dict.fromkeys([a["beginWord"], *a["wordList"]]))
    return [(u, v) for i, u in enumerate(words) for v in words[i + 1:] if sum(x != y for x, y in zip(u, v)) == 1]


def letter_order(words):
    """The edges of the alien dictionary: the first difference between two neighboring words."""
    firsts = (next(((x, y) for x, y in zip(u, v) if x != y), None) for u, v in zip(words, words[1:]))
    return [edge for edge in firsts if edge]


def stones(points):
    taken = set(map(tuple, points))
    return grid([["o" if (r, c) in taken else "." for c in range(max(c for _, c in taken) + 1)]
                 for r in range(max(r for r, _ in taken) + 1)])


def edge_list(name, directed=False, first=0):
    return lambda a: graph(a[name], directed, range(first, first + a.get("n", 0)))


def rows_of(name, show: Callable[[Any], str] = str):
    return lambda a: grid(a[name], show)


# number -> the picture for {parameter: value}
SPECS = {
    **{n: rows_of("grid") for n in (200, 695, 778, 827, 994, 1020, 1730)},
    130: rows_of("board"), 909: rows_of("board"), 286: rows_of("rooms"), 417: rows_of("heights"),
    542: rows_of("mat"), 733: rows_of("image"), 1631: rows_of("heights"), 1926: rows_of("maze"),
    1368: rows_of("grid", lambda v: " →←↓↑"[v]),
    947: lambda a: stones(a["stones"]),
    126: lambda a: graph(word_edges(a)), 127: lambda a: graph(word_edges(a)),
    269: lambda a: graph(letter_order(a["words"]), True),
    133: lambda a: graph(neighbors(a["adjList"], first=1)),
    547: lambda a: graph([(u, v) for u, row in enumerate(a["isConnected"]) for v, x in enumerate(row) if x and u < v],
                         nodes=range(len(a["isConnected"]))),
    785: lambda a: graph(neighbors(a["graph"])),
    802: lambda a: graph(neighbors(a["graph"], directed=True), True, range(len(a["graph"]))),
    841: lambda a: graph(neighbors(a["rooms"], directed=True), True),
    815: lambda a: graph([(f"bus {i}", f"stop {s}") for i, stops in enumerate(a["routes"]) for s in stops]),
    1857: lambda a: graph(a["edges"], True, names={i: f"{i}: {c}" for i, c in enumerate(a["colors"])}),
    **{n: lambda a: graph([(b, c) for c, b in a["prerequisites"]], True, range(a["numCourses"])) for n in (207, 210)},
    1466: edge_list("connections", directed=True),
    1192: edge_list("connections"), 1319: edge_list("connections"), 886: edge_list("dislikes", first=1),
    **{n: edge_list("edges") for n in (261, 310, 323, 684, 1334, 1489, 2846)},
    1976: edge_list("roads"), 743: edge_list("times", directed=True, first=1), 787: edge_list("flights", directed=True),
    332: lambda a: graph(a["tickets"], True),
    399: lambda a: graph([(*e, v) for e, v in zip(a["equations"], a["values"])], True),
    2360: lambda a: graph([(u, v) for u, v in enumerate(a["edges"]) if v != -1], True, range(len(a["edges"]))),
    2836: lambda a: graph(list(enumerate(a["receiver"])), True),
    1483: lambda a: graph([(p, v) for v, p in enumerate(a["parent"]) if p != -1], True, down=True),
}


# ---------------------------------------------------------------- notes

def fenced(body):
    return f"{START}\n```{'mermaid' if body.startswith('graph ') else 'text'}\n{body}\n```\n{END}"


def trees_in(values):
    return [(name, tree(v)) for name, v in values.items() if name in TREE_NAMES and isinstance(v, list)]


def picture(number, values, answer=None):
    """The picture of one input (and of the answer, when that is a tree), or None."""
    if number in SPECS:
        try:
            return SPECS[number](values)
        except (KeyError, IndexError, TypeError, ValueError):  # the line does not show the whole input
            return None
    drawn = trees_in(values) + ([("answer", tree(answer))] if isinstance(answer, list) else [])
    return side_by_side(drawn) if drawn else None


def with_pictures(text, number, returns_tree=False):
    """The note with its pictures drawn again; unchanged when it has no tree, grid or graph to show."""
    text = BLOCK_RE.sub("", text)
    example, limits = EXAMPLE_RE.search(text), CONSTRAINTS_RE.search(text)
    if not example or not limits:
        return text
    given, _, result = example.group(1).partition(" → ")
    shown = re.match(r"`([^`]+)`", result)
    first = picture(number, named_values(given), literal(shown.group(1)) if shown and returns_tree else None)
    inputs = picture(number, named_values(given))
    dry = DRY_RUN_RE.search(text)
    second = picture(number, named_values(dry.group(1))) if dry else None
    if dry and second and second != inputs:  # the later place first, so the earlier offsets stay right
        text = f"{text[:dry.end()]}\n\n{fenced(second)}{text[dry.end():]}"
    if first:
        text = f"{text[:limits.end()]}\n\n{fenced(first)}{text[limits.end():]}"
    return text
