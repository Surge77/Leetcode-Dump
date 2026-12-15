"""Bigger inputs shaped like a note's example, for the brute force vs optimized chart (race_run.py).

`scaled(args, n, rng, mode)` returns the example's arguments with every list and string grown to length n
(a grid to about n cells, a lone integer such as `n` itself set to n). An integer named `k` that is at most the
example's size grows in proportion (a window, a budget of flips, the k in k-th: it counts elements); other
integers such as `target` stay as they are. Two modes:
* shaped: fresh random values that keep what the example shows: sorted order, distinct values, a permutation
  of 0..n-1 or 1..n, the value range, the alphabet, the word list, the row width of a grid or of pairs;
* tiled: the example repeated, which keeps whatever pattern a random input would break (one answer per copy).
Neither knows the problem's constraints, so race_run.py keeps a size only where both solutions agree on it.
"""
import math

MODES = ("shaped", "tiled")


def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def is_sorted(values):
    return all(a <= b for a, b in zip(values, values[1:]))


def ints(example, n, rng):
    lo, hi = min(example), max(example)
    distinct = len(set(example)) == len(example)
    start = next((s for s in (0, 1) if sorted(example) == list(range(s, s + len(example)))), None)
    if start is not None:  # a permutation
        out = list(range(start, start + n))
        rng.shuffle(out)
    elif distinct:
        out = rng.sample(range(lo, lo + max(hi - lo + 1, 3 * n)), n)
    else:
        out = [rng.randint(lo, hi) for _ in range(n)]
    if is_sorted(example):
        out.sort()
    elif is_sorted(example[::-1]):
        out.sort(reverse=True)
    return out


def rows(example, n, rng):
    """A list of equal-width rows: a grid grows both ways, pairs and triples (intervals, edges) grow in number."""
    width = len(example[0])
    pool = [v for row in example for v in row]
    if width <= 3 and len(example) != width:  # records such as [start, end]
        columns = list(zip(*example))
        out = [[rng.choice(col) if not all(map(is_int, col)) else rng.randint(min(col), max(col)) for col in columns]
               for _ in range(n)]
        if all(is_int(r[0]) and is_int(r[-1]) and r[0] <= r[-1] for r in example):
            out = [sorted(r) if len(r) == 2 else r for r in out]  # keep start <= end
        if is_sorted(example):
            out.sort()
        return out
    side = max(2, round(math.sqrt(n)))
    return [[rng.choice(pool) for _ in range(side)] for _ in range(side)]


def grow(value, n, rng):
    """`value` at size n, or None when it is not a list or string this module can grow."""
    if isinstance(value, str):
        return "".join(rng.choice(sorted(set(value))) for _ in range(n)) if len(value) >= 2 else None
    if not isinstance(value, list) or len(value) < 2:
        return None
    if all(map(is_int, value)):
        return ints(value, n, rng)
    if all(isinstance(v, bool) for v in value) or all(isinstance(v, str) for v in value):
        return [rng.choice(value) for _ in range(n)]  # flags, characters, words
    if (all(isinstance(r, list) and r for r in value) and len({len(r) for r in value}) == 1
            and all(isinstance(v, (int, str)) and not isinstance(v, bool) for r in value for v in r)):
        return rows(value, n, rng)
    return None


def tile(value, n):
    if isinstance(value, str) and len(value) >= 2:
        return (value * (n // len(value) + 1))[:n]
    if isinstance(value, list) and len(value) >= 2 and not any(isinstance(v, list) for v in value):
        return (value * (n // len(value) + 1))[:n]
    return None


def scaled(args, n, rng, mode="shaped"):
    """The example's arguments grown to size n, or None when nothing in them can grow."""
    out, grew = {}, False
    for name, value in args.items():
        big = grow(value, n, rng) if mode == "shaped" else tile(value, n)
        grew |= big is not None
        out[name] = value if big is None else big
    base = size_of(args)
    k = args.get("k")
    if grew and is_int(k) and base and 0 < k <= base:
        out["k"] = max(1, round(k * size_of(out) / base))
    if not grew:
        lone = [name for name, value in args.items() if is_int(value) and value >= 0]
        if mode != "shaped" or len(lone) != 1 or len(args) != 1:
            return None
        out[lone[0]] = n  # climbStairs(n), fib(n): the number is the size
    return out


def size_of(args):
    """The size the chart plots: the longest list or string, a grid's cell count, or a lone integer."""
    sizes = []
    for value in args.values():
        if isinstance(value, list) and value and all(isinstance(r, list) for r in value):
            sizes.append(sum(len(r) for r in value) if len(value[0]) > 3 or len(value) == len(value[0]) else len(value))
        elif isinstance(value, (list, str)):
            sizes.append(len(value))
    if sizes:
        return max(sizes)
    lone = [v for v in args.values() if is_int(v)]
    return lone[0] if len(lone) == 1 else None
