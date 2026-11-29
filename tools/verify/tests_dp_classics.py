"""Checks for DP_Classics/: Striver DP lectures whose problems are not on LeetCode.

Each note's last python block is the reference; every check runs the judge's examples, compares the
brute force with the optimized solution on random inputs, and makes one max-size run.
"""
import random
from pathlib import Path

from harness import REPO, blocks_of, case, ns_from
from tests_b10 import timed_call

R = random.Random(2026_12_06)
FOLDER = REPO / "DP_Classics"


def pair(lecture):
    """(brute Solution, optimized Solution) of the note for Striver lecture DP <lecture>."""
    hits = sorted(FOLDER.glob(f"DP{lecture:02d}.*.md"))
    if len(hits) != 1:
        raise FileNotFoundError(f"DP {lecture}: expected 1 note in {FOLDER}, found {hits}")
    blocks = blocks_of(Path(hits[0]))
    return ns_from(blocks[0])["Solution"](), ns_from(blocks[-1])["Solution"]()


def rand_list(lo, hi, n_lo, n_hi):
    return [R.randint(lo, hi) for _ in range(R.randint(n_lo, n_hi))]


@case("DP03")
def _(h):
    b, o = pair(3)
    assert o.minCost([10, 20, 30, 10]) == 20
    assert o.minCost([30, 20, 50, 10, 40]) == 30
    assert o.minCost([7]) == 0
    for _ in range(300):
        a = rand_list(0, 50, 1, 14)
        assert b.minCost(a) == o.minCost(a), a
    big = rand_list(0, 10_000, 100_000, 100_000)
    timed_call(lambda: o.minCost(big), 2)


@case("DP04")
def _(h):
    b, o = pair(4)
    assert o.minimalCost([10, 30, 40, 50, 20], 3) == 30
    assert o.minimalCost([10, 20, 10], 1) == 20
    assert o.minimalCost([1, 5, 2], 5) == 1
    assert o.minimalCost([7], 4) == 0
    for _ in range(300):
        a, k = rand_list(0, 50, 1, 9), R.randint(1, 4)
        assert b.minimalCost(a, k) == o.minimalCost(a, k), (a, k)
    big = rand_list(0, 10_000, 10_000, 10_000)
    timed_call(lambda: o.minimalCost(big, 100), 4)


@case("DP07")
def _(h):
    b, o = pair(7)
    assert o.maximumPoints([[1, 2, 5], [3, 1, 1], [3, 3, 3]]) == 11
    assert o.maximumPoints([[8, 7, 1], [9, 2, 1]]) == 16
    assert o.maximumPoints([[10, 40, 70], [20, 50, 80], [30, 60, 90]]) == 210
    assert o.maximumPoints([[4, 9, 2]]) == 9
    for _ in range(300):
        pts = [rand_list(0, 20, 3, 3) for _ in range(R.randint(1, 8))]
        assert b.maximumPoints(pts) == o.maximumPoints(pts), pts
    big = [rand_list(0, 100, 3, 3) for _ in range(100_000)]
    timed_call(lambda: o.maximumPoints(big), 3)


@case("DP14")
def _(h):
    b, o = pair(14)
    assert o.isSubsetSum([3, 34, 4, 12, 5, 2], 9) is True
    assert o.isSubsetSum([3, 34, 4, 12, 5, 2], 30) is False
    assert o.isSubsetSum([1, 2, 3], 6) is True
    assert o.isSubsetSum([5], 0) is True
    assert o.isSubsetSum([2, 4], 5) is False
    for _ in range(300):
        a, t = rand_list(0, 15, 1, 12), R.randint(0, 60)
        want = b.isSubsetSum(a, t)
        assert o.isSubsetSum(a, t) == want == o.is_subset_sum_table(a, t), (a, t)
    big = rand_list(1, 100, 200, 200)
    timed_call(lambda: o.isSubsetSum(big, 10_000), 2)


@case("DP16")
def _(h):
    b, o = pair(16)
    assert o.minDifference([1, 6, 11, 5]) == 1
    assert o.minDifference([1, 4]) == 3
    assert o.minDifference([1]) == 1
    assert o.minDifference([3, 3]) == 0
    assert o.minDifference([2, 2, 2, 9]) == 3
    for _ in range(300):
        a = rand_list(0, 30, 1, 12)
        assert b.minDifference(a) == o.minDifference(a), a
    big = rand_list(1, 100, 1000, 1000)
    timed_call(lambda: o.minDifference(big), 2)


@case("DP17")
def _(h):
    b, o = pair(17)
    assert o.perfectSum([5, 2, 3, 10, 6, 8], 10) == 3
    assert o.perfectSum([2, 5, 1, 4, 3], 10) == 3
    assert o.perfectSum([5, 7, 8], 3) == 0
    assert o.perfectSum([35, 2, 8, 22], 0) == 1
    assert o.perfectSum([0, 0, 1], 1) == 4
    for _ in range(300):
        a, t = rand_list(0, 6, 1, 12), R.randint(0, 25)
        assert b.perfectSum(a, t) == o.perfectSum(a, t), (a, t)
    big = rand_list(0, 1000, 1000, 1000)
    timed_call(lambda: o.perfectSum(big, 1000), 4)


@case("DP18")
def _(h):
    b, o = pair(18)
    assert o.countPartitions([5, 2, 6, 4], 3) == 1
    assert o.countPartitions([1, 1, 1, 1], 0) == 6
    assert o.countPartitions([3, 2, 5, 1], 4) == 0
    assert o.countPartitions([0, 1], 1) == 2
    assert o.countPartitions([1, 2], 5) == 0
    for _ in range(300):
        a, d = rand_list(0, 6, 1, 12), R.randint(0, 20)
        assert b.countPartitions(a, d) == o.countPartitions(a, d), (a, d)
    big = rand_list(0, 50, 500, 500)
    timed_call(lambda: o.countPartitions(big, 7), 4)


@case("DP19")
def _(h):
    b, o = pair(19)
    assert o.knapsack(4, [1, 2, 3], [4, 5, 1]) == 3
    assert o.knapsack(3, [1, 2, 3], [4, 5, 6]) == 0
    assert o.knapsack(5, [10, 40, 30, 50], [5, 4, 6, 3]) == 50
    assert o.knapsack(10, [10, 40, 30, 50], [5, 4, 6, 3]) == 90
    assert o.knapsack(0, [5], [1]) == 0
    assert o.knapsack(10, [36, 25, 25], [6, 5, 5]) == 50
    for _ in range(300):
        n = R.randint(1, 10)
        val, wt, cap = rand_list(1, 30, n, n), rand_list(1, 12, n, n), R.randint(0, 40)
        assert b.knapsack(cap, val, wt) == o.knapsack(cap, val, wt), (cap, val, wt)
    val, wt = rand_list(1, 1000, 1000, 1000), rand_list(1, 1000, 1000, 1000)
    timed_call(lambda: o.knapsack(1000, val, wt), 4)


@case("DP23")
def _(h):
    b, o = pair(23)
    assert o.unboundedKnapsack(8, [6, 1, 7, 7], [1, 3, 4, 5]) == 48
    assert o.unboundedKnapsack(3, [1, 1], [2, 1]) == 3
    assert o.unboundedKnapsack(3, [2], [5]) == 0
    assert o.unboundedKnapsack(10, [10, 40, 50, 70], [1, 3, 4, 5]) == 140
    for _ in range(300):
        n = R.randint(1, 5)
        val, wt, cap = rand_list(1, 30, n, n), rand_list(1, 8, n, n), R.randint(0, 18)
        assert b.unboundedKnapsack(cap, val, wt) == o.unboundedKnapsack(cap, val, wt), (cap, val, wt)
    val, wt = rand_list(1, 1000, 1000, 1000), rand_list(1, 1000, 1000, 1000)
    timed_call(lambda: o.unboundedKnapsack(1000, val, wt), 4)


@case("DP24")
def _(h):
    b, o = pair(24)
    assert o.cutRod([1, 5, 8, 9, 10, 17, 17, 20]) == 22
    assert o.cutRod([3, 5, 8, 9, 10, 17, 17, 20]) == 24
    assert o.cutRod([3]) == 3
    assert o.cutRod([1, 10, 3]) == 11
    assert o.cutRod([1, 5, 8, 9]) == 10
    for _ in range(300):
        p = rand_list(1, 40, 1, 12)
        assert b.cutRod(p) == o.cutRod(p), p
    big = rand_list(1, 10**5, 1000, 1000)
    timed_call(lambda: o.cutRod(big), 3)


def is_subsequence(s, t):
    it = iter(t)
    return all(ch in it for ch in s)


@case("DP26")
def _(h):
    b, o = pair(26)
    assert o.lcsString("abcde", "bdgek") == "bde"
    assert o.lcsString("abc", "def") == ""
    assert o.lcsString("abac", "cab") == "ab"
    assert o.lcsString("xyz", "xyz") == "xyz"
    for _ in range(300):  # several LCS may exist: check the answer, not the exact string
        x = "".join(R.choice("abc") for _ in range(R.randint(1, 9)))
        y = "".join(R.choice("abc") for _ in range(R.randint(1, 9)))
        got, want = o.lcsString(x, y), b.lcsString(x, y)
        assert len(got) == len(want) and is_subsequence(got, x) and is_subsequence(got, y), (x, y, got)
    big = "".join(R.choice("ab") for _ in range(1000))
    timed_call(lambda: o.lcsString(big, big[::-1]), 4)


@case("DP27")
def _(h):
    b, o = pair(27)
    assert o.longestCommonSubstr("ABCDGH", "ACDGHR") == 4
    assert o.longestCommonSubstr("abc", "acb") == 1
    assert o.longestCommonSubstr("YZ", "yz") == 0
    assert o.longestCommonSubstr("aaaa", "aa") == 2
    assert o.longestCommonSubstr("abc", "abd") == 2
    for _ in range(300):
        x = "".join(R.choice("ab") for _ in range(R.randint(1, 12)))
        y = "".join(R.choice("ab") for _ in range(R.randint(1, 12)))
        assert b.longestCommonSubstr(x, y) == o.longestCommonSubstr(x, y), (x, y)
    big = "".join(R.choice("ab") for _ in range(1000))
    timed_call(lambda: o.longestCommonSubstr(big, big[::-1]), 3)


@case("DP42")
def _(h):
    b, o = pair(42)
    assert o.longestIncreasingSubsequence([10, 22, 9, 33, 21, 50, 41, 60, 80]) == [10, 22, 33, 50, 60, 80]
    assert o.longestIncreasingSubsequence([10, 20, 3, 40]) == [10, 20, 40]
    assert o.longestIncreasingSubsequence([5, 4, 3]) == [5]
    assert o.longestIncreasingSubsequence([2, 2, 2]) == [2]
    assert o.longestIncreasingSubsequence([3, 1, 2, 4]) == [1, 2, 4]
    for _ in range(300):  # the brute force walks index combinations in lexicographic order
        a = rand_list(0, 8, 1, 11)
        assert b.longestIncreasingSubsequence(a) == o.longestIncreasingSubsequence(a), a
    big = rand_list(0, 10**9, 100_000, 100_000)
    timed_call(lambda: o.longestIncreasingSubsequence(big), 3)


@case("DP46")
def _(h):
    b, o = pair(46)
    assert o.longestBitonicSequence([1, 11, 2, 10, 4, 5, 2, 1]) == 6
    assert o.longestBitonicSequence([1, 2, 5, 3, 2]) == 5
    assert o.longestBitonicSequence([10, 20, 30]) == 0
    assert o.longestBitonicSequence([10, 10, 10]) == 0
    assert o.longestBitonicSequence([1, 3, 2]) == 3
    for _ in range(300):
        a = rand_list(1, 8, 1, 12)
        assert b.longestBitonicSequence(a) == o.longestBitonicSequence(a), a
    big = rand_list(1, 10**9, 100_000, 100_000)
    timed_call(lambda: o.longestBitonicSequence(big), 3)


@case("DP48")
def _(h):
    b, o = pair(48)
    assert o.matrixMultiplication([2, 1, 3, 4]) == 20
    assert o.matrixMultiplication([1, 2, 3, 4, 3]) == 30
    assert o.matrixMultiplication([10, 20, 30]) == 6000
    assert o.matrixMultiplication([40, 20, 30, 10, 30]) == 26000
    assert o.matrixMultiplication([10, 20, 30, 40, 30]) == 30000
    for _ in range(200):
        a = rand_list(1, 30, 2, 9)
        assert b.matrixMultiplication(a) == o.matrixMultiplication(a), a
    big = rand_list(1, 500, 100, 100)
    timed_call(lambda: o.matrixMultiplication(big), 3)


def all_parenthesizations(tokens):
    """Every value of every full parenthesization of tokens [sym, op, sym, ...] (independent oracle)."""
    if len(tokens) == 1:
        return [tokens[0] == "T"]
    out = []
    for k in range(1, len(tokens), 2):
        for left in all_parenthesizations(tokens[:k]):
            for right in all_parenthesizations(tokens[k + 1:]):
                op = tokens[k]
                out.append(left and right if op == "&" else left or right if op == "|" else left != right)
    return out


@case("DP52")
def _(h):
    b, o = pair(52)
    assert o.countWays("T|T&F^T") == 4
    assert o.countWays("T^F|F") == 2
    assert o.countWays("T") == 1
    assert o.countWays("F") == 0
    assert o.countWays("T&F") == 0
    assert o.countWays("T|F") == 1
    for _ in range(200):
        m = R.randint(1, 7)
        syms = [R.choice("TF") for _ in range(m)]
        ops = [R.choice("&|^") for _ in range(m - 1)]
        s = syms[0] + "".join(ops[i] + syms[i + 1] for i in range(m - 1))
        want = sum(all_parenthesizations(list(s)))
        assert b.countWays(s) == want == o.countWays(s), s
    big = "".join(R.choice("TF") + R.choice("&|^") for _ in range(49)) + "T"
    timed_call(lambda: o.countWays(big), 3)
