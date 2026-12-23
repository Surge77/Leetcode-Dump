"""Checks for the notes in Trie/ added with tools/new_note.py."""
import random

from harness import case
from tests_b10 import timed_call

R = random.Random(1707)


@case(1707)
def _(h):
    brute, opt = h.lc_pair(1707, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    for sol in (b, o):
        assert sol.maximizeXor([0, 1, 2, 3, 4], [[3, 1], [1, 3], [5, 6]]) == [3, 3, 7]
        assert sol.maximizeXor([5, 2, 4, 6, 6, 3], [[12, 4], [8, 1], [6, 3]]) == [15, -1, 5]
        assert sol.maximizeXor([7], [[0, 7], [3, 6]]) == [7, -1]
        assert sol.maximizeXor([1, 2, 4], [[4, 4], [4, 1], [4, 2]]) == [6, 5, 6]
        assert sol.maximizeXor([10**9, 0], [[10**9, 10**9]]) == [10**9]
    for _ in range(400):
        top = R.choice([8, 40, 10**9])
        nums = [R.randint(0, top) for _ in range(R.randint(1, 10))]
        queries = [[R.randint(0, top), R.randint(0, top)] for _ in range(R.randint(1, 10))]
        before = ([*nums], [q[:] for q in queries])
        assert b.maximizeXor(nums, queries) == o.maximizeXor(nums, queries), (nums, queries)
        assert (nums, queries) == before  # inputs are left as they were
    n = 100_000
    nums = [R.randint(0, 10**9) for _ in range(n)]
    queries = [[R.randint(0, 10**9), R.randint(0, 10**9)] for _ in range(n)]
    got = []
    timed_call(lambda: got.append(o.maximizeXor(nums, queries)), 10)
    for i in R.sample(range(n), 20):  # spot-check a few queries against the brute-force formula
        x, m = queries[i]
        assert got[0][i] == max((x ^ v for v in nums if v <= m), default=-1), i
    small = [R.randint(0, 10) for _ in range(n)]  # many duplicates, many queries per cap
    timed_call(lambda: o.maximizeXor(small, [[R.randint(0, 10**9), R.randint(0, 12)] for _ in range(n)]), 10)
