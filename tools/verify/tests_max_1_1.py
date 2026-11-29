"""Max-constraint timing runs, part 1.1: one input at the upper constraints per note.

The optimized solution must finish inside the limit; VERIFY_TIMING=1 and `review.py check` enforce it.
"""
import random

from harness import build_list, case, lc, list_to_py
from tests_b10 import timed_call

R = random.Random(101)


@case("1-max")
def _(h):
    n = 10**4
    nums = R.sample(range(-10**9, 10**9), n)
    i, j = R.sample(range(n), 2)
    target = nums[i] + nums[j]
    S = lc(1)["Solution"]()
    timed_call(lambda: S.twoSum(nums, target), 2)


@case("6-max")
def _(h):
    s = "".join(R.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(1000))
    S = lc(6)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.convert(s, 500)), 2)
    assert sorted(out[0]) == sorted(s)


@case("11-max")
def _(h):
    n = 10**5
    heights = [10**4] * n
    S = lc(11)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.maxArea(heights)), 2)
    assert out[0] == 10**4 * (n - 1)


@case("17-max")
def _(h):
    S = lc(17)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.letterCombinations("7979")), 2)
    assert len(out[0]) == 256 and len(set(out[0])) == 256


@case("22-max")
def _(h):
    S = lc(22)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.generateParenthesis(8)), 2)
    assert len(out[0]) == 1430 and len(set(out[0])) == 1430


@case("28-max")
def _(h):
    hay = "a" * 10**4
    needle = "a" * 5000 + "b"
    S = lc(28)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.strStr(hay, needle)), 2)
    assert out[0] == -1


@case("35-max")
def _(h):
    nums = list(range(-5000, 5000))
    S = lc(35)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.searchInsert(nums, 10**4)), 2)
    assert out[0] == len(nums)


@case("45-max")
def _(h):
    nums = [1] * 10**4
    S = lc(45)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.jump(nums)), 2)
    assert out[0] == 10**4 - 1


@case("50-max")
def _(h):
    S = lc(50)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.myPow(-1.0, 2**31 - 1)), 2)
    assert out[0] == -1.0


@case("55-max")
def _(h):
    nums = [1] * 10**4
    S = lc(55)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.canJump(nums)), 2)
    assert out[0] is True


@case("61-max")
def _(h):
    vals = [R.randint(-100, 100) for _ in range(500)]
    head = build_list(vals)
    k = 2 * 10**9 - 1
    S = lc(61)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.rotateRight(head, k)), 2)
    r = k % 500
    assert list_to_py(out[0]) == vals[-r:] + vals[:-r]


@case("69-max")
def _(h):
    S = lc(69)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.mySqrt(2**31 - 1)), 2)
    assert out[0] == 46340


@case("74-max")
def _(h):
    vals = list(range(-5000, 5000))
    matrix = [vals[r * 100:(r + 1) * 100] for r in range(100)]
    S = lc(74)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.searchMatrix(matrix, 5000)), 2)
    assert out[0] is False


@case("78-max")
def _(h):
    nums = list(range(-5, 5))
    S = lc(78)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.subsets(nums)), 2)
    assert len(out[0]) == 1024 and len({tuple(sorted(x)) for x in out[0]}) == 1024


@case("84-max")
def _(h):
    n = 10**5
    heights = [i // 10 for i in range(n)]
    S = lc(84)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.largestRectangleArea(heights)), 2)
    assert out[0] == max(v * (n - i) for i, v in enumerate(heights))


@case("92-max")
def _(h):
    vals = [R.randint(-500, 500) for _ in range(500)]
    head = build_list(vals)
    S = lc(92)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.reverseBetween(head, 1, 500)), 2)
    assert list_to_py(out[0]) == vals[::-1]
