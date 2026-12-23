"""Checks for the notes in Binary_Search/ added with tools/new_note.py."""
import random
from itertools import combinations

from harness import case
from tests_b10 import timed_call

R = random.Random(1552)


def best_min_gap(position, m):
    """Exhaustive reference for 1552: the best minimum gap over every choice of m baskets."""
    ordered = sorted(position)
    return max(min(b - a for a, b in zip(pick, pick[1:])) for pick in combinations(ordered, m))


@case(1552)
def _(h):
    brute, opt = h.lc_pair(1552, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    for sol in (b, o):
        assert sol.maxDistance([1, 2, 3, 4, 7], 3) == 3
        assert sol.maxDistance([5, 4, 3, 2, 1, 1_000_000_000], 2) == 999_999_999
        assert sol.maxDistance([79, 74, 57, 22], 4) == 5
        assert sol.maxDistance([1, 2, 8, 4, 9], 3) == 3
    for _ in range(400):
        n = R.randint(2, 9)
        position = R.sample(range(1, 60), n)
        m = R.randint(2, n)
        before = list(position)
        expected = best_min_gap(position, m)
        assert b.maxDistance(position, m) == expected, (position, m)
        assert o.maxDistance(position, m) == expected, (position, m)
        assert position == before  # the input is not reordered
    n = 100_000
    big = R.sample(range(1, 10**9 + 1), n)
    for m in (2, 1_000, 50_000):
        timed_call(lambda: o.maxDistance(big, m), 2)
    ordered = sorted(big)
    smallest_gap = min(y - x for x, y in zip(ordered, ordered[1:]))
    assert o.maxDistance(big, n) == smallest_gap  # one ball per basket
    assert o.maxDistance(big, 2) == ordered[-1] - ordered[0]


def sorted_matrix(rng, n, lo, hi):
    """n x n matrix with sorted rows and columns: sort the rows, then sort every column (rows stay sorted)."""
    rows = [sorted(rng.randint(lo, hi) for _ in range(n)) for _ in range(n)]
    cols = [sorted(rows[i][j] for i in range(n)) for j in range(n)]
    return [[cols[j][i] for j in range(n)] for i in range(n)]


@case(378)
def _(h):
    brute, opt = h.lc_pair(378, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    for sol in (b, o):
        assert sol.kthSmallest([[1, 5, 9], [10, 11, 13], [12, 13, 15]], 8) == 13
        assert sol.kthSmallest([[-5]], 1) == -5
        assert sol.kthSmallest([[1, 1], [1, 3]], 2) == 1
        assert sol.kthSmallest([[-10**9, 10**9], [10**9, 10**9]], 3) == 10**9
    for _ in range(150):
        n = R.randint(1, 6)
        matrix = sorted_matrix(R, n, *R.choice([(-5, 10), (0, 3), (-10**9, 10**9)]))
        flat = sorted(v for row in matrix for v in row)
        for k in range(1, n * n + 1):
            assert b.kthSmallest(matrix, k) == flat[k - 1] == o.kthSmallest(matrix, k), (matrix, k)
    big = sorted_matrix(R, 300, -10**9, 10**9)
    flat = sorted(v for row in big for v in row)
    for k in (1, 45_000, 90_000):
        got = []
        timed_call(lambda: got.append(o.kthSmallest(big, k)), 2)
        assert got == [flat[k - 1]]
    constant = [[7] * 300 for _ in range(300)]
    assert o.kthSmallest(constant, 12_345) == 7
