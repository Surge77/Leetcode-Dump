"""Max-constraint timing runs, part 2.3: one input at the upper constraints per note.

The optimized solution must finish inside the limit; VERIFY_TIMING=1 and `review.py check` enforce it.
"""
import math
import random
from bisect import bisect_left, bisect_right
from collections import Counter

from harness import case, lc
from tests_b10 import timed_call

R = random.Random(203)
MOD = 10**9 + 7


@case("698-max")
def _(h):
    nums = [4] * 15 + [2]  # sum 62 halves to 31, but every number is even
    S = lc(698)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.canPartitionKSubsets(nums, 2)), 2)
    assert out == [False]


@case("739-max")
def _(h):
    n = 10**5
    temps = [70] * (n - 1) + [71]  # the stack grows to n - 1, then the last day pops it all
    S = lc(739)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.dailyTemperatures(temps)), 2)
    assert out[0] == [n - 1 - i for i in range(n - 1)] + [0]


@case("787-max")
def _(h):
    n = 100
    flights = [[i, j, 1 if j == i + 1 else 10**4] for i in range(n) for j in range(n) if i != j]
    R.shuffle(flights)
    S = lc(787)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.findCheapestPrice(n, flights, 0, n - 1, n - 2)), 2)
    assert out == [n - 1]


@case("875-max")
def _(h):
    n = 10**4
    piles = [R.randint(1, 10**9) for _ in range(n)]
    S = lc(875)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.minEatingSpeed(piles, n)), 2)
    assert out == [max(piles)]  # h == n forces one pile per hour


@case("902-max")
def _(h):
    digits = [str(d) for d in range(1, 10)]
    S = lc(902)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.atMostNGivenDigitSet(digits, 10**9)), 2)
    assert out == [sum(9**length for length in range(1, 10))]


@case("994-max")
def _(h):
    grid = [[1] * 10 for _ in range(10)]
    grid[0][0] = 2
    S = lc(994)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.orangesRotting(grid)), 2)
    assert out == [18]


@case("1046-max")
def _(h):
    stones = [1000] * 30
    S = lc(1046)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.lastStoneWeight(stones)), 2)
    assert out == [0]


@case("1155-max")
def _(h):
    n = k = 30
    target = 465
    ways = {0: 1}
    for _ in range(n):
        nxt = Counter()
        for total, c in ways.items():
            for face in range(1, k + 1):
                nxt[total + face] += c
        ways = nxt
    S = lc(1155)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.numRollsToTarget(n, k, target)), 2)
    assert out == [ways[target] % MOD]


@case("1235-max")
def _(h):
    n = 5 * 10**4
    jobs = [(2 * i + 1, 2 * i + 2, R.randint(1, 10**4)) for i in range(n)]  # pairwise disjoint
    R.shuffle(jobs)
    start, end, profit = (list(col) for col in zip(*jobs))
    S = lc(1235)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.jobScheduling(start, end, profit)), 2)
    assert out == [sum(profit)]


@case("1359-max")
def _(h):
    S = lc(1359)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.countOrders(500)), 2)
    assert out == [math.factorial(1000) // 2**500 % MOD]


@case("1399-max")
def _(h):
    n = 10**4
    sizes = Counter(sum(map(int, str(i))) for i in range(1, n + 1))
    want = sum(1 for c in sizes.values() if c == max(sizes.values()))
    S = lc(1399)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.countLargestGroup(n)), 2)
    assert out == [want]


@case("1550-max")
def _(h):
    arr = [1, 3, 2] * 333 + [1]  # never three odds in a row
    S = lc(1550)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.threeConsecutiveOdds(arr)), 2)
    assert out == [False]


@case("1649-max")
def _(h):
    n = 10**5
    ins = [R.randint(1, n) for _ in range(n)]
    seen, want = [], 0
    for v in ins:
        want += min(bisect_left(seen, v), len(seen) - bisect_right(seen, v))
        seen.insert(bisect_left(seen, v), v)
    S = lc(1649)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.createSortedArray(ins)), 3)
    assert out == [want % MOD]


@case("1920-max")
def _(h):
    nums = list(range(1000))
    R.shuffle(nums)
    want = [nums[v] for v in nums]
    S = lc(1920)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.buildArray(nums)), 2)
    assert out[0] == want


@case("2176-max")
def _(h):
    nums = [R.choice((1, 2)) for _ in range(100)]
    want = sum(1 for i in range(100) for j in range(i + 1, 100) if nums[i] == nums[j] and i * j % 100 == 0)
    S = lc(2176)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.countPairs(nums, 100)), 2)
    assert out == [want]


@case("2444-max")
def _(h):
    n = 10**5
    nums = [10**6] * n  # minK == maxK == 10^6: every subarray counts
    S = lc(2444)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.countSubarrays(nums, 10**6, 10**6)), 2)
    assert out == [n * (n + 1) // 2]


@case("2894-max")
def _(h):
    n, m = 1000, 1
    S = lc(2894)["Solution"]()
    out = []
    timed_call(lambda: out.append((S.differenceOfSums(n, m), S.differenceOfSums(n, 1000), S.differenceOfSums(1000, 7))), 2)
    total = n * (n + 1) // 2
    k = 1000 // 7
    assert out == [(-total, total - 2000, total - 2 * 7 * k * (k + 1) // 2)]


@case("3392-max")
def _(h):
    nums = [R.randint(-100, 100) for _ in range(100)]
    want = sum(1 for i in range(98) if 2 * (nums[i] + nums[i + 2]) == nums[i + 1])
    S = lc(3392)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.countSubarrays(nums)), 2)
    assert out == [want]
