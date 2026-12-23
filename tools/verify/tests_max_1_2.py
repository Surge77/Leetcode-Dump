"""Max-constraint timing runs, part 1.2: one input at the upper constraints per note.

The optimized solution must finish inside the limit; VERIFY_TIMING=1 enforces it.
"""
import math
import random

from harness import TreeNode, build_list, build_tree, case, lc, lc_all, list_to_py
from tests_b10 import timed_call

R = random.Random(102)


def chain(n, side):
    """Skewed tree of n nodes (values 1..n) hanging to `side` ('left' or 'right')."""
    root = None
    for v in range(n, 0, -1):
        root = TreeNode(v, root, None) if side == "left" else TreeNode(v, None, root)
    return root


@case("100-max")
def _(h):
    vals = [R.randint(-10**4, 10**4) for _ in range(100)]
    p, q = build_tree(vals), build_tree(vals)
    S = lc(100)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.isSameTree(p, q)), 2)
    assert out[0] is True


@case("115-max")
def _(h):
    s, t = "a" * 1000, "a" * 500
    S = lc(115)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.numDistinct(s, t)), 2)
    assert out[0] == math.comb(1000, 500)


@case("125-max")
def _(h):
    half = "".join(R.choice("abcXYZ019") for _ in range(99999))
    s = half + "!" + half[::-1].swapcase()
    S = lc(125)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.isPalindrome(s)), 2)
    assert out[0] is True


@case("134-max")
def _(h):
    n = 10**5
    gas = [0] * (n - 1) + [1]
    cost = [1] + [0] * (n - 1)
    S = lc(134)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.canCompleteCircuit(gas, cost)), 2)
    start, tank = out[0], 0
    for k in range(n):
        i = (start + k) % n
        tank += gas[i] - cost[i]
        assert tank >= 0


@case("143-max")
def _(h):
    n = 5 * 10**4
    vals = [i % 1000 + 1 for i in range(n)]
    head = build_list(vals)
    S = lc(143)["Solution"]()
    timed_call(lambda: S.reorderList(head), 2)
    expected = []
    for i in range(n // 2):
        expected += [vals[i], vals[n - 1 - i]]
    if n % 2:
        expected.append(vals[n // 2])
    assert list_to_py(head, n + 5) == expected


@case("150-max")
def _(h):
    tokens = ["1"] * 5000 + ["+"] * 4999
    S = lc(150)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.evalRPN(tokens)), 2)
    assert out[0] == 5000


@case("162-max")
def _(h):
    nums = sorted(R.sample(range(-2**31, 2**31), 1000))
    S = lc(162)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.findPeakElement(nums)), 2)
    assert out[0] == 999


@case("189-max")
def _(h):
    n = 10**5
    nums = [R.randint(-2**31, 2**31 - 1) for _ in range(n)]
    orig = nums[:]
    k = 99999
    S = lc(189)["Solution"]()
    timed_call(lambda: S.rotate(nums, k), 2)
    assert nums == orig[-k:] + orig[:-k]


@case("199-max")
def _(h):
    root = chain(100, "left")
    S = lc(199)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.rightSideView(root)), 2)
    assert out[0] == list(range(1, 101))


@case("204-max")
def _(h):
    S = lc(204)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.countPrimes(5 * 10**6)), 2)
    assert out[0] == 348513


@case("209-max")
def _(h):
    n = 10**5
    nums = [10**4] * n
    S = lc(209)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.minSubArrayLen(10**9, nums)), 2)
    assert out[0] == n


@case("215-max")
def _(h):
    n = 10**5
    nums = [i * 20001 // n - 10**4 for i in range(n)]
    k = n // 2
    _, quickselect, heap = (ns["Solution"]() for ns in lc_all(215, "Solution"))
    for S in (quickselect, heap):
        out = []
        timed_call(lambda: out.append(S.findKthLargest(nums[:], k)), 2)
        assert out[0] == sorted(nums)[-k]
    timed_call(lambda: out.append(quickselect.findKthLargest([7] * n, k)), 2)  # equal values must not make it O(n^2)
    assert out[-1] == 7


@case("226-max")
def _(h):
    root = chain(100, "left")
    S = lc(226)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.invertTree(root)), 2)
    node, depth = out[0], 0
    while node:
        assert node.left is None
        node, depth = node.right, depth + 1
    assert depth == 100


@case("231-max")
def _(h):
    S = lc(231)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.isPowerOfTwo(2**30)), 2)
    assert out[0] is True
