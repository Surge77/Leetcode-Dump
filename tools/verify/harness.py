"""Shared helpers for the solution checks in tools/verify.

Every check loads the ```python blocks straight out of a note, executes them,
and compares the result with a brute force or a known answer, so a note can
never drift away from code that actually works.
"""
import contextlib
import io
import os
import re
import sys
import textwrap
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
# Fences may be indented when they sit inside a Markdown list item.
CODE_RE = re.compile(r"^([ \t]*)```python[ \t]*\n(.*?)^\1```", re.S | re.M)
CASES = {}


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right

    def __repr__(self):  # a readable value in failure messages and the site's animation, not an address
        return f"TreeNode({self.val!r})"


class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next


def build_tree(vals):
    """LeetCode level-order list (None = missing) -> root."""
    if not vals or vals[0] is None:
        return None
    nodes = [None if v is None else TreeNode(v) for v in vals]
    kids = nodes[::-1]
    root = kids.pop()
    for node in nodes:
        if node:
            if kids:
                node.left = kids.pop()
            if kids:
                node.right = kids.pop()
    return root


def tree_to_list(root):
    """Root -> LeetCode level-order list without trailing Nones."""
    out, queue = [], [root]
    while queue:
        node = queue.pop(0)
        out.append(node.val if node else None)
        if node:
            queue += [node.left, node.right]
    while out and out[-1] is None:
        out.pop()
    return out


def find_node(root, val):
    stack = [root]
    while stack:
        node = stack.pop()
        if node is None:
            continue
        if node.val == val:
            return node
        stack += [node.left, node.right]
    return None


def build_list(vals):
    head = None
    for v in reversed(vals):
        head = ListNode(v, head)
    return head


def list_to_py(head, limit=10_000):
    out = []
    while head and len(out) < limit:
        out.append(head.val)
        head = head.next
    return out


def case(key):
    def deco(fn):
        if key in CASES:  # a second registration would silently replace the first check
            raise ValueError(f"check {key!r} is registered twice")
        CASES[key] = fn
        return fn
    return deco


GENERATED_DIRS = {".git", "site", "site_src"}  # copies, never notes


_NOTE_INDEX: dict = {}


def _index_notes():
    """{number: [paths]} for every numbered note, from one walk of the repo (generated copies skipped)."""
    found: dict = {}
    for root, dirs, files in os.walk(REPO):
        dirs[:] = [d for d in dirs if d != ".git" and not (Path(root) == REPO and d in GENERATED_DIRS)]
        for name in files:
            number = name.split(".", 1)[0]
            if name.endswith(".md") and number.isdigit():
                found.setdefault(int(number), []).append(Path(root) / name)
    return found


def lc_path(num):
    """The note file for problem `num`. The repo is walked once; a miss or a moved file walks it again."""
    hits = []
    for fresh in (not _NOTE_INDEX, True):
        if fresh:
            _NOTE_INDEX.clear()
            _NOTE_INDEX.update(_index_notes())
        hits = _NOTE_INDEX.get(int(num), [])
        if len(hits) == 1 and hits[0].exists():
            return hits[0]
    raise FileNotFoundError(f"{num}: expected 1 file, found {hits}")


SHOWN: dict = {}  # {note: python blocks} while a check runs on another solution of the note (tests_middle.py)
NO_MAX_RUN: set = set()  # notes whose shown solution is too slow or too deep for the largest input


def blocks_of(path):
    if Path(path) in SHOWN:
        return SHOWN[Path(path)]
    text = Path(path).read_text(encoding="utf-8")
    return [textwrap.dedent(body) for _, body in CODE_RE.findall(text)]


def ns_from(code):
    ns = {"__name__": "lc", "TreeNode": TreeNode, "ListNode": ListNode}
    exec(compile(code, "<md>", "exec"), ns)
    return ns


def lc(num):
    """Namespace from the LAST python block of LeetCode note <num>."""
    blocks = blocks_of(lc_path(num))
    if not blocks:
        raise ValueError(f"{num}: no python block")
    return ns_from(blocks[-1])


def lc_all(num, name):
    """Namespaces of every python block of note <num> that defines `name`."""
    found = []
    for code in blocks_of(lc_path(num)):
        ns = ns_from(code)
        if name in ns:
            found.append(ns)
    if not found:
        raise ValueError(f"{num}: no block defines {name}")
    return found


def lc_pair(num, name):
    """(brute force, optimized) namespaces of note <num>, whatever stands between them."""
    found = lc_all(num, name)
    if len(found) < 2:
        raise ValueError(f"{num}: expected a brute force and an optimized solution")
    return found[0], found[-1]


def run_program(code, stdin_text):
    old_stdin = sys.stdin
    sys.stdin = io.TextIOWrapper(io.BytesIO(stdin_text.encode()))
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            exec(compile(code, "<prog>", "exec"), {"__name__": "__main__"})
    finally:
        sys.stdin = old_stdin
    return out.getvalue().strip()
