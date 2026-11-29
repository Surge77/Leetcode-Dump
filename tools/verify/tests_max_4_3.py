"""Max-constraint timing runs, part 4.3: one input at the upper constraints per note.

The optimized solution must finish inside the limit; VERIFY_TIMING=1 and `review.py check` enforce it.
"""
import random
import string
from math import comb

from harness import TreeNode, case, lc
from tests_b10 import timed_call

R = random.Random(403)


@case("242-max")
def _(h):
    n = 5 * 10**4
    s = "".join(R.choice(string.ascii_lowercase) for _ in range(n))
    t = list(s)
    R.shuffle(t)
    t = "".join(t)
    S = lc(242)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.isAnagram(s, t)), 2)
    assert out[0] is True


@case("289-max")
def _(h):
    n = 25
    board = [[R.randint(0, 1) for _ in range(n)] for _ in range(n)]
    want = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            live = sum(board[r][c] for r in range(i - 1, i + 2) for c in range(j - 1, j + 2)
                       if 0 <= r < n and 0 <= c < n and (r, c) != (i, j))
            want[i][j] = int(live == 3 or (live == 2 and board[i][j] == 1))
    S = lc(289)["Solution"]()
    timed_call(lambda: S.gameOfLife(board), 2)
    assert board == want


@case("304-max")
def _(h):
    n = 200
    matrix = [[R.randint(-10**4, 10**4) for _ in range(n)] for _ in range(n)]
    qs = []
    for _ in range(10**4):
        r1, r2 = sorted((R.randrange(n), R.randrange(n)))
        c1, c2 = sorted((R.randrange(n), R.randrange(n)))
        qs.append((r1, c1, r2, c2))
    qs[0] = (0, 0, n - 1, n - 1)
    cls = lc(304)["NumMatrix"]
    got = []

    def run():
        nm = cls(matrix)
        for q in qs:
            got.append(nm.sumRegion(*q))

    timed_call(run, 2)
    assert got[0] == sum(map(sum, matrix))
    for q, g in list(zip(qs, got))[:20]:
        assert g == sum(matrix[r][c] for r in range(q[0], q[2] + 1) for c in range(q[1], q[3] + 1))


@case("315-max")
def _(h):
    n = 10**5
    nums = sorted((R.randint(-10**4, 10**4) for _ in range(n)), reverse=True)  # descending: big counts
    S = lc(315)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.countSmaller(nums)), 3)
    for i in (0, 1, n // 2, n - 2, n - 1):
        assert out[0][i] == sum(1 for x in nums[i + 1:] if x < nums[i])


@case("337-max")
def _(h):
    n = 10**4
    vals = [R.randint(0, 10**4) for _ in range(n)]
    root = TreeNode(vals[0])
    cur = root
    for v in vals[1:]:  # left-skewed chain: a line of houses
        cur.left = TreeNode(v)
        cur = cur.left
    prev2 = prev1 = 0
    for v in vals:
        prev2, prev1 = prev1, max(prev1, prev2 + v)
    S = lc(337)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.rob(root)), 2)
    assert out[0] == prev1


@case("371-max")
def _(h):
    S = lc(371)["Solution"]()
    out = []
    timed_call(lambda: out.append([S.getSum(a, b) for a in (-1000, 1000, -1) for b in (-1000, 1000, 1)]), 2)
    assert out[0] == [a + b for a in (-1000, 1000, -1) for b in (-1000, 1000, 1)]


@case("383-max")
def _(h):
    n = 10**5
    magazine = [R.choice(string.ascii_lowercase) for _ in range(n)]
    note = magazine[:]
    R.shuffle(note)
    note, magazine = "".join(note), "".join(magazine)
    S = lc(383)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.canConstruct(note, magazine)), 2)
    assert out[0] is True


@case("416-max")
def _(h):
    nums = [100] * 199 + [98]  # even total 19998, odd half and all-even items: unreachable, full table
    S = lc(416)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.canPartition(nums)), 2)
    assert out[0] is False


@case("435-max")
def _(h):
    n = 10**5
    intervals = [[i, i + 1] for i in range(-5 * 10**4, 5 * 10**4)]  # touching, none overlap
    R.shuffle(intervals)
    S = lc(435)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.eraseOverlapIntervals(intervals)), 2)
    assert len(intervals) == n and out[0] == 0
    same = [[0, 1] for _ in range(n)]
    assert S.eraseOverlapIntervals(same) == n - 1


@case("494-max")
def _(h):
    nums = [50] * 20  # sum 1000
    S = lc(494)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.findTargetSumWays(nums, 0)), 2)
    assert out[0] == comb(20, 10)
