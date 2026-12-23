"""Checks for the notes in Design/ added with tools/new_note.py."""
import random
from collections import Counter

from harness import case
from tests_b10 import timed_call

R = random.Random(381)


def drive(coll, model, ops, values):
    """Apply `ops` random calls to `coll` and to the Counter `model`; every answer must match the model."""
    for _ in range(ops):
        roll = R.random()
        v = R.choice(values)
        if roll < 0.45:
            assert coll.insert(v) == (model[v] == 0), v
            model[v] += 1
        elif roll < 0.8:
            expected = model[v] > 0
            assert coll.remove(v) == expected, v
            if expected:
                model[v] -= 1
        elif sum(model.values()):
            assert model[coll.getRandom()] > 0  # only a stored value may come back


def assert_weighted(coll, model, draws=6_000):
    """getRandom frequencies follow the multiplicities (within 5 standard deviations)."""
    total = sum(model.values())
    seen = Counter(coll.getRandom() for _ in range(draws))
    assert set(seen) <= {v for v, c in model.items() if c}, seen
    for v, c in model.items():
        p = c / total
        assert abs(seen[v] - draws * p) <= 5 * (draws * p * (1 - p)) ** 0.5 + 1, (v, seen[v], draws * p)


@case(381)
def _(h):
    random.seed(381)  # the notes draw from the global `random`
    brute_ns, opt_ns = h.lc_pair(381, "RandomizedCollection")
    for ns in (brute_ns, opt_ns):
        c = ns["RandomizedCollection"]()
        assert (c.insert(1), c.insert(1), c.insert(2)) == (True, False, True)
        assert c.getRandom() in (1, 2)
        assert c.remove(1) is True
        assert c.getRandom() in (1, 2)
        assert c.remove(3) is False and c.remove(2) is True and c.remove(1) is True and c.remove(1) is False
        assert c.insert(-2**31) is True and c.insert(2**31 - 1) is True and c.remove(-2**31) is True
        assert c.getRandom() == 2**31 - 1
    for _ in range(300):
        for ns in (brute_ns, opt_ns):
            coll, model = ns["RandomizedCollection"](), Counter()
            drive(coll, model, R.randint(1, 80), [R.randint(-2, 3) for _ in range(4)])
    for ns in (brute_ns, opt_ns):  # frequencies: [1, 1, 2, 3, 3, 3]
        coll, model = ns["RandomizedCollection"](), Counter()
        for v in (1, 1, 2, 3, 3, 3):
            coll.insert(v)
            model[v] += 1
        assert_weighted(coll, model)
        coll.remove(3)
        model[3] -= 1
        assert_weighted(coll, model)
    for ns in (brute_ns, opt_ns):  # removals keep the weights right (the swap-with-last repairs the index sets)
        coll, model = ns["RandomizedCollection"](), Counter()
        for v in [5, 6, 5, 7, 6, 5, 8, 5]:
            coll.insert(v)
            model[v] += 1
        for v in (5, 6, 5):
            assert coll.remove(v) is True
            model[v] -= 1
        assert_weighted(coll, model)
    opt = opt_ns["RandomizedCollection"]()
    pool = [R.randint(-2**31, 2**31 - 1) for _ in range(1_000)]
    model = Counter()
    timed_call(lambda: drive(opt, model, 200_000, pool), 4)
    same = opt_ns["RandomizedCollection"]()  # 100,000 copies of one value, then all removed
    timed_call(lambda: [same.insert(9) for _ in range(100_000)], 2)
    timed_call(lambda: [same.remove(9) for _ in range(100_000)], 2)
    assert same.remove(9) is False and same.insert(9) is True
    c = opt_ns["RandomizedCollection"]()  # a value's emptied index set is dropped, so space stays O(n)
    for v in range(1000):
        c.insert(v)
        c.remove(v)
    c.insert(7)
    assert c.pos == {7: {0}}, len(c.pos)


@case(706)
def _(h):
    brute_ns, opt_ns = h.lc_pair(706, "MyHashMap")
    rng = random.Random(706)
    for _ in range(300):
        maps, model = (brute_ns["MyHashMap"](), opt_ns["MyHashMap"]()), {}
        keys = [rng.choice((rng.randint(0, 8), 17 * rng.randint(0, 8), rng.randint(0, 10**6))) for _ in range(12)]
        for _ in range(rng.randint(1, 60)):
            op, key, value = rng.choice("pppgr"), rng.choice(keys), rng.randint(0, 9)
            if op == "p":
                model[key] = value
                assert [m.put(key, value) for m in maps] == [None, None]
            elif op == "r":
                model.pop(key, None)
                assert [m.remove(key) for m in maps] == [None, None]
            assert [m.get(key) for m in maps] == [model.get(key, -1)] * 2, (op, key)
        assert maps[1].size == len(model)

    def fill(keys):
        m = opt_ns["MyHashMap"]()
        for key in keys:
            m.put(key, key + 1)
        assert all(m.get(key) == key + 1 for key in keys)
        assert len(keys) == m.size <= len(m.buckets)  # it grew
        return max(map(len, m.buckets))  # the longest search

    assert fill(rng.sample(range(10**6 + 1), 5_000)) <= 12
    assert fill(range(5_000)) == 1
    assert fill(range(0, 10**6, 1_024)) <= 12  # an even number of buckets would put many of these into one
    timed_call(lambda: fill(rng.sample(range(10**6 + 1), 5_000)), 1)  # 10^4 calls: 5,000 put and 5,000 get

    def one_bucket():  # the worst case: 869 keys that all land in one of the 1,151 buckets
        m = opt_ns["MyHashMap"]()
        for i in range(869):
            m.put(1_151 * i, i)
        assert max(map(len, m.buckets)) == 869
        assert all(m.get(1_151 * 868) == 868 for _ in range(9_131))
    timed_call(one_bucket, 5)
