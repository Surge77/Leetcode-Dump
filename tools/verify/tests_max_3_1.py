"""Max-constraint timing runs, part 3.1: one input at the upper constraints per note.

The optimized solution must finish inside the limit; VERIFY_TIMING=1 and `review.py check` enforce it.
"""
import random

from harness import build_tree, case, lc
from tests_b10 import timed_call

R = random.Random(301)


@case("4-max")
def _(h):
    a = sorted(R.choices(range(-10**6, 10**6 + 1), k=1000))
    b = sorted(R.choices(range(-10**6, 10**6 + 1), k=1000))
    merged = sorted(a + b)
    S = lc(4)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.findMedianSortedArrays(a, b)), 2)
    assert out[0] == (merged[999] + merged[1000]) / 2, out


@case("8-max")
def _(h):
    s = "   -" + "9" * 196  # 200 chars, overflows to INT_MIN
    S = lc(8)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.myAtoi(s)), 2)
    assert out[0] == -2**31, out


@case("13-max")
def _(h):
    S = lc(13)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.romanToInt("MMMDCCCLXXXVIII")), 2)  # the 15-char numeral
    assert out[0] == 3888, out


@case("20-max")
def _(h):
    pairs = {"(": ")", "[": "]", "{": "}"}
    opens = R.choices("([{", k=5000)
    s = "".join(opens) + "".join(pairs[c] for c in reversed(opens))  # nesting depth 5000
    S = lc(20)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.isValid(s)), 2)
    assert out[0] is True


@case("26-max")
def _(h):
    nums = sorted(list(range(-100, 101)) + R.choices(range(-100, 101), k=3 * 10**4 - 201))
    S = lc(26)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.removeDuplicates(nums)), 2)
    assert out[0] == 201 and nums[:201] == list(range(-100, 101)), out


@case("31-max")
def _(h):
    nums = list(range(100, 0, -1))  # last permutation: the whole array gets reversed
    S = lc(31)["Solution"]()
    timed_call(lambda: S.nextPermutation(nums), 2)
    assert nums == list(range(1, 101))


@case("38-max")
def _(h):
    S = lc(38)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.countAndSay(30)), 2)
    assert len(out[0]) == 4462, len(out[0])


@case("48-max")
def _(h):
    matrix = [[R.randint(-1000, 1000) for _ in range(20)] for _ in range(20)]
    want = [list(row) for row in zip(*matrix[::-1])]
    S = lc(48)["Solution"]()
    timed_call(lambda: S.rotate(matrix), 2)
    assert matrix == want


@case("53-max")
def _(h):
    nums = [10**4] * 10**5
    S = lc(53)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.maxSubArray(nums)), 2)
    assert out[0] == 10**9, out


@case("57-max")
def _(h):
    intervals = [[10 * i, 10 * i + 5] for i in range(10**4)]
    S = lc(57)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.insert(intervals, [0, 10**5])), 2)  # swallows every interval
    assert out[0] == [[0, 10**5]], out[0][:3]


@case("64-max")
def _(h):
    grid = [[200] * 200 for _ in range(200)]
    S = lc(64)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.minPathSum(grid)), 2)
    assert out[0] == 200 * 399, out


@case("72-max")
def _(h):
    S = lc(72)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.minDistance("a" * 500, "b" * 500)), 2)
    assert out[0] == 500, out


@case("76-max")
def _(h):
    letters = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    s = "".join(R.choices(letters, k=10**5))
    t = "".join(R.sample(s, len(s)))  # a permutation of s: only s itself covers it
    S = lc(76)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.minWindow(s, t)), 2)
    assert out[0] == s


@case("81-max")
def _(h):
    nums = [1] * 5000  # all equal: every step shrinks both ends by one
    S = lc(81)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.search(nums, 2)), 2)
    assert out[0] is False


@case("88-max")
def _(h):
    a = sorted(R.choices(range(-10**9, 10**9 + 1), k=100))
    b = sorted(R.choices(range(-10**9, 10**9 + 1), k=100))
    nums1 = a + [0] * 100
    S = lc(88)["Solution"]()
    timed_call(lambda: S.merge(nums1, 100, b, 100), 2)
    assert nums1 == sorted(a + b)


@case("96-max")
def _(h):
    S = lc(96)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.numTrees(19)), 2)
    assert out[0] == 1767263190, out


@case("121-max")
def _(h):
    prices = sorted(R.choices(range(10**4 + 1), k=10**5), reverse=True)  # never rises
    S = lc(121)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.maxProfit(prices)), 2)
    assert out[0] == 0, out


@case("129-max")
def _(h):
    root = build_tree([R.randint(0, 9) for _ in range(1000)])  # complete tree, depth 10
    S = lc(129)["Solution"]()
    timed_call(lambda: S.sumNumbers(root), 2)


@case("139-max")
def _(h):
    runs = ["a" * k for k in range(1, 21)]
    others = set()
    while len(others) < 980:
        others.add("".join(R.choices("cdefghijklmnopqrstuvwxyz", k=R.randint(1, 20))))
    words = runs + sorted(others)
    s = "a" * 299 + "b"  # every prefix of a's splits; the trailing b never does
    S = lc(139)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.wordBreak(s, words)), 2)
    assert out[0] is False


@case("145-max")
def _(h):
    vals = []
    for v in range(100):
        vals += [v - 50, None]
    root = build_tree(vals[:-1])  # right-skewed chain of 100 nodes
    S = lc(145)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.postorderTraversal(root)), 2)
    assert out[0] == list(range(49, -51, -1)), out[0][:5]
