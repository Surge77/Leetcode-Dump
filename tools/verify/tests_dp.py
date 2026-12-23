"""Checks for the notes in DP/ added with tools/new_note.py."""
import random

from harness import case
from tests_b10 import timed_call


@case(887)
def _(h):
    brute, opt = h.lc_pair(887, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.superEggDrop(1, 2) == 2
    assert o.superEggDrop(2, 6) == 3
    assert o.superEggDrop(3, 14) == 4
    for k in range(1, 5):  # every small building against the memoised min-max recurrence
        for n in range(1, 41):
            assert b.superEggDrop(k, n) == o.superEggDrop(k, n), (k, n)
    rng = random.Random(887)
    for _ in range(200):
        k, n = rng.randint(1, 5), rng.randint(1, 70)
        assert b.superEggDrop(k, n) == o.superEggDrop(k, n), (k, n)
    assert o.superEggDrop(1, 10_000) == 10_000  # one egg climbs floor by floor
    assert o.superEggDrop(2, 10_000) == 141  # 140 * 141 / 2 = 9870 < 10000 <= 141 * 142 / 2
    assert o.superEggDrop(100, 10_000) == 14  # enough eggs to bisect: 2**13 < 10001 <= 2**14
    timed_call(lambda: o.superEggDrop(100, 10_000), 1)
    timed_call(lambda: o.superEggDrop(1, 10_000), 1)


@case(1884)
def _(h):
    brute, opt = h.lc_pair(1884, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.twoEggDrop(2) == 2
    assert o.twoEggDrop(100) == 14
    for n in range(1, 121):  # every small building against the memoised min-max recurrence
        assert b.twoEggDrop(n) == o.twoEggDrop(n), n
    rng = random.Random(1884)
    for _ in range(100):
        n = rng.randint(121, 300)
        assert b.twoEggDrop(n) == o.twoEggDrop(n), n
    assert o.twoEggDrop(1000) == 45  # 44 * 45 / 2 = 990 < 1000 <= 45 * 46 / 2
    timed_call(lambda: o.twoEggDrop(1000), 1)


@case(403)
def _(h):
    brute, opt = h.lc_pair(403, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.canCross([0, 1, 3, 5, 6, 8, 12, 17]) is True
    assert o.canCross([0, 1, 2, 3, 4, 8, 9, 11]) is False
    assert o.canCross([0, 1, 2, 3, 6]) is True and o.canCross([0, 2]) is False
    rng = random.Random(403)
    tally = {True: 0, False: 0}
    for _ in range(500):
        stones = [0]
        for _ in range(rng.randint(1, 11)):
            stones.append(stones[-1] + rng.randint(1, 4))
        want = b.canCross(stones)
        assert o.canCross(stones) is want, stones
        tally[want] += 1
    assert min(tally.values()) > 30, tally  # both outcomes are exercised
    dense = list(range(2000))
    triangular = [i * (i + 1) // 2 for i in range(2000)]  # jumps 1, 2, 3, ... each time
    sparse = sorted(rng.sample(range(1, 2**31), 1999))
    assert o.canCross(dense) is True and o.canCross(triangular) is True
    assert o.canCross([0] + sparse) is False
    timed_call(lambda: o.canCross(dense), 2)
    timed_call(lambda: o.canCross(triangular), 2)
