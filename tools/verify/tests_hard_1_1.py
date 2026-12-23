"""Checks for the hard-topic notes, part 1: LeetCode examples, brute vs optimized, one max-size run."""
import random

from harness import case
from tests_b10 import timed_call

R = random.Random(911)


def distinct_prefix(n):
    """Brute count of integers in [1, n] whose digits are all different."""
    return sum(1 for x in range(1, n + 1) if len(set(str(x))) == len(str(x)))


@case(1012)
def _(h):
    brute, opt = h.lc_pair(1012, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    for n, want in [(20, 1), (100, 10), (1000, 262)]:
        assert o.numDupDigitsAtMostN(n) == want, n
    for _ in range(300):
        n = R.randint(1, 3000)
        assert b.numDupDigitsAtMostN(n) == o.numDupDigitsAtMostN(n), n
    assert o.numDupDigitsAtMostN(10**9) == 10**9 - 5611770  # 5611770 special numbers below 10^9
    timed_call(lambda: o.numDupDigitsAtMostN(10**9 - 1), 2)


@case(2376)
def _(h):
    brute, opt = h.lc_pair(2376, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    for n, want in [(20, 19), (5, 5), (135, 110)]:
        assert o.countSpecialNumbers(n) == want, n
    for _ in range(300):
        n = R.randint(1, 3000)
        assert b.countSpecialNumbers(n) == o.countSpecialNumbers(n), n
    assert o.countSpecialNumbers(10**9) == 5611770  # 10^9 itself repeats its zeros
    timed_call(lambda: o.countSpecialNumbers(2 * 10**9), 2)


@case(600)
def _(h):
    brute, opt = h.lc_pair(600, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    for n, want in [(5, 5), (1, 2), (2, 3)]:
        assert o.findIntegers(n) == want, n
    for _ in range(300):
        n = R.randint(1, 5000)
        assert b.findIntegers(n) == o.findIntegers(n), n
    for n in range(1, 300):
        assert b.findIntegers(n) == o.findIntegers(n), n
    timed_call(lambda: o.findIntegers(10**9), 2)


@case(552)
def _(h):
    brute, opt = h.lc_pair(552, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    for n, want in [(2, 8), (1, 3), (10101, 183236316)]:
        assert o.checkRecord(n) == want, n
    for n in range(1, 11):
        assert b.checkRecord(n) == o.checkRecord(n), n
    for _ in range(300):
        n = R.randint(1, 8)
        assert b.checkRecord(n) == o.checkRecord(n), n
    timed_call(lambda: o.checkRecord(10**5), 2)


@case(1411)
def _(h):
    brute, opt = h.lc_pair(1411, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    for n, want in [(1, 12), (5000, 30228214)]:
        assert o.numOfWays(n) == want, n
    for _ in range(300):
        n = R.randint(1, 4)
        assert b.numOfWays(n) == o.numOfWays(n), n
    assert b.numOfWays(5) == o.numOfWays(5) == 5118
    timed_call(lambda: o.numOfWays(5000), 2)


@case(1125)
def _(h):
    brute, opt = h.lc_pair(1125, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()

    def check(skills, people, team):
        assert all(isinstance(p, int) and 0 <= p < len(people) for p in team), (people, team)
        known = {s for p in team for s in people[p]}
        assert len(set(team)) == len(team) and known >= set(skills), (skills, people, team)

    examples = [
        (["java", "nodejs", "reactjs"], [["java"], ["nodejs"], ["nodejs", "reactjs"]], 2),
        (
            ["algorithms", "math", "java", "reactjs", "csharp", "aws"],
            [["algorithms", "math", "java"], ["algorithms", "math", "reactjs"], ["java", "csharp", "aws"],
             ["reactjs", "csharp"], ["csharp", "math"], ["aws", "java"]],
            2,
        ),
    ]
    for skills, people, size in examples:
        team = o.smallestSufficientTeam(skills, people)
        check(skills, people, team)
        assert len(team) == size

    def make(k, count, per):
        skills = [f"s{i}" for i in range(k)]
        people = [R.sample(skills, R.randint(0, min(per, k))) for _ in range(count)]
        for s in skills:  # a team must exist
            if not any(s in p for p in people):
                people[R.randrange(count)].append(s)
        return skills, [sorted(set(p)) for p in people]

    for _ in range(300):
        skills, people = make(R.randint(1, 5), R.randint(1, 7), 3)
        want = b.smallestSufficientTeam(skills, people)
        team = o.smallestSufficientTeam(skills, people)
        check(skills, people, team)
        assert len(team) == len(want), (skills, people)
    skills, people = make(16, 60, 8)
    timed_call(lambda: o.smallestSufficientTeam(skills, people), 5)


@case(1434)
def _(h):
    brute, opt = h.lc_pair(1434, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    for hats, want in [([[3, 4], [4, 5], [5]], 1), ([[3, 5, 1], [3, 5]], 4), ([[1, 2, 3, 4]] * 4, 24)]:
        assert o.numberWays(hats) == want, hats
    for _ in range(300):
        hats = [R.sample(range(1, 7), R.randint(1, 6)) for _ in range(R.randint(1, 5))]
        assert b.numberWays(hats) == o.numberWays(hats), hats
    big = [list(range(1, 41)) for _ in range(10)]
    assert o.numberWays(big) == 40 * 39 * 38 * 37 * 36 * 35 * 34 * 33 * 32 * 31 % (10**9 + 7)
    timed_call(lambda: o.numberWays(big), 2)


@case(526)
def _(h):
    brute, opt = h.lc_pair(526, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    for n, want in [(2, 2), (1, 1)]:
        assert o.countArrangement(n) == want, n
    for n in range(1, 9):
        assert b.countArrangement(n) == o.countArrangement(n), n
    for _ in range(300):
        n = R.randint(1, 7)
        assert b.countArrangement(n) == o.countArrangement(n), n
    timed_call(lambda: o.countArrangement(15), 2)


@case(1931)
def _(h):
    brute, opt = h.lc_pair(1931, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    for m, n, want in [(1, 1, 3), (1, 2, 6), (5, 5, 580986)]:
        assert o.colorTheGrid(m, n) == want, (m, n)
    for _ in range(300):
        m, n = R.randint(1, 3), R.randint(1, 4)
        assert b.colorTheGrid(m, n) == o.colorTheGrid(m, n), (m, n)
    timed_call(lambda: o.colorTheGrid(5, 1000), 2)
