"""Checks for GFG_Classics/ (part 2: GFG06-GFG12, backtracking, greedy and array problems).

Same shape as tests_gfg_classics.py (judge examples and the note's Test Cases, brute force against the
optimized solution on random inputs, one max-size run); the `pair` helper comes from there.
"""
import random
from functools import lru_cache
from itertools import combinations

from harness import case
from tests_b10 import timed_call
from tests_gfg_classics import pair

R = random.Random(2026_12_08)


def graph(v, edges):
    """Symmetric adjacency list on v vertices."""
    adj = [[] for _ in range(v)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    return adj


def complete(v):
    return graph(v, [(a, b) for a in range(v) for b in range(a + 1, v)])


def cycle(v):
    return graph(v, [(i, (i + 1) % v) for i in range(v)])


PETERSEN = graph(10, [(i, (i + 1) % 5) for i in range(5)] + [(i, i + 5) for i in range(5)]
                 + [(5 + i, 5 + (i + 2) % 5) for i in range(5)])


@case("GFG06")
def _(h):
    b, o = pair(6)
    examples = [
        ([[1, 3, 2], [0, 3], [3, 0], [1, 2, 0]], 3, True),
        ([[1, 2], [0, 2], [0, 1]], 2, False),
        ([[1, 2], [0, 2], [0, 1]], 3, True),
        ([[]], 1, True),
        ([[], [], []], 1, True),
        ([[1, 4], [0, 2], [1, 3], [2, 4], [3, 0]], 2, False),
        ([[1, 4], [0, 2], [1, 3], [2, 4], [3, 0]], 3, True),
        ([[1, 2], [0, 2], [0, 1], []], 3, True),
        (complete(4), 3, False),
        (complete(4), 4, True),
        (cycle(6), 2, True),
        (PETERSEN, 2, False),
        (PETERSEN, 3, True),
    ]
    for adj, m, want in examples:
        assert o.graphColoring(adj, m) is want, (adj, m)
    for adj, m, want in examples[:-2]:  # the brute force is m^V: skip the 10-vertex graphs
        assert b.graphColoring(adj, m) is want, (adj, m)
    for _ in range(300):
        v, p = R.randint(1, 6), R.choice([0.2, 0.5, 0.8])
        edges = [(x, y) for x in range(v) for y in range(x + 1, v) if R.random() < p]
        adj, m = graph(v, edges), R.randint(1, v)
        if edges and R.random() < 0.3:  # a one-way entry means the same edge
            x, y = R.choice(edges)
            adj[y].remove(x)
        assert b.graphColoring(adj, m) is o.graphColoring(adj, m), (adj, m)
    assert o.graphColoring([[0]], 3) is False  # a self-loop can never be coloured
    assert b.graphColoring([[0]], 3) is False
    timed_call(lambda: o.graphColoring(complete(10), 9), 3)
    assert o.graphColoring(complete(10), 9) is False and o.graphColoring(complete(10), 10) is True
    for _ in range(20):
        dense = graph(10, [(x, y) for x in range(10) for y in range(x + 1, 10) if R.random() < 0.6])
        timed_call(lambda: o.graphColoring(dense, 3), 3)


@case("GFG07")
def _(h):
    b, o = pair(7)
    snake = [[1, 0, 0, 0], [1, 1, 1, 0], [1, 1, 1, 0], [0, 0, 1, 1]]
    examples = [
        ([[1, 0, 0, 0], [1, 1, 0, 1], [1, 1, 0, 0], [0, 1, 1, 1]], ["DDRDRR", "DRDDRR"]),
        ([[1, 0], [1, 0]], []),
        ([[0, 1], [1, 1]], []),
        ([[1, 1], [1, 1]], ["DR", "RD"]),
        (snake, ["DDRRDR", "DDRURDDR", "DRDRDR", "DRRDDR"]),
        ([[1, 0, 1], [1, 1, 1], [0, 0, 1]], ["DRRD"]),
    ]
    for maze, want in examples:
        assert o.ratInMaze(maze) == want and b.ratInMaze(maze) == want, maze
    for n, count in ((3, 12), (4, 184)):
        assert len(o.ratInMaze([[1] * n for _ in range(n)])) == count
        assert len(b.ratInMaze([[1] * n for _ in range(n)])) == count
    for _ in range(300):
        n, p = R.randint(2, 5), R.choice([0.6, 0.75, 0.9])
        maze = [[int(R.random() < p) for _ in range(n)] for _ in range(n)]
        got = o.ratInMaze(maze)
        assert got == sorted(got) == sorted(b.ratInMaze(maze)), maze  # emitted in order, no sort needed
    full, out = [[1] * 5 for _ in range(5)], []
    timed_call(lambda: out.append(o.ratInMaze(full)), 4)
    assert len(out[0]) == 8512 and out[0] == sorted(set(out[0]))


@case("GFG08")
def _(h):
    b, o = pair(8)
    examples = [
        ([3, 1, 2, 2], [50, 10, 20, 30], [3, 100]),
        ([4, 1, 1, 1], [20, 10, 40, 30], [2, 60]),
        ([2, 1, 2, 1, 1], [100, 19, 27, 25, 15], [2, 127]),
        ([1], [7], [1, 7]),
        ([1, 1, 1], [5, 9, 2], [1, 9]),
        ([1, 2, 3], [5, 9, 2], [3, 16]),
        ([2, 2, 1], [1, 1, 100], [2, 101]),
    ]
    for dl, pr, want in examples:
        assert o.jobSequencing(dl, pr) == b.jobSequencing(dl, pr) == want, (dl, pr)
    for _ in range(250):
        n = R.randint(1, 9)
        dl, pr = [R.randint(1, n) for _ in range(n)], [R.randint(1, 20) for _ in range(n)]
        assert b.jobSequencing(dl, pr) == o.jobSequencing(dl, pr), (dl, pr)
    n = 100_000
    dl, pr = [R.randint(1, n) for _ in range(n)], [R.randint(1, 500) for _ in range(n)]
    timed_call(lambda: o.jobSequencing(dl, pr), 3)
    tight = [n] * n  # every job wants the last slot or earlier: all n fit
    out = []
    timed_call(lambda: out.append(o.jobSequencing(tight, pr)), 3)
    assert out in ([], [[n, sum(pr)]])  # empty when tests_middle.py leaves this input out
    assert o.jobSequencing([1] * n, pr) == [1, max(pr)]


@case("GFG09")
def _(h):
    b, o = pair(9)
    examples = [
        ([60, 100, 120], [10, 20, 30], 50, 240.0),
        ([500], [30], 10, 166.666667),
        ([10, 20], [1, 2], 100, 30.0),
        ([15, 2], [10, 1], 1, 2.0),
        ([5, 7], [2, 3], 5, 12.0),
        ([4, 9], [4, 3], 5, 11.0),
        ([2, 4, 6], [1, 2, 3], 4, 8.0),
    ]
    for val, wt, cap, want in examples:
        assert abs(o.fractionalKnapsack(val, wt, cap) - want) < 1e-6, (val, wt, cap)
        assert abs(b.fractionalKnapsack(val, wt, cap) - want) < 1e-6, (val, wt, cap)
    for _ in range(300):
        n = R.randint(1, 8)
        val, wt, cap = ([R.randint(1, 30) for _ in range(n)], [R.randint(1, 12) for _ in range(n)], R.randint(1, 60))
        assert abs(b.fractionalKnapsack(val, wt, cap) - o.fractionalKnapsack(val, wt, cap)) < 2e-6, (val, wt, cap)
    n = 100_000
    val, wt = [R.randint(1, 10_000) for _ in range(n)], [R.randint(1, 10_000) for _ in range(n)]
    timed_call(lambda: o.fractionalKnapsack(val, wt, 10**9), 2)
    assert o.fractionalKnapsack(val, wt, 10**9) == sum(val)  # capacity above the total weight: take everything
    timed_call(lambda: o.fractionalKnapsack(val, wt, 10**7), 2)


def random_party(n):
    """n x n knows-matrix with a 1 diagonal; half of the time a celebrity is planted."""
    mat = [[1 if i == j else R.randint(0, 1) for j in range(n)] for i in range(n)]
    if R.random() < 0.5:
        c = R.randrange(n)
        for i in range(n):
            mat[c][i] = 1 if i == c else 0
            mat[i][c] = 1
    return mat


@case("GFG10")
def _(h):
    b, o = pair(10)
    examples = [
        ([[1, 1, 0], [0, 1, 0], [0, 1, 1]], 1),
        ([[1, 1], [1, 1]], -1),
        ([[1]], 0),
        ([[1, 0, 0], [1, 1, 0], [1, 0, 1]], 0),
        ([[1, 0, 1], [1, 1, 1], [0, 0, 1]], 2),
        ([[1, 0, 0], [0, 1, 0], [0, 0, 1]], -1),
        ([[1, 1, 0], [1, 1, 0], [1, 1, 1]], -1),
    ]
    for mat, want in examples:
        assert o.celebrity(mat) == b.celebrity(mat) == want, mat
    for _ in range(300):
        mat = random_party(R.randint(1, 7))
        assert b.celebrity(mat) == o.celebrity(mat), mat
    n = 1000
    mat = random_party(n)
    for i in range(n):  # plant a celebrity for sure
        mat[617][i] = 1 if i == 617 else 0
        mat[i][617] = 1
    timed_call(lambda: o.celebrity(mat), 1)
    assert o.celebrity(mat) == 617
    mat[617][3] = 1  # now 617 knows someone: nobody qualifies
    assert o.celebrity(mat) == -1


@case("GFG11")
def _(h):
    b, o = pair(11)
    examples = [
        ([4, 2, 2, 6, 4], 6, 4),
        ([5, 6, 7, 8, 9], 5, 2),
        ([1, 1, 1, 1], 0, 4),
        ([1, 2, 3], 7, 0),
        ([5], 5, 1),
        ([0, 0, 0], 0, 6),
        ([1, 2, 3], 0, 1),
    ]
    for arr, k, want in examples:
        assert o.subarrayXor(arr, k) == b.subarrayXor(arr, k) == want, (arr, k)
    for _ in range(300):
        arr, k = [R.randint(0, 15) for _ in range(R.randint(1, 12))], R.randint(0, 15)
        assert b.subarrayXor(arr, k) == o.subarrayXor(arr, k), (arr, k)
    mid = [R.randint(0, 100_000) for _ in range(2000)]
    assert b.subarrayXor(mid, 123) == o.subarrayXor(mid, 123)
    big = [R.randint(0, 100_000) for _ in range(100_000)]
    timed_call(lambda: o.subarrayXor(big, R.randint(0, 100_000)), 1)


def cheapest_text(f):
    """The fewest bits for these frequencies, over every order of joining the trees (no greedy choice)."""
    @lru_cache(None)
    def best(weights):
        if len(weights) == 1:
            return 0
        out = []
        for i, j in combinations(range(len(weights)), 2):
            rest = [w for k, w in enumerate(weights) if k not in (i, j)]
            joined = weights[i] + weights[j]
            out.append(joined + best(tuple(sorted([*rest, joined]))))
        return min(out)
    return best(tuple(sorted(f)))


@case("GFG12")
def _(h):
    b, o = pair(12)
    examples = [
        ("abcdef", [5, 9, 12, 13, 16, 45], ["0", "100", "101", "1100", "1101", "111"]),
        ("z", [7], ["0"]),
        ("ab", [3, 1], ["0", "1"]),
        ("abcd", [1, 1, 1, 1], ["00", "01", "10", "11"]),
        ("abcd", [1, 1, 2, 4], ["000", "001", "01", "1"]),
    ]
    for s, f, want in examples:
        assert o.huffmanCodes(s, f) == b.huffmanCodes(s, f) == want, (s, f)
    for _ in range(300):
        f = [R.randint(1, R.choice((3, 20))) for _ in range(R.randint(1, 26))]
        s = "".join(R.sample("abcdefghijklmnopqrstuvwxyz", len(f)))
        codes = o.huffmanCodes(s, f)
        assert codes == b.huffmanCodes(s, f), (s, f)
        assert codes == sorted(codes) and len(codes) == len(f)  # the leaves from left to right
        assert not any(y.startswith(x) for x, y in zip(codes, codes[1:])), codes  # sorted, so neighbors are enough
    for _ in range(60):  # optimal: the longest code belongs to the rarest character, and no order of joining is better
        f = [R.randint(1, 9) for _ in range(R.randint(2, 6))]
        lengths = sorted(map(len, o.huffmanCodes("abcdef"[:len(f)], f)), reverse=True)
        assert sum(n * w for n, w in zip(lengths, sorted(f))) == cheapest_text(tuple(f)), f
    timed_call(lambda: o.huffmanCodes("abcdefghijklmnopqrstuvwxyz", [2**i for i in range(26)]), 1)
