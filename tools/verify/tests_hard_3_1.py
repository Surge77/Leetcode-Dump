"""Checks for the hard-topic notes, part 3: LeetCode examples, brute vs optimized, one max-size run."""
import random

from harness import case
from tests_b10 import timed_call

R = random.Random(931)


def prime_list(lo, hi):
    sieve = bytearray([1]) * (hi + 1)
    sieve[0] = sieve[1] = 0
    for i in range(2, int(hi ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
    return [p for p in range(lo, hi + 1) if sieve[p]]


@case(2584)
def _(h):
    brute, opt = h.lc_pair(2584, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.findValidSplit([4, 7, 8, 15, 3, 5]) == 2
    assert o.findValidSplit([4, 7, 15, 8, 3, 5]) == -1
    assert o.findValidSplit([1, 1]) == 0
    for _ in range(300):
        nums = [R.randint(1, 36) for _ in range(R.randint(1, 8))]
        assert b.findValidSplit(nums) == o.findValidSplit(nums), nums
    big_primes = prime_list(900_000, 1_000_000)
    big = [R.choice(big_primes) for _ in range(10_000)]  # every number is a prime above 1000
    timed_call(lambda: o.findValidSplit(big), 2)


@case(1735)
def _(h):
    brute, opt = h.lc_pair(1735, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.waysToFillArray([[2, 6], [5, 1], [73, 660]]) == [4, 1, 50734910]
    assert o.waysToFillArray([[1, 1], [2, 2], [3, 3], [4, 4], [5, 5]]) == [1, 2, 3, 10, 5]
    for _ in range(300):
        queries = [[R.randint(1, 5), R.randint(1, 36)] for _ in range(3)]
        assert b.waysToFillArray(queries) == o.waysToFillArray(queries), queries
    hot = [9240, 7560, 8192, 9973, 6561, 10_000, 1]
    big = [[10_000, R.choice(hot) if R.random() < 0.5 else R.randint(1, 10_000)] for _ in range(10_000)]
    timed_call(lambda: o.waysToFillArray(big), 2)


@case(2338)
def _(h):
    brute, opt = h.lc_pair(2338, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.idealArrays(2, 5) == 10
    assert o.idealArrays(5, 3) == 11
    for _ in range(300):
        n, max_value = R.randint(2, 5), R.randint(1, 20)
        assert b.idealArrays(n, max_value) == o.idealArrays(n, max_value), (n, max_value)
    timed_call(lambda: o.idealArrays(10_000, 10_000), 2)


@case(862)
def _(h):
    brute, opt = h.lc_pair(862, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.shortestSubarray([1], 1) == 1
    assert o.shortestSubarray([1, 2], 4) == -1
    assert o.shortestSubarray([2, -1, 2], 3) == 3
    for _ in range(300):
        nums = [R.randint(-5, 5) for _ in range(R.randint(1, 10))]
        k = R.randint(1, 12)
        assert b.shortestSubarray(nums, k) == o.shortestSubarray(nums, k), (nums, k)
    big = [R.randint(-100_000, 100_000) for _ in range(100_000)]
    timed_call(lambda: o.shortestSubarray(big, 10 ** 9), 2)
    timed_call(lambda: o.shortestSubarray(big, 300_000), 2)


@case(1438)
def _(h):
    brute, opt = h.lc_pair(1438, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.longestSubarray([8, 2, 4, 7], 4) == 2
    assert o.longestSubarray([10, 1, 2, 4, 7, 2], 5) == 4
    assert o.longestSubarray([4, 2, 2, 2, 4, 4, 2, 2], 0) == 3
    for _ in range(300):
        nums = [R.randint(1, 10) for _ in range(R.randint(1, 12))]
        limit = R.randint(0, 9)
        assert b.longestSubarray(nums, limit) == o.longestSubarray(nums, limit), (nums, limit)
    big = [R.randint(1, 10 ** 9) for _ in range(100_000)]
    timed_call(lambda: o.longestSubarray(big, 5 * 10 ** 8), 2)
    timed_call(lambda: o.longestSubarray(sorted(big), 10 ** 9), 2)


@case(1499)
def _(h):
    brute, opt = h.lc_pair(1499, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.findMaxValueOfEquation([[1, 3], [2, 0], [5, 10], [6, -10]], 1) == 4
    assert o.findMaxValueOfEquation([[0, 0], [3, 0], [9, 2]], 3) == 3
    for _ in range(300):
        x, points = R.randint(-5, 5), []
        for _ in range(R.randint(2, 9)):
            points.append([x, R.randint(-9, 9)])
            x += R.randint(1, 3)
        k = R.randint(3, 12)  # every gap is at most 3, so a valid pair always exists
        assert b.findMaxValueOfEquation(points, k) == o.findMaxValueOfEquation(points, k), (points, k)
    big = [[-10 ** 8 + i * 1999, R.randint(-10 ** 8, 10 ** 8)] for i in range(100_000)]
    timed_call(lambda: o.findMaxValueOfEquation(big, 2 * 10 ** 8), 2)


@case(1696)
def _(h):
    brute, opt = h.lc_pair(1696, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.maxResult([1, -1, -2, 4, -7, 3], 2) == 7
    assert o.maxResult([10, -5, -2, 4, 0, 3], 3) == 17
    assert o.maxResult([1, -5, -20, 4, -1, 3, -6, -3], 2) == 0
    for _ in range(300):
        nums = [R.randint(-6, 6) for _ in range(R.randint(1, 12))]
        k = R.randint(1, 6)
        assert b.maxResult(nums, k) == o.maxResult(nums, k), (nums, k)
    big = [R.randint(-10_000, 10_000) for _ in range(100_000)]
    timed_call(lambda: o.maxResult(big, 50_000), 2)


@case(2272)
def _(h):
    brute, opt = h.lc_pair(2272, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.largestVariance("aababbb") == 3
    assert o.largestVariance("abcde") == 0
    assert o.largestVariance("a") == 0
    for _ in range(300):
        s = "".join(R.choice("abcd") for _ in range(R.randint(1, 14)))
        assert b.largestVariance(s) == o.largestVariance(s), s
    big = "".join(R.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(10_000))
    timed_call(lambda: o.largestVariance(big), 2)


@case(2328)
def _(h):
    brute, opt = h.lc_pair(2328, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.countPaths([[1, 1], [3, 4]]) == 8
    assert o.countPaths([[1], [2]]) == 3
    for _ in range(300):
        m, n = R.randint(1, 3), R.randint(1, 3)
        grid = [[R.randint(1, 5) for _ in range(n)] for _ in range(m)]
        assert b.countPaths(grid) == o.countPaths(grid), grid
    rows, cols = 250, 400  # a strictly increasing grid has the most paths
    ramp = [[r * cols + c + 1 for c in range(cols)] for r in range(rows)]
    timed_call(lambda: o.countPaths(ramp), 2)
    noisy = [[R.randint(1, 100_000) for _ in range(316)] for _ in range(316)]
    timed_call(lambda: o.countPaths(noisy), 2)
