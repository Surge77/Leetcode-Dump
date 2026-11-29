"""Max-constraint timing runs, part 3.3: one input at the upper constraints per note.

The optimized solution must finish inside the limit; VERIFY_TIMING=1 and `review.py check` enforce it.
"""
import random

from harness import build_list, case, lc
from tests_b10 import timed_call

R = random.Random(303)


@case("560-max")
def _(h):
    n = 2 * 10**4
    nums = [0] * n  # every subarray sums to k = 0
    S = lc(560)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.subarraySum(nums, 0)), 2)
    assert out[0] == n * (n + 1) // 2, out


@case("630-max")
def _(h):
    courses = [[2, 10**4] for _ in range(10**4)]  # only 5000 fit: 5000 heap evictions
    S = lc(630)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.scheduleCourse(courses)), 2)
    assert out[0] == 5000, out


@case("699-max")
def _(h):
    side = 10**6
    positions = [[i, side] for i in range(1, 1001)]  # every square lands on the previous one
    S = lc(699)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.fallingSquares(positions)), 2)
    assert out[0] == [side * (i + 1) for i in range(1000)], out[0][:3]


@case("743-max")
def _(h):
    n = 100
    edges = {(1, v) for v in range(2, n + 1)}  # everything reachable from k = 1
    while len(edges) < 6000:
        u, v = R.sample(range(1, n + 1), 2)
        edges.add((u, v))
    times = [[u, v, R.randint(0, 100)] for u, v in edges]
    S = lc(743)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.networkDelayTime(times, n, 1)), 2)
    assert 0 <= out[0] <= 100, out


@case("796-max")
def _(h):
    s = "a" * 99 + "b"
    S = lc(796)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.rotateString(s, s[37:] + s[:37])), 2)
    assert out[0] is True


@case("876-max")
def _(h):
    head = build_list(list(range(1, 101)))
    S = lc(876)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.middleNode(head)), 2)
    assert out[0].val == 51, out[0].val


@case("907-max")
def _(h):
    n = 3 * 10**4
    arr = list(range(1, n + 1))  # increasing: the stack holds everything until the sentinel
    want = sum((m + 1) * (n - m) for m in range(n)) % (10**9 + 7)
    S = lc(907)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.sumSubarrayMins(arr)), 2)
    assert out[0] == want, out


@case("1008-max")
def _(h):
    preorder = list(range(1000, 900, -1))  # descending: a left-skewed chain of 100
    S = lc(1008)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.bstFromPreorder(preorder)), 2)
    vals, node = [], out[0]
    while node:
        assert node.right is None
        vals.append(node.val)
        node = node.left
    assert vals == preorder


@case("1094-max")
def _(h):
    trips = [[100, 0, 1000] for _ in range(1000)]  # load hits exactly 10^5
    S = lc(1094)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.carPooling(trips, 10**5)), 2)
    assert out[0] is True


@case("1192-max")
def _(h):
    n = 10**5  # a path (DFS depth 10^5) plus one edge closing the cycle 0-1-2
    connections = [[i, i + 1] for i in range(n - 1)] + [[0, 2]]
    S = lc(1192)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.criticalConnections(n, connections)), 2)
    assert len(out[0]) == n - 3, len(out[0])


@case("1318-max")
def _(h):
    a, b, c = 10**9, 10**9 - 1, 1
    want = 0
    for i in range(31):
        x, y, z = a >> i & 1, b >> i & 1, c >> i & 1
        want += (x + y) if z == 0 else int(x == y == 0)
    S = lc(1318)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.minFlips(a, b, c)), 2)
    assert out[0] == want, out


@case("1368-max")
def _(h):
    grid = [[2] * 100 for _ in range(100)]  # every arrow points left: each right/down step costs 1
    S = lc(1368)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.minCost(grid)), 2)
    assert out[0] == 198, out


@case("1406-max")
def _(h):
    S = lc(1406)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.stoneGameIII([0] * (5 * 10**4))), 2)
    assert out[0] == "Tie", out


@case("1584-max")
def _(h):
    points = [[x, 0] for x in R.sample(range(-10**6, 10**6 + 1), 1000)]  # collinear: MST = span
    span = max(p[0] for p in points) - min(p[0] for p in points)
    S = lc(1584)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.minCostConnectPoints(points)), 2)
    assert out[0] == span, out


@case("1752-max")
def _(h):
    nums = list(range(1, 101))
    nums = nums[63:] + nums[:63]
    S = lc(1752)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.check(nums)), 2)
    assert out[0] is True


@case("1922-max")
def _(h):
    S = lc(1922)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.countGoodNumbers(10**15)), 2)
    assert 0 <= out[0] < 10**9 + 7, out


@case("2220-max")
def _(h):
    S = lc(2220)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.minBitFlips(0, 10**9)), 2)
    assert out[0] == bin(10**9).count("1"), out


@case("2521-max")
def _(h):
    nums = list(range(2, 1001)) + R.choices(range(2, 1001), k=10**4 - 999)
    R.shuffle(nums)
    S = lc(2521)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.distinctPrimeFactors(nums)), 2)
    assert out[0] == 168, out  # primes below 1000


@case("2900-max")
def _(h):
    words = [f"w{i}" for i in range(100)]
    groups = [i % 2 for i in range(100)]  # alternating: every word is kept
    S = lc(2900)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.getLongestSubsequence(words, groups)), 2)
    assert out[0] == words


@case("3423-max")
def _(h):
    nums = [R.randint(-100, 100) for _ in range(99)] + [100]
    nums[0] = -100  # the circular pair (last, first) differs by 200
    S = lc(3423)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.maxAdjacentDistance(nums)), 2)
    assert out[0] == 200, out
