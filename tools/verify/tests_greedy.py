"""Checks for the notes in Greedy/ added with tools/new_note.py."""
import random

from harness import case
from tests_b10 import timed_call


@case(871)
def _(h):
    brute, opt = h.lc_pair(871, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.minRefuelStops(1, 1, []) == 0
    assert o.minRefuelStops(100, 1, [[10, 100]]) == -1
    assert o.minRefuelStops(100, 10, [[10, 60], [20, 30], [30, 30], [60, 40]]) == 2
    rng = random.Random(871)
    tally = {-1: 0, 0: 0}
    for _ in range(500):
        target = rng.randint(2, 40)
        positions = sorted(rng.sample(range(1, target), rng.randint(0, min(9, target - 1))))
        stations = [[p, rng.randint(1, 15)] for p in positions]
        start = rng.randint(1, 15)
        want = b.minRefuelStops(target, start, stations)
        assert o.minRefuelStops(target, start, stations) == want, (target, start, stations)
        tally[-1 if want == -1 else 0] += 1
    assert min(tally.values()) > 30, tally  # both reachable and unreachable cases
    # 500 evenly spaced stations that each add exactly one gap of fuel: every one but the last is needed
    gap = 2_000_000
    even = [[gap * (i + 1), gap] for i in range(499)]
    assert o.minRefuelStops(10**9, gap, even) == 499
    positions = sorted(rng.sample(range(1, 10**9), 500))
    spread = [[p, rng.randint(1, 10**9 - 1)] for p in positions]
    timed_call(lambda: o.minRefuelStops(10**9, 10**6, spread), 1)
    timed_call(lambda: o.minRefuelStops(10**9, gap, even), 1)


@case(1642)
def _(h):
    brute, opt = h.lc_pair(1642, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.furthestBuilding([4, 2, 7, 6, 9, 14, 12], 5, 1) == 4
    assert o.furthestBuilding([4, 12, 2, 7, 3, 18, 20, 3, 19], 10, 2) == 7
    assert o.furthestBuilding([14, 3, 19, 3], 17, 0) == 3
    rng = random.Random(1642)
    for _ in range(500):
        heights = [rng.randint(1, 12) for _ in range(rng.randint(1, 11))]
        bricks, ladders = rng.randint(0, 15), rng.randint(0, 3)
        want = b.furthestBuilding(heights, bricks, ladders)
        assert o.furthestBuilding(heights, bricks, ladders) == want, (heights, bricks, ladders)
    stairs = list(range(1, 100_001))  # every step is a climb of 1
    assert o.furthestBuilding(stairs, 10**9, 500) == 99_999
    assert o.furthestBuilding(stairs, 99_000, 1_000) == 99_999
    assert o.furthestBuilding(stairs, 98_000, 1_000) == 99_000  # bricks + ladders cover that many climbs of 1
    big = [rng.randint(1, 10**6) for _ in range(100_000)]
    timed_call(lambda: o.furthestBuilding(big, 10**9, 2_000), 2)
    timed_call(lambda: o.furthestBuilding(stairs, 10**9, 500), 2)
