"""Max-constraint timing runs, part 1.5: one input at the upper constraints per note.

The optimized solution must finish inside the limit; VERIFY_TIMING=1 and `review.py check` enforce it.
"""
import random
from collections import Counter

from harness import case, lc
from tests_b10 import timed_call

R = random.Random(105)
MOD = 10**9 + 7


@case("1143-max")
def _(h):
    t1 = "".join(R.choice("ab") for _ in range(1000))
    t2 = "".join(R.choice("ab") for _ in range(1000))
    S = lc(1143)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.longestCommonSubsequence(t1, t2)), 2)
    assert 0 < out[0] <= 1000


@case("1220-max")
def _(h):
    n = 2 * 10**4
    S = lc(1220)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.countVowelPermutation(n)), 2)
    a = e = i = o = u = 1
    for _ in range(n - 1):
        a, e, i, o, u = (e + i + u) % MOD, (a + i) % MOD, (e + o) % MOD, i % MOD, (i + o) % MOD
    assert out[0] == (a + e + i + o + u) % MOD


@case("1334-max")
def _(h):
    n = 100
    edges = [[u, v, R.randint(1, 10**4)] for u in range(n) for v in range(u + 1, n)]
    S = lc(1334)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.findTheCity(n, edges, 10**4)), 2)
    assert 0 <= out[0] < n


@case("1394-max")
def _(h):
    arr = [v for v in range(1, 32) for _ in range(v)] + [500] * 4
    R.shuffle(arr)
    S = lc(1394)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.findLucky(arr)), 2)
    assert len(arr) == 500 and out[0] == 31


@case("1539-max")
def _(h):
    arr = list(range(1, 1001))
    S = lc(1539)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.findKthPositive(arr, 1000)), 2)
    assert out[0] == 2000


@case("1631-max")
def _(h):
    heights = [[R.randint(1, 10**6) for _ in range(100)] for _ in range(100)]
    S = lc(1631)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.minimumEffortPath(heights)), 2)
    assert 0 <= out[0] < 10**6


@case("1857-max")
def _(h):
    n = 10**5
    colors = "".join(R.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(n))
    edges = [[i, i + 1] for i in range(n - 1)]
    S = lc(1857)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.largestPathValue(colors, edges)), 3)
    assert out[0] == max(Counter(colors).values())


@case("2094-max")
def _(h):
    digits = list(range(10)) * 10
    S = lc(2094)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.findEvenNumbers(digits)), 2)
    assert out[0] == list(range(100, 999, 2))


@case("2799-max")
def _(h):
    n = 1000
    nums = [i % 500 + 1 for i in range(n)]
    S = lc(2799)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.countCompleteSubarrays(nums)), 2)
    total = len(set(nums))
    expect = 0
    for i in range(n):
        seen = set()
        for j in range(i, n):
            seen.add(nums[j])
            if len(seen) == total:
                expect += n - j
                break
    assert out[0] == expect


@case("3335-max")
def _(h):
    n, t = 10**5, 10**5
    s = "".join(R.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(n))
    S = lc(3335)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.lengthAfterTransformations(s, t)), 2)
    g = [1] * (t + 26)  # g[j]: length of 'a' after j steps; letter i is i steps ahead
    for j in range(26, t + 26):
        g[j] = (g[j - 26] + g[j - 25]) % MOD
    assert out[0] == sum(g[t + ord(c) - 97] for c in s) % MOD
