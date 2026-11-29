"""Max-constraint timing runs, part 4.4: one input at the upper constraints per note.

The optimized solution must finish inside the limit; VERIFY_TIMING=1 and `review.py check` enforce it.
"""
import random
from math import lcm

from harness import TreeNode, case, lc
from tests_b10 import timed_call

R = random.Random(404)
MOD = 10**9 + 7


def chain(values):
    """Left-skewed chain of nodes holding `values` top to bottom."""
    root = cur = TreeNode(values[0])
    for v in values[1:]:
        cur.left = TreeNode(v)
        cur = cur.left
    return root


@case("516-max")
def _(h):
    s = "ab" * 500  # alternating: LPS is "abab...a" without the last letter
    S = lc(516)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.longestPalindromeSubseq(s)), 2)
    assert out[0] == 999


@case("572-max")
def _(h):
    root = chain([1] * 2000)
    sub = chain([1] * 999 + [2])  # almost matches at every root node, never fully
    S = lc(572)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.isSubtree(root, sub)), 3)
    assert out[0] is False
    assert S.isSubtree(root, chain([1] * 1000)) is True


@case("647-max")
def _(h):
    s = "a" * 1000
    S = lc(647)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.countSubstrings(s)), 2)
    assert out[0] == 1000 * 1001 // 2


@case("704-max")
def _(h):
    nums = sorted(R.sample(range(-9999, 10**4), 10**4))
    S = lc(704)["Solution"]()
    out = []
    timed_call(lambda: out.append([S.search(nums, nums[-1]), S.search(nums, nums[0]), S.search(nums, nums[5000])]), 2)
    assert out[0] == [10**4 - 1, 0, 5000]
    missing = next(v for v in range(-9999, 10**4) if v not in set(nums))
    assert S.search(nums, missing) == -1


@case("746-max")
def _(h):
    cost = [999] * 1000  # jumping by two from step 1 pays for 500 steps
    S = lc(746)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.minCostClimbingStairs(cost)), 2)
    assert out[0] == 999 * 500


@case("836-max")
def _(h):
    big = 10**9
    S = lc(836)["Solution"]()
    out = []
    timed_call(lambda: out.append([S.isRectangleOverlap([-big, -big, big, big], [-big + 1, -big + 1, big, big]),
                                   S.isRectangleOverlap([-big, -big, 0, 0], [0, 0, big, big])]), 2)
    assert out[0] == [True, False]


@case("878-max")
def _(h):
    n, a, b = 10**9, 39999, 40000
    both = lcm(a, b)
    per = both // a + both // b - 1
    q, r = divmod(n, per)  # r-th magical number inside one period, found by merging multiples
    if r == 0:
        q, r = q - 1, per
    inside = sorted(set(range(a, both + 1, a)) | set(range(b, both + 1, b)))
    want = (q * both + inside[r - 1]) % MOD
    S = lc(878)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.nthMagicalNumber(n, a, b)), 2)
    assert out[0] == want


@case("935-max")
def _(h):
    n = 5000
    moves = {0: [4, 6], 1: [6, 8], 2: [7, 9], 3: [4, 8], 4: [0, 3, 9],
             5: [], 6: [0, 1, 7], 7: [2, 6], 8: [1, 3], 9: [2, 4]}
    cur = [1] * 10
    for _ in range(n - 1):
        cur = [sum(cur[s] for s in range(10) if d in moves[s]) % MOD for d in range(10)]
    S = lc(935)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.knightDialer(n)), 2)
    assert out[0] == sum(cur) % MOD


@case("1011-max")
def _(h):
    weights = [500] * (5 * 10**4)
    S = lc(1011)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.shipWithinDays(weights, 1)), 2)
    assert out[0] == 500 * 5 * 10**4


@case("1137-max")
def _(h):
    S = lc(1137)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.tribonacci(37)), 2)
    assert out[0] == 2082876103
