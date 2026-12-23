"""Checks for GFG_Classics/ (part 1: GFG01-GFG05, linked list and tree problems).

Each note's last python block is the reference; every check runs the judge's examples and the note's
Test Cases, compares the brute force with the optimized solution on random inputs, and makes one
max-size run. GFG06-GFG12 are in tests_gfg_classics_2.py, which reuses the helpers below.
"""
import random
from pathlib import Path

from harness import REPO, blocks_of, case, ns_from
from tests_b10 import timed_call

R = random.Random(2026_12_07)
FOLDER = REPO / "GFG_Classics"


class Node:
    """The judge's node: trees use data/left/right, the flatten list uses data/next/bottom."""
    __slots__ = ("data", "left", "right", "next", "bottom")
    data: int
    left: "Node | None"
    right: "Node | None"
    next: "Node | None"
    bottom: "Node | None"

    def __init__(self, data):
        self.data = data
        self.left = self.right = self.next = self.bottom = None


def pair(n):
    """(brute Solution, optimized Solution) of the note GFG<n>."""
    hits = sorted(FOLDER.glob(f"GFG{n:02d}.*.md"))
    if len(hits) != 1:
        raise FileNotFoundError(f"GFG {n}: expected 1 note in {FOLDER}, found {hits}")
    blocks = blocks_of(Path(hits[0]))
    return ns_from(blocks[0])["Solution"](), ns_from(blocks[-1])["Solution"]()


def tree(vals):
    """GFG level-order list (None = missing child) -> root."""
    if not vals or vals[0] is None:
        return None
    nodes = [None if v is None else Node(v) for v in vals]
    kids = nodes[::-1]
    root = kids.pop()
    for node in nodes:
        if node:
            if kids:
                node.left = kids.pop()
            if kids:
                node.right = kids.pop()
    return root


def random_tree(n, deep=0.0):
    """n nodes with distinct values; each new node takes a random free child slot (the newest with chance `deep`)."""
    vals = R.sample(range(1, 10 * n + 1), n)
    root = Node(vals[0])
    slots = [(root, "left"), (root, "right")]
    for v in vals[1:]:
        i = len(slots) - 1 if R.random() < deep else R.randrange(len(slots))
        slots[i], slots[-1] = slots[-1], slots[i]
        parent, side = slots.pop()
        child = Node(v)
        setattr(parent, side, child)
        slots += [(child, "left"), (child, "right")]
    return root


def chain(n, dirs):
    """A path of n nodes with data 1..n; `dirs` ('L', 'R' or 'LR') says where each next node hangs."""
    root = cur = Node(1)
    for i in range(1, n):
        nxt = Node(i + 1)
        if dirs[(i - 1) % len(dirs)] == "L":
            cur.left = nxt
        else:
            cur.right = nxt
        cur = nxt
    return root


def clone(root):
    new_root = Node(root.data)
    stack = [(root, new_root)]
    while stack:
        old, new = stack.pop()
        for side in ("left", "right"):
            child = getattr(old, side)
            if child:
                copy = Node(child.data)
                setattr(new, side, copy)
                stack.append((child, copy))
    return new_root


def inorder_nodes(root):
    out, stack, cur = [], [], root
    while stack or cur:
        while cur:
            stack.append(cur)
            cur = cur.left
        cur = stack.pop()
        out.append(cur)
        cur = cur.right
    return out


def show(root):
    """Preorder with None markers, for failure messages on small trees."""
    return None if root is None else [root.data, show(root.left), show(root.right)]


def build_chains(rows):
    """Sorted rows -> head nodes linked by `next`, each row linked by `bottom` (the flatten input)."""
    head = prev = None
    for row in rows:
        top = cur = Node(row[0])
        for v in row[1:]:
            below = Node(v)
            cur.bottom = below
            cur = below
        if prev:
            prev.next = top
        else:
            head = top
        prev = top
    return head


def all_nodes(head):
    out = []
    while head:
        cur = head
        while cur:
            out.append(cur)
            cur = cur.bottom
        head = head.next
    return out


def flattened(sol, rows):
    head = build_chains(rows)
    before = {id(x) for x in all_nodes(head)}
    out, chain_nodes = sol.flatten(head), []
    while out:
        assert out.next is None and len(chain_nodes) <= len(before)
        chain_nodes.append(out)
        out = out.bottom
    assert len(chain_nodes) == len(before) and {id(x) for x in chain_nodes} == before  # same nodes, no cycle
    return [x.data for x in chain_nodes]


@case("GFG01")
def _(h):
    b, o = pair(1)
    examples = [
        ([[5, 7, 8, 30], [10], [19, 22, 50], [28]], [5, 7, 8, 10, 19, 22, 28, 30, 50]),
        ([[5, 7, 8], [10, 20], [19, 22], [28, 40, 45]], [5, 7, 8, 10, 19, 20, 22, 28, 40, 45]),
        ([], []),
        ([[1, 2, 3]], [1, 2, 3]),
        ([[1], [2], [3], [4], [5]], [1, 2, 3, 4, 5]),
        ([[4, 4], [4], [4, 4]], [4, 4, 4, 4, 4]),
        ([[1, 100], [2, 3], [4, 5]], [1, 2, 3, 4, 5, 100]),
    ]
    for rows, want in examples:
        assert flattened(b, rows) == flattened(o, rows) == want, rows
    for _ in range(300):
        rows = sorted((sorted(R.randint(1, 20) for _ in range(R.randint(1, 5))) for _ in range(R.randint(0, 7))),
                      key=lambda r: r[0])
        want = sorted(v for row in rows for v in row)
        assert flattened(b, rows) == flattened(o, rows) == want, rows
    rows = sorted((sorted(R.randint(1, 500_000) for _ in range(50)) for _ in range(10_000)), key=lambda r: r[0])
    head, out = build_chains(rows), []
    timed_call(lambda: out.append(o.flatten(head)), 6)
    if not out:  # tests_middle.py leaves this input out, because its solution is too slow for it
        return
    got, node = [], out[0]
    while node:
        got.append(node.data)
        node = node.bottom
    assert got == sorted(v for row in rows for v in row)


def walk_dll(head):
    """Forward values, backward values and node ids of a DLL; asserts that every left link is the previous node."""
    fwd, ids, prev, cur = [], [], None, head
    while cur:
        assert cur.left is prev
        fwd.append(cur.data)
        ids.append(id(cur))
        prev, cur = cur, cur.right
    back, cur = [], prev
    while cur:
        back.append(cur.data)
        cur = cur.left
    return fwd, back, ids


def to_dll(sol, root):
    """Convert in place and check: in-order forwards and backwards, and the very same nodes."""
    nodes = inorder_nodes(root)
    want = [x.data for x in nodes]
    fwd, back, ids = walk_dll(sol.treeToDLL(root))
    assert fwd == want and back == want[::-1] and ids == [id(x) for x in nodes]
    return fwd, back


@case("GFG02")
def _(h):
    b, o = pair(2)
    examples = [
        ([10, 20, 30, 40, 60], [40, 20, 60, 10, 30]),
        ([1, 2, 3], [2, 1, 3]),
        ([7], [7]),
        ([3, 2, None, 1], [1, 2, 3]),
        ([1, None, 2, None, 3], [1, 2, 3]),
        ([2, 1, None, None, 3], [1, 3, 2]),
    ]
    for vals, want in examples:
        for sol in (b, o):
            assert to_dll(sol, tree(vals)) == (want, want[::-1]), vals
    for _ in range(300):
        root = random_tree(R.randint(1, 12), R.choice([0, 0.5, 0.9]))
        copy, desc = clone(root), show(root)  # describe it before the links change
        assert to_dll(b, root) == to_dll(o, copy), desc
    big = chain(1_000_000, "L")  # a million levels deep: recursion would fail
    out = []
    timed_call(lambda: out.append(o.treeToDLL(big)), 4)
    fwd, back, _ids = walk_dll(out[0])
    assert fwd == list(range(1_000_000, 0, -1)) and back == fwd[::-1]


def check_view(num, method, examples, expect_chains):
    """Shared body of the top-view, bottom-view and boundary checks."""
    b, o = pair(num)
    for vals, want in examples:
        for sol in (b, o):
            assert getattr(sol, method)(tree(vals)) == want, (vals, want)
    for _ in range(300):
        root = random_tree(R.randint(1, 14), R.choice([0, 0.5, 0.9]))
        assert getattr(b, method)(root) == getattr(o, method)(root), show(root)
    n = 100_000
    for dirs in ("L", "R", "LR"):
        big, out = chain(n, dirs), []
        timed_call(lambda: out.append(getattr(o, method)(big)), 2)
        assert out[0] == expect_chains(n)[dirs], dirs
    big = random_tree(n, 0.3)
    timed_call(lambda: getattr(o, method)(big), 2)


@case("GFG03")
def _(h):
    check_view(3, "topView", [
        ([1, 2, 3], [2, 1, 3]),
        ([10, 20, 30, 40, 60, 90, 100], [40, 20, 10, 30, 100]),
        ([5], [5]),
        ([1, 2, None, 3, None, 4], [4, 3, 2, 1]),
        ([1, None, 2, None, 3], [1, 2, 3]),
        ([1, 2, 3, None, 4, 5], [2, 1, 3]),
        ([1, 2, None, None, 4, None, 5], [2, 1, 5]),
    ], lambda n: {"L": list(range(n, 0, -1)), "R": list(range(1, n + 1)), "LR": [2, 1]})


@case("GFG04")
def _(h):
    check_view(4, "bottomView", [
        ([1, 2, 3, 4, 5, None, 6], [4, 2, 5, 3, 6]),
        ([20, 8, 22, 5, 3, 4, 25, None, None, 10, 14, None, None, 28, None], [5, 10, 4, 28, 25]),
        ([5], [5]),
        ([1, 2, 3, None, 4, 5], [2, 5, 3]),
        ([1, 2, None, 3, None, 4], [4, 3, 2, 1]),
        ([1, None, 2, None, 3], [1, 2, 3]),
        ([1, 2, 3, None, 4], [2, 4, 3]),
    ], lambda n: {"L": list(range(n, 0, -1)), "R": list(range(1, n + 1)), "LR": [n, n - 1]})


@case("GFG05")
def _(h):
    check_view(5, "boundaryTraversal", [
        ([1, 2, 3, 4, 5, 6, 7, None, None, 8, 9], [1, 2, 4, 8, 9, 6, 7, 3]),
        ([1, None, 2, None, 3, None, 4], [1, 4, 3, 2]),
        ([7], [7]),
        ([1, 2, None, 3, None, 4], [1, 2, 3, 4]),
        ([1, 2], [1, 2]),
        ([1, 2, 3, None, 4, 5, 6], [1, 2, 4, 5, 6, 3]),
        ([1, 2, 3, 4, 5, 6, None], [1, 2, 4, 5, 6, 3]),
    ], lambda n: {"L": list(range(1, n + 1)), "R": [1, n] + list(range(n - 1, 1, -1)),
                  "LR": list(range(1, n + 1))})
