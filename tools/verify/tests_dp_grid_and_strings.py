"""Checks for the notes in DP_Grid_and_Strings/ added with tools/new_note.py."""
import random

from harness import case
from tests_b10 import timed_call

R = random.Random(583)


@case(583)
def _(h):
    brute, opt = h.lc_pair(583, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.minDistance("sea", "eat") == 2
    assert o.minDistance("leetcode", "etco") == 4
    for _ in range(300):
        x = "".join(R.choice("abc") for _ in range(R.randint(1, 7)))
        y = "".join(R.choice("abc") for _ in range(R.randint(1, 7)))
        assert b.minDistance(x, y) == o.minDistance(x, y), (x, y)
    big = "".join(R.choice("ab") for _ in range(500))
    assert o.minDistance(big, big) == 0
    timed_call(lambda: o.minDistance(big, big[::-1]), 2)


@case(1463)
def _(h):
    brute, opt = h.lc_pair(1463, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.cherryPickup([[3, 1, 1], [2, 5, 1], [1, 5, 5], [2, 1, 1]]) == 24
    assert o.cherryPickup([[1, 0, 0, 0, 0, 0, 1], [2, 0, 0, 0, 0, 3, 0], [2, 0, 9, 0, 0, 0, 0],
                           [0, 3, 0, 5, 4, 0, 0], [1, 0, 2, 3, 0, 0, 6]]) == 28
    for _ in range(200):
        rows, cols = R.randint(2, 5), R.randint(2, 5)
        grid = [[R.randint(0, 9) for _ in range(cols)] for _ in range(rows)]
        assert b.cherryPickup(grid) == o.cherryPickup(grid), grid
    big = [[R.randint(0, 100) for _ in range(70)] for _ in range(70)]
    timed_call(lambda: o.cherryPickup(big), 4)


@case(730)
def _(h):
    brute, opt = h.lc_pair(730, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.countPalindromicSubsequences("bccb") == 6
    long_example = "abcdabcdabcdabcdabcdabcdabcdabcddcbadcbadcbadcbadcbadcbadcbadcba"
    assert o.countPalindromicSubsequences(long_example) == 104860361
    rng = random.Random(730)
    for _ in range(300):
        letters = "abcd"[: rng.randint(1, 4)]
        s = "".join(rng.choice(letters) for _ in range(rng.randint(1, 12)))
        assert b.countPalindromicSubsequences(s) == o.countPalindromicSubsequences(s), s
    assert o.countPalindromicSubsequences("a" * 1000) == 1000  # a, aa, ..., a^1000
    big = "".join(rng.choice("abcd") for _ in range(1000))
    timed_call(lambda: o.countPalindromicSubsequences(big), 5)
    timed_call(lambda: o.countPalindromicSubsequences("abcd" * 250), 5)
