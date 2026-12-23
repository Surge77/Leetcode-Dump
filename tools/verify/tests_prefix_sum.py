"""Checks for the notes in Prefix_Sum/ added with tools/new_note.py."""
import random

from harness import case
from tests_b10 import timed_call


@case(974)
def _(h):
    brute, opt = h.lc_pair(974, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.subarraysDivByK([4, 5, 0, -2, -3, 1], 5) == 7
    assert o.subarraysDivByK([5], 9) == 0
    rng = random.Random(974)
    for _ in range(300):
        nums = [rng.randint(-12, 12) for _ in range(rng.randint(1, 12))]
        k = rng.randint(2, 9)
        assert b.subarraysDivByK(nums, k) == o.subarraysDivByK(nums, k), (nums, k)
    big = [rng.randint(-10**4, 10**4) for _ in range(30_000)]
    k = 10**4
    counts = {0: 1}  # independent oracle: equal remainders pair up
    prefix = 0
    for x in big:
        prefix = (prefix + x) % k
        counts[prefix] = counts.get(prefix, 0) + 1
    want = sum(c * (c - 1) // 2 for c in counts.values())
    assert o.subarraysDivByK(big, k) == want
    timed_call(lambda: o.subarraysDivByK(big, k), 1)


@case(523)
def _(h):
    brute, opt = h.lc_pair(523, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.checkSubarraySum([23, 2, 4, 6, 7], 6) is True
    assert o.checkSubarraySum([23, 2, 6, 4, 7], 6) is True
    assert o.checkSubarraySum([23, 2, 6, 4, 7], 13) is False
    assert o.checkSubarraySum([5, 0], 5) is True and o.checkSubarraySum([6], 6) is False
    rng = random.Random(523)
    tally = {True: 0, False: 0}
    for _ in range(400):
        nums = [rng.randint(0, 9) for _ in range(rng.randint(1, 9))]
        k = rng.randint(1, 12)
        want = b.checkSubarraySum(nums, k)
        assert o.checkSubarraySum(nums, k) is want, (nums, k)
        tally[want] += 1
    assert min(tally.values()) > 30, tally  # both outcomes are exercised
    for _ in range(60):
        nums = [rng.randint(0, 50) for _ in range(rng.randint(1, 60))]
        k = rng.randint(30, 300)
        assert b.checkSubarraySum(nums, k) == o.checkSubarraySum(nums, k), (nums, k)
    big = [1] * 100_000  # prefix sums 1..n are all distinct and below k: no repeat, so false
    assert o.checkSubarraySum(big, 10**9) is False
    timed_call(lambda: o.checkSubarraySum(big, 10**9), 1)


@case(1074)
def _(h):
    brute, opt = h.lc_pair(1074, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.numSubmatrixSumTarget([[0, 1, 0], [1, 1, 1], [0, 1, 0]], 0) == 4
    assert o.numSubmatrixSumTarget([[1, -1], [-1, 1]], 0) == 5
    assert o.numSubmatrixSumTarget([[904]], 0) == 0
    rng = random.Random(1074)
    for _ in range(300):
        m, n = rng.randint(1, 5), rng.randint(1, 5)
        matrix = [[rng.randint(-3, 3) for _ in range(n)] for _ in range(m)]
        target = rng.randint(-4, 4)
        assert b.numSubmatrixSumTarget(matrix, target) == o.numSubmatrixSumTarget(matrix, target), (matrix, target)
    zeros = [[0] * 30 for _ in range(30)]  # every rectangle counts
    assert o.numSubmatrixSumTarget(zeros, 0) == (30 * 31 // 2) ** 2
    big = [[rng.randint(-1000, 1000) for _ in range(100)] for _ in range(100)]
    timed_call(lambda: o.numSubmatrixSumTarget(big, 0), 5)
    timed_call(lambda: o.numSubmatrixSumTarget([[0] * 100 for _ in range(100)], 0), 5)
