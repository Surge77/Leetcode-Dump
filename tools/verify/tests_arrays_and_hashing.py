"""Checks for the notes in Arrays_and_Hashing/ added with tools/new_note.py."""
import random

from harness import case
from tests_b10 import timed_call


@case(645)
def _(h):
    brute, opt = h.lc_pair(645, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.findErrorNums([1, 2, 2, 4]) == [2, 3]
    assert o.findErrorNums([1, 1]) == [1, 2]
    rng = random.Random(645)

    def broken(n):
        nums = list(range(1, n + 1))
        dup, miss = rng.sample(nums, 2)
        nums[nums.index(miss)] = dup
        rng.shuffle(nums)
        return nums, [dup, miss]

    for _ in range(400):
        nums, want = broken(rng.randint(2, 12))
        assert b.findErrorNums(nums[:]) == o.findErrorNums(nums[:]) == want, nums  # the optimized one reorders its input
    big, want = broken(10_000)
    assert o.findErrorNums(big[:]) == want
    timed_call(lambda: o.findErrorNums(big[:]), 1)


@case(442)
def _(h):
    brute, opt = h.lc_pair(442, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert sorted(o.findDuplicates([4, 3, 2, 7, 8, 2, 3, 1])) == [2, 3]
    assert o.findDuplicates([1, 1, 2]) == [1] and o.findDuplicates([1]) == []
    rng = random.Random(442)

    def build(n, d):  # d values appear twice, d values are missing, the rest once
        values = list(range(1, n + 1))
        dups = rng.sample(values, d)
        taken = set(dups)
        missing = set(rng.sample([v for v in values if v not in taken], d))
        nums = [v for v in values if v not in missing] + dups
        rng.shuffle(nums)
        return nums, sorted(dups)

    for _ in range(400):
        n = rng.randint(1, 14)
        nums, want = build(n, rng.randint(0, n // 2))
        assert sorted(b.findDuplicates(nums[:])) == sorted(o.findDuplicates(nums[:])) == want, nums
    big, want = build(100_000, 50_000)
    assert sorted(o.findDuplicates(big[:])) == want
    timed_call(lambda: o.findDuplicates(big[:]), 1)


@case(997)
def _(h):
    brute, opt = h.lc_pair(997, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.findJudge(2, [[1, 2]]) == 2
    assert o.findJudge(3, [[1, 3], [2, 3]]) == 3
    assert o.findJudge(3, [[1, 3], [2, 3], [3, 1]]) == -1
    assert o.findJudge(1, []) == 1
    rng = random.Random(997)
    found = 0
    for _ in range(500):
        n = rng.randint(1, 6)
        pairs = [[a, c] for a in range(1, n + 1) for c in range(1, n + 1) if a != c]
        if rng.random() < 0.6:  # plant a judge, then add noise that never makes the judge trust anyone
            judge = rng.randint(1, n)
            trust = [[a, judge] for a in range(1, n + 1) if a != judge and rng.random() < 0.9]
            trust += [p for p in pairs if judge not in p and rng.random() < 0.3]
        else:
            trust = rng.sample(pairs, rng.randint(0, len(pairs)))
        rng.shuffle(trust)
        want = b.findJudge(n, trust)
        assert o.findJudge(n, trust) == want, (n, trust)
        found += want != -1
    assert 80 < found < 450, found  # both outcomes are exercised
    n, judge = 1000, 500
    trust = [[a, judge] for a in range(1, n + 1) if a != judge]
    others = [[a, c] for a in range(1, 31) for c in range(1, n + 1) if a != c and a != judge and c != judge]
    trust += others[:9000]
    assert o.findJudge(n, trust) == judge
    timed_call(lambda: o.findJudge(n, trust), 1)
