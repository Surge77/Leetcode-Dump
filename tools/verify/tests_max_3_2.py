"""Max-constraint timing runs, part 3.2: one input at the upper constraints per note.

The optimized solution must finish inside the limit; VERIFY_TIMING=1 and `review.py check` enforce it.
"""
import random

from harness import case, lc
from tests_b10 import timed_call

R = random.Random(302)


@case("153-max")
def _(h):
    vals = sorted(R.sample(range(-5000, 5001), 5000))
    k = R.randrange(1, 5000)
    nums = vals[k:] + vals[:k]
    S = lc(153)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.findMin(nums)), 2)
    assert out[0] == vals[0], out


@case("172-max")
def _(h):
    S = lc(172)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.trailingZeroes(10**4)), 2)
    assert out[0] == 2499, out


@case("191-max")
def _(h):
    S = lc(191)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.hammingWeight(2**31 - 1)), 2)
    assert out[0] == 31, out


@case("201-max")
def _(h):
    S = lc(201)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.rangeBitwiseAnd(1, 2**31 - 1)), 2)  # 31 shifts
    assert out[0] == 0, out


@case("207-max")
def _(h):
    n = 2000
    pairs = {(i + 1, i) for i in range(n - 1)}  # a 2000-long chain: deepest DFS
    while len(pairs) < 5000:
        a, b = sorted(R.sample(range(n), 2))
        pairs.add((b, a))  # [course, pre] with pre < course: still acyclic
    prereqs = [list(p) for p in pairs]
    S = lc(207)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.canFinish(n, prereqs)), 2)
    assert out[0] is True


@case("213-max")
def _(h):
    S = lc(213)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.rob([1000] * 100)), 2)
    assert out[0] == 50 * 1000, out


@case("217-max")
def _(h):
    nums = R.sample(range(-10**9, 10**9 + 1), 10**5)  # all distinct: scans to the end
    S = lc(217)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.containsDuplicate(nums)), 2)
    assert out[0] is False


@case("228-max")
def _(h):
    nums = list(range(-2**31, -2**31 + 10)) + list(range(2**31 - 10, 2**31))
    S = lc(228)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.summaryRanges(nums)), 2)
    assert out[0] == ["-2147483648->-2147483639", "2147483638->2147483647"], out


@case("233-max")
def _(h):
    S = lc(233)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.countDigitOne(10**9)), 2)
    assert out[0] == 9 * 10**8 + 1, out


@case("239-max")
def _(h):
    n, k = 10**5, 5 * 10**4
    nums = R.choices(range(-10**4, 10**4 + 1), k=n)
    S = lc(239)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.maxSlidingWindow(nums, k)), 2)
    assert len(out[0]) == n - k + 1 and out[0][0] == max(nums[:k])


@case("283-max")
def _(h):
    nums = [R.choice([0, R.randint(-2**31, 2**31 - 1)]) for _ in range(10**4)]
    want = [x for x in nums if x] + [0] * nums.count(0)
    S = lc(283)["Solution"]()
    timed_call(lambda: S.moveZeroes(nums), 2)
    assert nums == want


@case("300-max")
def _(h):
    nums = sorted(R.sample(range(-10**4, 10**4 + 1), 2500))  # strictly increasing: LIS is everything
    S = lc(300)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.lengthOfLIS(nums)), 2)
    assert out[0] == 2500, out


@case("312-max")
def _(h):
    nums = [R.randint(1, 100) for _ in range(300)]
    S = lc(312)["Solution"]()
    timed_call(lambda: S.maxCoins(nums), 5)


@case("329-max")
def _(h):
    n = 200  # snake numbering: one increasing path through every cell
    matrix = [[i * n + (j if i % 2 == 0 else n - 1 - j) for j in range(n)] for i in range(n)]
    S = lc(329)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.longestIncreasingPath(matrix)), 2)
    assert out[0] == n * n, out


@case("354-max")
def _(h):
    envelopes = [[i, i] for i in range(1, 10**5 + 1)]
    R.shuffle(envelopes)
    S = lc(354)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.maxEnvelopes(envelopes)), 2)
    assert out[0] == 10**5, out


@case("380-max")
def _(h):
    pool = R.sample(range(-2**31, 2**31), 1000)
    ops, model, want = [], set(), []
    for _ in range(2 * 10**5 - 1):
        r = R.random()
        if r < 0.45 or not model:
            v = R.choice(pool)
            ops.append(("insert", v))
            want.append(v not in model)
            model.add(v)
        elif r < 0.8:
            v = R.choice(pool)
            ops.append(("remove", v))
            want.append(v in model)
            model.discard(v)
        else:
            ops.append(("getRandom", None))
            want.append(None)
    RS = lc(380)["RandomizedSet"]
    got = []

    def run():
        obj = RS()
        for op, v in ops:
            got.append(obj.getRandom() if v is None else getattr(obj, op)(v))

    timed_call(run, 2)
    assert all(w is None or g == w for g, w in zip(got, want))


@case("410-max")
def _(h):
    S = lc(410)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.splitArray([10**6] * 1000, 50)), 2)
    assert out[0] == 20 * 10**6, out


@case("433-max")
def _(h):
    gene, bank = "AAAAAAAA", []
    for i, ch in enumerate("CCCCCCCCGG"):  # a 10-step chain; the bank graph is a path
        gene = gene[:i % 8] + ch + gene[i % 8 + 1:]
        bank.append(gene)
    S = lc(433)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.minMutation("AAAAAAAA", bank[-1], bank)), 2)
    assert out[0] == 10, out


@case("493-max")
def _(h):
    half = 25000  # each half ascending; every left value > twice every right value
    left = sorted(R.sample(range(2**30, 2**31), half))
    right = sorted(R.sample(range(0, 2**29), half))
    S = lc(493)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.reversePairs(left + right)), 2)
    assert out[0] == half * half, out


@case("509-max")
def _(h):
    S = lc(509)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.fib(30)), 2)
    assert out[0] == 832040, out
