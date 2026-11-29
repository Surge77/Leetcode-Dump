"""Max-constraint timing runs, part 2.2: one input at the upper constraints per note.

The optimized solution must finish inside the limit; VERIFY_TIMING=1 and `review.py check` enforce it.
"""
import random
from collections import deque

from harness import build_list, case, list_to_py, lc
from tests_b10 import timed_call

R = random.Random(202)


@case("169-max")
def _(h):
    n = 5 * 10**4
    nums = [7] * (n // 2 + 1) + [R.randint(-10**9, 10**9) for _ in range(n // 2 - 1)]
    R.shuffle(nums)
    S = lc(169)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.majorityElement(nums)), 2)
    assert out == [7]


@case("190-max")
def _(h):
    S = lc(190)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.reverseBits(2**31 - 2)), 2)
    assert out == [2**31 - 2]  # bits 1..30 set: a palindrome in 32 bits


@case("200-max")
def _(h):
    grid = [["1" if (r + c) % 2 == 0 else "0" for c in range(300)] for r in range(300)]
    S = lc(200)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.numIslands(grid)), 2)
    assert out == [45000]


@case("206-max")
def _(h):
    vals = [R.randint(-5000, 5000) for _ in range(5000)]
    head = build_list(vals)
    S = lc(206)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.reverseList(head)), 2)
    assert list_to_py(out[0]) == vals[::-1]


@case("210-max")
def _(h):
    n = 2000
    pairs = {(a, a - 1) for a in range(1, n)}  # chain forces the unique order 0..n-1
    while len(pairs) < 5 * 10**5:  # plus random distinct forward edges (a requires b < a)
        a = R.randrange(1, n)
        pairs.add((a, R.randrange(a)))
    prereqs = [list(p) for p in pairs]
    R.shuffle(prereqs)
    S = lc(210)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.findOrder(n, prereqs)), 3)
    assert out[0] == list(range(n))


@case("216-max")
def _(h):
    S = lc(216)["Solution"]()
    out = []
    timed_call(lambda: out.append((S.combinationSum3(9, 45), S.combinationSum3(9, 60))), 2)
    assert out == [([[1, 2, 3, 4, 5, 6, 7, 8, 9]], [])]


@case("227-max")
def _(h):
    parts, total, sign, size = [], 1, 1, 1
    while size < 3 * 10**5 - 40:
        a, b, c = R.randint(1, 99), R.randint(1, 99), R.randint(1, 9)
        parts.append(f"{' +' if sign > 0 else ' -'} {a}*{b}/{c}")
        total += sign * (a * b // c)
        size += len(parts[-1])
        sign = -sign
    s = "1" + "".join(parts)
    assert len(s) <= 3 * 10**5
    S = lc(227)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.calculate(s)), 2)
    assert out == [total]


@case("232-max")
def _(h):
    cls = lc(232)["MyQueue"]
    ops = [R.choice("pppqwe") for _ in range(100)]
    values = [R.randint(1, 9) for _ in range(100)]

    def run():
        q, model = cls(), deque()
        for op, v in zip(ops, values):
            if op == "p":
                q.push(v)
                model.append(v)
            elif op == "q" and model:
                assert q.pop() == model.popleft()
            elif op == "w" and model:
                assert q.peek() == model[0]
            else:
                assert q.empty() == (not model)

    timed_call(run, 2)


@case("238-max")
def _(h):
    n = 10**5
    nums = [R.choice((-1, 1)) for _ in range(n)]
    nums[10], nums[n - 10] = 2, 2
    total = 1
    for v in nums:
        total *= v
    S = lc(238)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.productExceptSelf(nums)), 2)
    assert out[0] == [total // v for v in nums]


@case("268-max")
def _(h):
    n = 10**4
    nums = list(range(n + 1))
    missing = R.randint(0, n)
    nums.remove(missing)
    R.shuffle(nums)
    S = lc(268)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.missingNumber(nums)), 2)
    assert out == [missing]


@case("292-max")
def _(h):
    S = lc(292)["Solution"]()
    out = []
    timed_call(lambda: out.append((S.canWinNim(2**31 - 1), S.canWinNim(2**31 - 4))), 2)
    assert out == [(True, False)]  # 2^31 - 4 is a multiple of 4


@case("309-max")
def _(h):
    prices = [R.randint(0, 1000) for _ in range(5000)]
    held, sold, rest = -prices[0], 0, 0
    for p in prices[1:]:
        held, sold, rest = max(held, rest - p), held + p, max(rest, sold)
    best = max(sold, rest)
    S = lc(309)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.maxProfit(prices)), 2)
    assert out == [best]


@case("327-max")
def _(h):
    n = 10**5
    nums = [1] * n  # distinct prefix sums 0..n; every subarray sum 1..n lies in [1, 10^5]
    S = lc(327)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.countRangeSum(nums, 1, 10**5)), 3)
    assert out == [n * (n + 1) // 2]


@case("347-max")
def _(h):
    nums = [R.randint(-10**4, 6) for _ in range(10**5 - 3000)]  # 7 is never drawn here
    nums += [7] * 3000
    R.shuffle(nums)
    S = lc(347)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.topKFrequent(nums, 1)), 2)
    assert out == [[7]]


@case("374-max")
def _(h):
    ns = lc(374)
    S, pick, calls = ns["Solution"](), 987_654_321, []

    def guess(num):
        calls.append(num)
        return 0 if num == pick else (-1 if num > pick else 1)

    ns["guess"] = guess
    out = []
    timed_call(lambda: out.append(S.guessNumber(2**31 - 1)), 2)
    assert out == [pick] and len(calls) <= 32


@case("399-max")
def _(h):
    names = [f"a{i}" for i in range(21)]
    equations = [[names[i], names[i + 1]] for i in range(20)]
    values = [2.0] * 20
    queries = [[names[0], names[20]], [names[20], names[0]]] * 10
    S = lc(399)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.calcEquation(equations, values, queries)), 2)
    assert all(abs(g - w) < 1e-6 * w for g, w in zip(out[0], [2.0**20, 2.0**-20] * 10))


@case("424-max")
def _(h):
    s = "AB" * 50000
    S = lc(424)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.characterReplacement(s, 50000)), 2)
    assert out == [10**5]


@case("452-max")
def _(h):
    n = 10**5
    points = [[-2**31 + i * 40000, -2**31 + i * 40000 + 5] for i in range(n)]  # pairwise disjoint
    R.shuffle(points)
    S = lc(452)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.findMinArrowShots(points)), 2)
    assert out == [n]


@case("502-max")
def _(h):
    n = 10**5
    profits = [R.randint(0, 10**4) for _ in range(n)]
    capital = [0] * n
    S = lc(502)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.findMaximizedCapital(n, 0, profits, capital)), 2)
    assert out == [sum(profits)]


@case("542-max")
def _(h):
    mat = [[1] * 100 for _ in range(100)]
    mat[0][0] = 0
    S = lc(542)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.updateMatrix(mat)), 2)
    assert out[0][99][99] == 198 and out[0][5][7] == 12 and out[0][0][0] == 0


@case("622-max")
def _(h):
    cls, k = lc(622)["MyCircularQueue"], 1000
    ops = [R.choice("eeedfrmz") for _ in range(3000)]
    vals = [R.randint(0, 1000) for _ in range(3000)]

    def run():
        q, model = cls(k), deque()
        for op, v in zip(ops, vals):
            if op == "e":
                ok = len(model) < k
                assert q.enQueue(v) == ok
                if ok:
                    model.append(v)
            elif op == "d":
                assert q.deQueue() == bool(model)
                if model:
                    model.popleft()
            elif op == "f":
                assert q.Front() == (model[0] if model else -1)
            elif op == "r":
                assert q.Rear() == (model[-1] if model else -1)
            elif op == "m":
                assert q.isEmpty() == (not model)
            else:
                assert q.isFull() == (len(model) == k)

    timed_call(run, 2)
