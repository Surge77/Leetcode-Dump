"""Max-constraint timing runs, part 2.1: one input at the upper constraints per note.

The optimized solution must finish inside the limit; VERIFY_TIMING=1 and `review.py check` enforce it.
"""
import math
import random

from harness import TreeNode, build_list, case, list_to_py, lc
from tests_b10 import timed_call

R = random.Random(201)


@case("2-max")
def _(h):
    digits = [9] * 100
    l1, l2 = build_list(digits), build_list(digits)
    S = lc(2)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.addTwoNumbers(l1, l2)), 2)
    got = int("".join(map(str, reversed(list_to_py(out[0])))))
    assert got == 2 * (10**100 - 1)


@case("7-max")
def _(h):
    S = lc(7)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.reverse(-2**31)), 2)
    assert out == [0]


@case("12-max")
def _(h):
    S = lc(12)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.intToRoman(3999)), 2)
    assert out == ["MMMCMXCIX"]


@case("19-max")
def _(h):
    vals = list(range(1, 31))
    head = build_list(vals)
    S = lc(19)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.removeNthFromEnd(head, 30)), 2)
    assert list_to_py(out[0]) == vals[1:]


@case("23-max")
def _(h):
    vals = [R.randint(-10**4, 10**4) for _ in range(10**4)]
    lists = [build_list([v]) for v in vals]
    S = lc(23)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.mergeKLists(lists)), 2)
    assert list_to_py(out[0]) == sorted(vals)


@case("29-max")
def _(h):
    S = lc(29)["Solution"]()
    out = []
    timed_call(lambda: out.append((S.divide(-2**31, 1), S.divide(2**31 - 1, 1), S.divide(-2**31, -1))), 2)
    assert out == [(-2**31, 2**31 - 1, 2**31 - 1)]


@case("36-max")
def _(h):
    board = [[str((r * 3 + r // 3 + c) % 9 + 1) for c in range(9)] for r in range(9)]
    S = lc(36)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.isValidSudoku(board)), 2)
    assert out == [True]


@case("46-max")
def _(h):
    nums = [-10, -3, 0, 4, 7, 10]
    S = lc(46)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.permute(nums)), 2)
    assert len(out[0]) == 720 and len({tuple(p) for p in out[0]}) == 720


@case("51-max")
def _(h):
    S = lc(51)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.solveNQueens(9)), 2)
    assert len(out[0]) == 352


@case("56-max")
def _(h):
    intervals = [[i, i] for i in range(10**4)]
    R.shuffle(intervals)
    S = lc(56)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.merge(intervals)), 2)
    assert out[0] == [[i, i] for i in range(10**4)]


@case("62-max")
def _(h):
    S = lc(62)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.uniquePaths(100, 100)), 2)
    assert out == [math.comb(198, 99)]


@case("70-max")
def _(h):
    S = lc(70)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.climbStairs(45)), 2)
    assert out == [1836311903]


@case("75-max")
def _(h):
    nums = [R.randint(0, 2) for _ in range(300)]
    want = sorted(nums)
    S = lc(75)["Solution"]()
    timed_call(lambda: S.sortColors(nums), 2)
    assert nums == want


@case("79-max")
def _(h):
    board = [["A"] * 6 for _ in range(6)]
    board[0][0] = "B"
    word = "A" * 13 + "BA"
    S = lc(79)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.exist(board, word)), 2)
    assert out == [True]  # a snake of 13 A's ends next to the B, then one more A


@case("86-max")
def _(h):
    vals = [R.randint(-100, 100) for _ in range(200)]
    head = build_list(vals)
    S = lc(86)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.partition(head, 0)), 2)
    want = [v for v in vals if v < 0] + [v for v in vals if v >= 0]
    assert list_to_py(out[0]) == want


def _chain(n, side):
    root = cur = TreeNode(0)
    for i in range(1, n):
        node = TreeNode(i % 100)
        if side == "left":
            cur.left = node
        else:
            cur.right = node
        cur = node
    return root


@case("94-max")
def _(h):
    root = _chain(100, "left")
    S = lc(94)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.inorderTraversal(root)), 2)
    assert out[0] == [i % 100 for i in range(99, -1, -1)]


@case("101-max")
def _(h):
    root = TreeNode(1)
    root.left, root.right = _chain(499, "left"), _chain(499, "right")
    S = lc(101)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.isSymmetric(root)), 2)
    assert out == [True]


@case("118-max")
def _(h):
    S = lc(118)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.generate(30)), 2)
    assert len(out[0]) == 30 and out[0][-1][14] == math.comb(29, 14) and sum(out[0][-1]) == 2**29


@case("127-max")
def _(h):
    words = {"".join(R.choices("abc", k=10)) for _ in range(6000)}
    words.discard("zzzzzzzzzz")
    words = sorted(words)[:4999] + ["zzzzzzzzzz"]
    R.shuffle(words)
    begin = "".join(R.choices("abc", k=10))
    S = lc(127)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.ladderLength(begin, "zzzzzzzzzz", words)), 2)
    assert out == [0]


@case("136-max")
def _(h):
    vals = R.sample(range(-3 * 10**4, 3 * 10**4 + 1), 15000)
    nums = vals + vals[:-1]
    R.shuffle(nums)
    S = lc(136)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.singleNumber(nums)), 2)
    assert out == [vals[-1]]


@case("144-max")
def _(h):
    root = _chain(100, "right")
    S = lc(144)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.preorderTraversal(root)), 2)
    assert out[0] == [i % 100 for i in range(100)]


@case("152-max")
def _(h):
    n = 2 * 10**4
    nums = [R.choice((-1, 1)) for _ in range(n)]
    nums[R.randrange(n)] = 2
    nums[R.randrange(n)] = -2
    best = hi = lo = nums[0]
    for v in nums[1:]:
        hi, lo = max(v, hi * v, lo * v), min(v, hi * v, lo * v)
        best = max(best, hi)
    S = lc(152)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.maxProduct(nums)), 2)
    assert out == [best]
