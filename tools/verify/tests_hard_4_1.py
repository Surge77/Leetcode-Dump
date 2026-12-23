"""Checks for the hard-topic notes, part 4: LeetCode examples, brute vs optimized, one max-size run."""
import random

from harness import case
from tests_b10 import timed_call

R = random.Random(941)


@case(718)
def _(h):
    brute, opt = h.lc_pair(718, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.findLength([1, 2, 3, 2, 1], [3, 2, 1, 4, 7]) == 3
    assert o.findLength([0, 0, 0, 0, 0], [0, 0, 0, 0, 0]) == 5
    for _ in range(300):
        a = [R.randint(0, 3) for _ in range(R.randint(1, 10))]
        c = [R.randint(0, 3) for _ in range(R.randint(1, 10))]
        assert b.findLength(a, c) == o.findLength(a, c), (a, c)
    big = [0] * 1000
    assert o.findLength(big, big[:]) == 1000
    timed_call(lambda: o.findLength(big, big[:]), 2)


@case(1316)
def _(h):
    brute, opt = h.lc_pair(1316, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.distinctEchoSubstrings("abcabcabc") == 3
    assert o.distinctEchoSubstrings("leetcodeleetcode") == 2
    for _ in range(300):
        text = "".join(R.choice("abc") for _ in range(R.randint(1, 14)))
        assert b.distinctEchoSubstrings(text) == o.distinctEchoSubstrings(text), text
    big = "a" * 2000  # every length has a long run of matches and hits
    assert o.distinctEchoSubstrings(big) == 1000
    timed_call(lambda: o.distinctEchoSubstrings(big), 2)


def random_path(n, length):
    path = [R.randrange(n)]
    while len(path) < length:
        nxt = R.randrange(n)
        if nxt != path[-1]:
            path.append(nxt)
    return path


@case(1923)
def _(h):
    brute, opt = h.lc_pair(1923, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.longestCommonSubpath(5, [[0, 1, 2, 3, 4], [2, 3, 4], [4, 0, 1, 2, 3]]) == 2
    assert o.longestCommonSubpath(3, [[0], [1], [2]]) == 0
    assert o.longestCommonSubpath(5, [[0, 1, 2, 3, 4], [4, 3, 2, 1, 0]]) == 1
    for _ in range(300):
        n = R.randint(2, 4)
        paths = [random_path(n, R.randint(1, 7)) for _ in range(R.randint(2, 4))]
        assert b.longestCommonSubpath(n, paths) == o.longestCommonSubpath(n, paths), (n, paths)
    path = random_path(100_000, 50_000)
    big = [path, path[:]]  # identical paths: every search step succeeds
    assert o.longestCommonSubpath(100_000, big) == 50_000
    timed_call(lambda: o.longestCommonSubpath(100_000, big), 2)


def calls(n_calls, coord, max_len):
    """Random add / remove / query calls as (name, left, right) with 1 <= left < right <= coord."""
    out = []
    for _ in range(n_calls):
        left = R.randint(1, coord - 1)
        right = min(coord, left + R.randint(1, max_len))
        out.append((R.choice(["addRange", "removeRange", "queryRange", "queryRange"]), left, right))
    return out


@case(715)
def _(h):
    brute, opt = h.lc_pair(715, "RangeModule")
    m = opt["RangeModule"]()
    m.addRange(10, 20)
    m.removeRange(14, 16)
    assert [m.queryRange(10, 14), m.queryRange(13, 15), m.queryRange(16, 17)] == [True, False, True]
    for _ in range(300):
        b, o = brute["RangeModule"](), opt["RangeModule"]()
        for name, left, right in calls(40, 25, 8):
            assert getattr(b, name)(left, right) == getattr(o, name)(left, right), (name, left, right)
    o = opt["RangeModule"]()
    disjoint = [("addRange", 100_000 * i + 1, 100_000 * i + 2) for i in range(5000)]  # list grows to 5000
    big = disjoint + calls(5000, 10**9, 10**6)  # 10^4 calls in all

    def run():
        for name, left, right in big:
            getattr(o, name)(left, right)

    timed_call(run, 2)


@case(732)
def _(h):
    brute, opt = h.lc_pair(732, "MyCalendarThree")
    m = opt["MyCalendarThree"]()
    got = [m.book(s, e) for s, e in [(10, 20), (50, 60), (10, 40), (5, 15), (5, 10), (25, 55)]]
    assert got == [1, 1, 2, 3, 3, 3], got
    for _ in range(300):
        b, o = brute["MyCalendarThree"](), opt["MyCalendarThree"]()
        for _ in range(25):
            s = R.randint(0, 14)
            e = R.randint(s + 1, 15)
            assert b.book(s, e) == o.book(s, e), (s, e)
    o = opt["MyCalendarThree"]()
    spans = []
    for _ in range(400):
        s = R.randint(0, 10**9 - 2)
        spans.append((s, R.randint(s + 1, 10**9)))

    def run():
        for s, e in spans:
            o.book(s, e)

    timed_call(run, 2)


@case(1395)
def _(h):
    brute, opt = h.lc_pair(1395, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.numTeams([2, 5, 3, 4, 1]) == 3
    assert o.numTeams([2, 1, 3]) == 0
    assert o.numTeams([1, 2, 3, 4]) == 4
    for _ in range(300):
        rating = R.sample(range(1, 40), R.randint(3, 12))
        assert b.numTeams(rating) == o.numTeams(rating), rating
    big = R.sample(range(1, 100_001), 1000)
    timed_call(lambda: o.numTeams(big), 2)
    inc = list(range(1, 1001))  # every triple is a team
    assert o.numTeams(inc) == 1000 * 999 * 998 // 6


@case(1521)
def _(h):
    brute, opt = h.lc_pair(1521, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.closestToTarget([9, 12, 3, 7, 15], 5) == 2
    assert o.closestToTarget([1000000, 1000000, 1000000], 1) == 999999
    assert o.closestToTarget([1, 2, 4, 8, 16], 0) == 0
    for _ in range(300):
        arr = [R.randint(1, 63) for _ in range(R.randint(1, 10))]
        target = R.randint(0, 80)
        assert b.closestToTarget(arr, target) == o.closestToTarget(arr, target), (arr, target)
    full = (1 << 19) - 1  # each element clears one bit: ~19 distinct ANDs ending at every index
    big = [full ^ (1 << (i % 19)) for i in range(100_000)]
    timed_call(lambda: o.closestToTarget(big, 0), 2)


def random_graph(n, extra):
    """Connected graph on n nodes: a random tree plus up to `extra` more distinct edges, weights 1..3."""
    pairs = set()
    for v in range(1, n):
        pairs.add((R.randrange(v), v))
    for _ in range(extra):
        a, c = sorted(R.sample(range(n), 2))
        pairs.add((a, c))
    edges = [[a, c, R.randint(1, 3)] for a, c in pairs]
    R.shuffle(edges)
    return edges


@case(1489)
def _(h):
    brute, opt = h.lc_pair(1489, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()

    def norm(res):
        return [sorted(res[0]), sorted(res[1])]

    ex1 = [[0, 1, 1], [1, 2, 1], [2, 3, 2], [0, 3, 2], [0, 4, 3], [3, 4, 3], [1, 4, 6]]
    assert norm(o.findCriticalAndPseudoCriticalEdges(5, ex1)) == [[0, 1], [2, 3, 4, 5]]
    ex2 = [[0, 1, 1], [1, 2, 1], [2, 3, 1], [0, 3, 1]]
    assert norm(o.findCriticalAndPseudoCriticalEdges(4, ex2)) == [[], [0, 1, 2, 3]]
    for _ in range(300):
        n = R.randint(2, 5)
        edges = random_graph(n, R.randint(0, 4))
        want = norm(b.findCriticalAndPseudoCriticalEdges(n, edges))
        assert norm(o.findCriticalAndPseudoCriticalEdges(n, edges)) == want, (n, edges)
    big = random_graph(100, 101)  # 99 tree edges + up to 101 more: at the 200-edge limit
    timed_call(lambda: o.findCriticalAndPseudoCriticalEdges(100, big), 2)


@case(2360)
def _(h):
    brute, opt = h.lc_pair(2360, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.longestCycle([3, 3, 4, 2, 3]) == 3
    assert o.longestCycle([2, -1, 3, 1]) == -1
    for _ in range(300):
        n = R.randint(2, 9)
        edges = [R.choice([x for x in range(-1, n) if x != i]) for i in range(n)]
        assert b.longestCycle(edges[:]) == o.longestCycle(edges[:]), edges
    n = 100_000
    ring = [(i + 1) % n for i in range(n)]
    assert o.longestCycle(ring) == n
    tail = [(i + 1) % n if i % 2 else (i + 2) % n for i in range(n)]
    timed_call(lambda: o.longestCycle(ring), 2)
    timed_call(lambda: o.longestCycle(tail), 2)
