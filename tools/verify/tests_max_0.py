"""Max-constraint runs, part 0: hand-written ones for notes whose worst shape broke the old solution.

The optimized solution must finish inside the limit; VERIFY_TIMING=1 and `review.py check` enforce it.
"""
from harness import TreeNode, case, lc
from tests_b10 import timed_call


@case("104-max")
def _(_h):
    n = 10**4  # a left-leaning chain: depth 10^4, past Python's recursion limit for a recursive DFS
    root = None
    for v in range(n):
        node = TreeNode(v % 201 - 100)
        node.left, root = root, node
    S = lc(104)["Solution"]()
    got = []
    timed_call(lambda: got.append(S.maxDepth(root)), 2)
    assert got == [n], got
