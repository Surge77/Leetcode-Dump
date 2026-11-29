"""Max-constraint timing runs, part 4.2: one input at the upper constraints per note.

The optimized solution must finish inside the limit; VERIFY_TIMING=1 and `review.py check` enforce it.
"""
import random
from collections import OrderedDict

from harness import TreeNode, case, lc
from tests_b10 import timed_call

R = random.Random(402)


@case("146-max")
def _(h):
    cap, calls = 3000, 2 * 10**5
    ops = []
    for _ in range(calls):
        k = R.randint(0, 10**4)
        ops.append(("put", k, R.randint(0, 10**5)) if R.random() < 0.5 else ("get", k, 0))
    ref, want = OrderedDict(), []
    for op, k, v in ops:  # reference model, not timed
        if op == "put":
            ref[k] = v
            ref.move_to_end(k)
            if len(ref) > cap:
                ref.popitem(last=False)
            want.append(None)
        elif k in ref:
            ref.move_to_end(k)
            want.append(ref[k])
        else:
            want.append(-1)
    c = lc(146)["LRUCache"](cap)
    got = []

    def run():
        for op, k, v in ops:
            got.append(c.put(k, v) if op == "put" else c.get(k))

    timed_call(run, 2)
    assert got == want


@case("155-max")
def _(h):
    calls = 3 * 10**4
    ops, model, want = [], [], []
    for _ in range(calls):
        r = R.random()
        if not model or r < 0.4:
            v = R.randint(-2**31, 2**31 - 1)
            ops.append(("push", v))
            model.append(v)
            want.append(None)
        elif r < 0.6:
            ops.append(("pop", 0))
            model.pop()
            want.append(None)
        elif r < 0.8:
            ops.append(("top", 0))
            want.append(model[-1])
        else:
            ops.append(("getMin", 0))
            want.append(min(model))
    s = lc(155)["MinStack"]()
    got = []

    def run():
        for op, v in ops:
            got.append(s.push(v) if op == "push" else getattr(s, op)())

    timed_call(run, 2)
    assert got == want


@case("187-max")
def _(h):
    s = "A" * 10**5
    S = lc(187)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.findRepeatedDnaSequences(s)), 2)
    assert out[0] == ["AAAAAAAAAA"]


@case("198-max")
def _(h):
    nums = [400] * 100
    S = lc(198)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.rob(nums)), 2)
    assert out[0] == 400 * 50


@case("202-max")
def _(h):
    n = 2**31 - 1
    seen, x = set(), n
    while x != 1 and x not in seen:  # reference loop, not timed
        seen.add(x)
        x = sum(int(d) ** 2 for d in str(x))
    S = lc(202)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.isHappy(n)), 2)
    assert out[0] == (x == 1)


@case("214-max")
def _(h):
    n = 5 * 10**4
    s = "a" * (n - 1) + "b"  # longest palindromic prefix is n-1 long; naive checks are quadratic
    S = lc(214)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.shortestPalindrome(s)), 2)
    assert out[0] == "b" + s


@case("225-max")
def _(h):
    calls = 100
    ops, model, want = [], [], []
    for _ in range(calls):
        r = R.random()
        if not model or r < 0.5:
            v = R.randint(1, 9)
            ops.append(("push", v))
            model.append(v)
            want.append(None)
        elif r < 0.75:
            ops.append(("pop", 0))
            want.append(model.pop())
        elif r < 0.9:
            ops.append(("top", 0))
            want.append(model[-1])
        else:
            ops.append(("empty", 0))
            want.append(not model)
    s = lc(225)["MyStack"]()
    got = []

    def run():
        for op, v in ops:
            got.append(s.push(v) if op == "push" else getattr(s, op)())

    timed_call(run, 2)
    assert got == want


@case("230-max")
def _(h):
    n = 10**4
    root = TreeNode(n - 1)
    cur = root
    for v in range(n - 2, -1, -1):  # left-skewed chain; k = n walks the whole spine
        cur.left = TreeNode(v)
        cur = cur.left
    S = lc(230)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.kthSmallest(root, n)), 2)
    assert out[0] == n - 1 and S.kthSmallest(root, 1) == 0


@case("235-max")
def _(h):
    n = 10**5
    nodes = [TreeNode(v) for v in range(n)]
    for a, b in zip(nodes, nodes[1:]):  # right-skewed chain, depth n
        a.right = b
    S = lc(235)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.lowestCommonAncestor(nodes[0], nodes[-2], nodes[-1])), 2)
    assert out[0] is nodes[-2]
