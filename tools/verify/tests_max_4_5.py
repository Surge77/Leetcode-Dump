"""Max-constraint timing runs, part 4.5: one input at the upper constraints per note.

The optimized solution must finish inside the limit; VERIFY_TIMING=1 and `review.py check` enforce it.
"""
import random

from harness import case, lc
from tests_b10 import timed_call

R = random.Random(405)


@case("1201-max")
def _(h):
    n, a, b, c = 10**9, 2, 3, 5

    def count(x):
        return x // 2 + x // 3 + x // 5 - x // 6 - x // 15 - x // 10 + x // 30

    S = lc(1201)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.nthUglyNumber(n, a, b, c)), 2)
    assert count(out[0]) >= n > count(out[0] - 1)
    assert S.nthUglyNumber(n, 2, 2, 2) == 2 * 10**9


@case("1319-max")
def _(h):
    n = 10**5
    connections = [[i, i + 1] for i in range(n - 1)] + [[0, n - 1]]  # spanning chain plus one spare cable
    R.shuffle(connections)
    S = lc(1319)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.makeConnected(n, connections)), 2)
    assert out[0] == 0
    assert S.makeConnected(n, connections[:-2]) == -1


@case("1392-max")
def _(h):
    n = 10**5
    s = "a" * n
    S = lc(1392)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.longestPrefix(s)), 2)
    assert out[0] == "a" * (n - 1)


@case("1483-max")
def _(h):
    n = 5 * 10**4
    parent = [-1] + list(range(n - 1))  # one long chain: node i hangs under i-1
    queries = [(R.randrange(n), R.randint(1, n)) for _ in range(n)]
    cls = lc(1483)["TreeAncestor"]
    got = []

    def run():
        ta = cls(n, parent)
        for node, k in queries:
            got.append(ta.getKthAncestor(node, k))

    timed_call(run, 3)
    assert got == [node - k if k <= node else -1 for node, k in queries]


@case("1614-max")
def _(h):
    s = "(" * 50 + ")" * 50
    S = lc(1614)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.maxDepth(s)), 2)
    assert out[0] == 50


@case("1768-max")
def _(h):
    w1 = "".join(R.choice("abc") for _ in range(100))
    w2 = "".join(R.choice("xyz") for _ in range(100))
    S = lc(1768)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.mergeAlternately(w1, w2)), 2)
    assert out[0] == "".join(a + b for a, b in zip(w1, w2))


@case("1986-max")
def _(h):
    tasks, session = [5] * 14, 15  # three tasks fit per session
    S = lc(1986)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.minSessions(tasks, session)), 2)
    assert out[0] == 5


@case("2223-max")
def _(h):
    n = 10**5
    s = "a" * n  # every suffix matches the whole prefix
    S = lc(2223)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.sumScores(s)), 2)
    assert out[0] == n * (n + 1) // 2


@case("2563-max")
def _(h):
    n = 10**5
    nums = [R.randint(-5 * 10**8, 5 * 10**8) for _ in range(n)]
    S = lc(2563)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.countFairPairs(nums, -10**9, 10**9)), 2)
    assert out[0] == n * (n - 1) // 2


@case("2918-max")
def _(h):
    n = 10**5
    nums1, nums2 = [0] * n, [10**6] * n
    S = lc(2918)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.minSum(nums1, nums2)), 2)
    assert out[0] == 10**6 * n
    assert S.minSum(nums2, nums1) == 10**6 * n
