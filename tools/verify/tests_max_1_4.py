"""Max-constraint timing runs, part 1.4: one input at the upper constraints per note.

The optimized solution must finish inside the limit; VERIFY_TIMING=1 and `review.py check` enforce it.
"""
import random

from harness import TreeNode, case, lc
from tests_b10 import timed_call

R = random.Random(104)


@case("496-max")
def _(h):
    nums2 = R.sample(range(10**4 + 1), 1000)
    nums1 = nums2[:]
    S = lc(496)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.nextGreaterElement(nums1, nums2)), 2)
    for i, x in enumerate(nums2):
        nxt = next((y for y in nums2[i + 1:] if y > x), -1)
        assert out[0][i] == nxt


@case("518-max")
def _(h):
    coins = list(range(1, 301))
    S = lc(518)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.change(5000, coins)), 2)
    assert out[0] == S.change(5000, coins[::-1]) > 0


@case("621-max")
def _(h):
    tasks = ["A"] * 5000 + ["B"] * 5000
    S = lc(621)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.leastInterval(tasks, 100)), 2)
    assert out[0] == 4999 * 101 + 2


@case("684-max")
def _(h):
    n = 1000
    edges = [[i, i + 1] for i in range(1, n)] + [[1, n]]
    S = lc(684)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.findRedundantConnection(edges)), 2)
    assert out[0] == [1, n]


@case("735-max")
def _(h):
    asteroids = [i % 1000 + 1 for i in range(5000)] + [-(i % 1000 + 1) for i in range(5000)]
    S = lc(735)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.asteroidCollision(asteroids)), 2)
    res = out[0]
    assert all(not (a > 0 and b < 0) for a, b in zip(res, res[1:]))


@case("785-max")
def _(h):
    left, right = range(50), range(50, 100)
    graph = [list(right)] * 50 + [list(left)] * 50
    S = lc(785)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.isBipartite(graph)), 2)
    assert out[0] is True


@case("847-max")
def _(h):
    n = 12
    graph = [[v for v in range(n) if v != u] for u in range(n)]
    S = lc(847)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.shortestPathLength(graph)), 2)
    assert out[0] == n - 1


@case("886-max")
def _(h):
    n = 2000
    pairs = set()
    while len(pairs) < 10**4:
        a, b = sorted(R.sample(range(1, n + 1), 2))
        if (a + b) % 2:
            pairs.add((a, b))
    dislikes = [list(p) for p in pairs]
    S = lc(886)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.possibleBipartition(n, dislikes)), 2)
    assert out[0] is True


@case("968-max")
def _(h):
    root = None
    for _ in range(1000):
        root = TreeNode(0, root, None)
    S = lc(968)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.minCameraCover(root)), 2)
    assert out[0] == 334


@case("1044-max")
def _(h):
    s = "".join(R.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(3 * 10**4))
    S = lc(1044)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.longestDupSubstring(s)), 3)
    ans = out[0]
    assert len(ans) >= 4 and s.find(ans) != s.rfind(ans)
