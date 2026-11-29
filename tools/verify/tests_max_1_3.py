"""Max-constraint timing runs, part 1.3: one input at the upper constraints per note.

The optimized solution must finish inside the limit; VERIFY_TIMING=1 and `review.py check` enforce it.
"""
import random

from harness import TreeNode, build_tree, case, lc
from tests_b10 import timed_call

R = random.Random(103)


@case("236-max")
def _(h):
    n = 10**5
    vals = R.sample(range(-10**9, 10**9), n)
    nodes = [TreeNode(v) for v in vals]
    for a, b in zip(nodes, nodes[1:]):
        a.left = b  # skewed chain, the target nodes sit at the very bottom
    p, q = nodes[-1], nodes[1]
    S = lc(236)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.lowestCommonAncestor(nodes[0], p, q)), 2)
    assert out[0] is q


@case("257-max")
def _(h):
    root = build_tree([R.randint(-100, 100) for _ in range(100)])
    S = lc(257)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.binaryTreePaths(root)), 2)
    assert len(out[0]) == 50


@case("290-max")
def _(h):
    pattern = "a" * 300
    s = " ".join(["abcdefghi"] * 300)
    S = lc(290)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.wordPattern(pattern, s)), 2)
    assert out[0] is True


@case("307-max")
def _(h):
    n = 3 * 10**4
    nums = [R.randint(-100, 100) for _ in range(n)]
    ops = []
    for _ in range(3 * 10**4):
        if R.random() < 0.5:
            ops.append(("u", R.randrange(n), R.randint(-100, 100)))
        else:
            l = R.randrange(n)
            ops.append(("s", l, R.randrange(l, n)))
    cls = lc(307)["NumArray"]

    def run():
        obj, res = cls(nums), []
        for kind, a, b in ops:
            res.append(obj.update(a, b) if kind == "u" else obj.sumRange(a, b))
        return res

    out = []
    timed_call(lambda: out.append(run()), 2)
    ref, checked = nums[:], 0
    for (kind, a, b), got in zip(ops, out[0]):
        if kind == "u":
            ref[a] = b
        else:
            checked += 1
            if checked % 100 == 0:
                assert got == sum(ref[a:b + 1])


@case("322-max")
def _(h):
    coins = list(range(2, 25, 2))
    S = lc(322)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.coinChange(coins, 9999)), 2)
    assert out[0] == -1


@case("338-max")
def _(h):
    n = 10**5
    S = lc(338)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.countBits(n)), 2)
    assert out[0] == [bin(i).count("1") for i in range(n + 1)]


@case("372-max")
def _(h):
    a = 2**31 - 1
    b = [9] * 2000
    S = lc(372)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.superPow(a, b)), 2)
    assert out[0] == pow(a, int("9" * 2000), 1337)


@case("392-max")
def _(h):
    s = "a" * 99 + "b"
    t = "a" * 9999 + "b"
    S = lc(392)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.isSubsequence(s, t)), 2)
    assert out[0] is True


@case("438-max")
def _(h):
    s, p = "a" * 30000, "a" * 15000
    S = lc(438)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.findAnagrams(s, p)), 2)
    assert out[0] == list(range(15001))
