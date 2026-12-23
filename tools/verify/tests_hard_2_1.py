"""Checks for the hard-topic notes, part 2: LeetCode examples, brute vs optimized, one max-size run."""
import random

from harness import case
from tests_b10 import timed_call

R = random.Random(921)


def examples(o, method, pairs):
    for args, expected in pairs:
        assert getattr(o, method)(*args) == expected, (args, expected)


@case(1039)
def _(h):
    brute, opt = h.lc_pair(1039, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    examples(o, "minScoreTriangulation", [(([1, 2, 3],), 6), (([3, 7, 4, 5],), 144), (([1, 3, 1, 4, 1, 5],), 13)])
    for _ in range(300):
        x = [R.randint(1, 100) for _ in range(R.randint(3, 9))]
        assert b.minScoreTriangulation(x) == o.minScoreTriangulation(x), x
    big = [R.randint(1, 100) for _ in range(50)]
    timed_call(lambda: o.minScoreTriangulation(big), 2)


@case(664)
def _(h):
    brute, opt = h.lc_pair(664, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    examples(o, "strangePrinter", [(("aaabbb",), 2), (("aba",), 2)])
    for _ in range(300):
        x = "".join(R.choice("abc") for _ in range(R.randint(1, 10)))
        assert b.strangePrinter(x) == o.strangePrinter(x), x
    big = "ab" * 50  # no runs to collapse, many equal-character matches
    timed_call(lambda: o.strangePrinter(big), 2)
    big = "".join(R.choice("abc") for _ in range(100))
    timed_call(lambda: o.strangePrinter(big), 2)


@case(375)
def _(h):
    brute, opt = h.lc_pair(375, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    examples(o, "getMoneyAmount", [((10,), 16), ((1,), 0), ((2,), 1)])
    for n in range(1, 13):  # every small n, so the upper-half shortcut is checked exhaustively
        assert b.getMoneyAmount(n) == o.getMoneyAmount(n), n
    full = [[0] * 202 for _ in range(202)]  # unpruned minimax table for N = 200: full[lo][hi] is exact
    for length in range(2, 201):
        for lo in range(1, 202 - length):
            hi = lo + length - 1
            full[lo][hi] = min(k + max(full[lo][k - 1], full[k + 1][hi]) for k in range(lo, hi + 1))
    for n in range(1, 201):  # the pruned DP's answer must match the full recurrence for every n
        assert o.getMoneyAmount(n) == full[1][n], n
    timed_call(lambda: o.getMoneyAmount(200), 2)


@case(1335)
def _(h):
    brute, opt = h.lc_pair(1335, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    examples(o, "minDifficulty", [(([6, 5, 4, 3, 2, 1], 2), 7), (([9, 9, 9], 4), -1), (([1, 1, 1], 3), 3)])
    for _ in range(300):
        x = [R.randint(0, 50) for _ in range(R.randint(1, 9))]
        d = R.randint(1, 10)
        assert b.minDifficulty(x, d) == o.minDifficulty(x, d), (x, d)
    big = [R.randint(0, 1000) for _ in range(300)]
    timed_call(lambda: o.minDifficulty(big, 10), 2)
    big = list(range(1000, 700, -1))  # strictly decreasing: every block max is its first job
    timed_call(lambda: o.minDifficulty(big, 10), 2)


@case(877)
def _(h):
    brute, opt = h.lc_pair(877, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    examples(o, "stoneGame", [(([5, 3, 4, 5],), True), (([3, 7, 2, 3],), True)])
    for _ in range(300):
        x = [R.randint(1, 20) for _ in range(2 * R.randint(1, 5))]
        if sum(x) % 2 == 0:
            x[0] += 1 if x[0] < 20 else -1
        assert b.stoneGame(x) == o.stoneGame(x) is True, x
    big = [R.randint(1, 500) for _ in range(500)]
    if sum(big) % 2 == 0:
        big[0] += 1 if big[0] < 500 else -1
    timed_call(lambda: o.stoneGame(big), 2)


@case(1140)
def _(h):
    brute, opt = h.lc_pair(1140, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    examples(o, "stoneGameII", [(([2, 7, 9, 4, 4],), 10), (([1, 2, 3, 4, 5, 100],), 104)])
    for _ in range(300):
        x = [R.randint(1, 20) for _ in range(R.randint(1, 9))]
        assert b.stoneGameII(x) == o.stoneGameII(x), x
    big = [R.randint(1, 10000) for _ in range(100)]
    timed_call(lambda: o.stoneGameII(big), 2)
    big = [10000] * 100
    timed_call(lambda: o.stoneGameII(big), 2)


@case(486)
def _(h):
    brute, opt = h.lc_pair(486, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    examples(o, "predictTheWinner", [(([1, 5, 2],), False), (([1, 5, 233, 7],), True)])
    for _ in range(300):
        x = [R.randint(0, 20) for _ in range(R.randint(1, 12))]
        assert b.predictTheWinner(x) == o.predictTheWinner(x), x
    big = [R.randint(0, 10 ** 7) for _ in range(20)]
    timed_call(lambda: o.predictTheWinner(big), 2)


@case(1510)
def _(h):
    brute, opt = h.lc_pair(1510, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    examples(o, "winnerSquareGame", [((1,), True), ((2,), False), ((4,), True)])
    for n in range(1, 26):
        assert b.winnerSquareGame(n) == o.winnerSquareGame(n), n
    for n in R.sample(range(26, 400), 100):  # larger sizes against the pull-form recurrence
        pull = [False] * (n + 1)
        for i in range(1, n + 1):
            pull[i] = any(not pull[i - k * k] for k in range(1, int(i ** 0.5) + 1))
        assert o.winnerSquareGame(n) == pull[n], n
    timed_call(lambda: o.winnerSquareGame(100000), 2)


@case(1250)
def _(h):
    brute, opt = h.lc_pair(1250, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    examples(o, "isGoodArray", [(([12, 5, 7, 23],), True), (([29, 6, 10],), True), (([3, 6],), False)])
    for _ in range(300):
        x = [R.randint(1, 12) for _ in range(R.randint(1, 4))]
        assert b.isGoodArray(x) == o.isGoodArray(x), x
    big = [2 * R.randint(1, 5 * 10 ** 8) for _ in range(10 ** 5)]  # all even: no early exit
    timed_call(lambda: o.isGoodArray(big), 2)
