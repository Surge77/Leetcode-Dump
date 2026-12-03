# Range Queries: Segment & Fenwick Trees

Segment trees and Fenwick trees answer range queries and point (or range) updates in O(log n). Cue: many interleaved updates and range sum/min/max queries, counting inversions or smaller elements.

## Recognise it

* Many interleaved **updates** and **range queries** (sum, min, max, gcd) where a prefix sum would have to be rebuilt each time.
* "Count smaller elements after self", inversions, "longest increasing subsequence II": process values in order and query a structure over indices (or vice versa).
* Range updates with range queries: a segment tree with lazy propagation.

## Core idea

A **Fenwick tree** (binary indexed tree) stores partial sums so prefix sums and point updates both cost O(log n); short and fast, but only for invertible operations such as sum. A **segment tree** stores one value per segment, works for any associative operation (min, max, gcd), and supports lazy range updates.

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. Fenwick tree over ranks (Count of Smaller Numbers After Self)

```python
class Fenwick:
    def __init__(self, n):
        self.tree = [0] * (n + 1)  # (1)

    def add(self, i, delta):  # position i in 1..n
        while i < len(self.tree):  # (2)
            self.tree[i] += delta
            i += i & -i  # (3)

    def prefix(self, i):  # sum of positions 1..i
        total = 0
        while i > 0:  # (4)
            total += self.tree[i]
            i -= i & -i  # (5)
        return total


def count_smaller_after(nums):
    rank = {v: i + 1 for i, v in enumerate(sorted(set(nums)))}  # (6)
    bit = Fenwick(len(rank))
    result = [0] * len(nums)
    for i in range(len(nums) - 1, -1, -1):  # (7)
        r = rank[nums[i]]
        result[i] = bit.prefix(r - 1)  # (8)
        bit.add(r, 1)  # (9)
    return result


assert count_smaller_after([5, 2, 6, 1]) == [2, 1, 1, 0]
assert count_smaller_after([-1, -1]) == [0, 0]
assert count_smaller_after([10**9, -10**9, 0]) == [2, 0, 0]
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | One slot more than the positions; slot 0 is never used | Positions start at 1: `i & -i` is 0 for `i = 0`, so a loop starting there would never move. |
| 2 | Walk up through every slot whose block contains position `i` | `tree[j]` is the sum of the block of positions ending at `j` whose length is the lowest set bit of `j`. An update has to reach every block that contains the position. |
| 3 | Jump to the next such block | `i & -i` isolates the lowest set bit; adding it reaches the next larger block. At most log n jumps. |
| 4 | Add up blocks until nothing is left to the left | |
| 5 | Remove the lowest set bit: jump to the block just before this one | The blocks on this path tile `1..i` exactly, so no position is counted twice or missed. |
| 6 | Replace each value by its rank among the distinct values, from 1 | The tree is indexed by position, so values up to 10^9, or negative, must be squeezed into `1..m`. Ranks start at 1 because of line 1. |
| 7 | Sweep right to left | When we reach `i`, the tree holds exactly the elements to its right. |
| 8 | Count the recorded values with a smaller rank | `prefix(r - 1)` is strictly smaller. `prefix(r)` would count equal values as smaller. |
| 9 | Record this element for the ones to its left | Query first, then add. Here `r - 1` would not see the element anyway, but for a count like `<=` adding first would pair the element with itself. |

### Trace: `nums = [5, 2, 6, 1]`, ranks `1 -> 1, 2 -> 2, 5 -> 3, 6 -> 4`

| `i` | `nums[i]` | rank | `prefix(rank - 1)` | answer | `tree[1..4]` after the add |
|---|---|---|---|---|---|
| 3 | 1 | 1 | `prefix(0)` = 0 | 0 | `[1, 1, 0, 1]` |
| 2 | 6 | 4 | `prefix(3)` = `tree[3]` + `tree[2]` = 1 | 1 | `[1, 1, 0, 2]` |
| 1 | 2 | 2 | `prefix(1)` = `tree[1]` = 1 | 1 | `[1, 2, 0, 3]` |
| 0 | 5 | 3 | `prefix(2)` = `tree[2]` = 2 | 2 | `[1, 2, 1, 4]` |

Read bottom to top the answers are **[2, 1, 1, 0]**.

### B. Iterative segment tree: point update, range query (Range Sum Query - Mutable)

```python
class SegTree:
    def __init__(self, nums):
        self.n = n = len(nums)
        self.t = [0] * n + list(nums)  # (1)
        for i in range(n - 1, 0, -1):  # (2)
            self.t[i] = self.t[2 * i] + self.t[2 * i + 1]

    def update(self, i, val):  # nums[i] = val
        i += self.n  # (3)
        self.t[i] = val
        while i > 1:  # (4)
            i //= 2
            self.t[i] = self.t[2 * i] + self.t[2 * i + 1]

    def query(self, lo, hi):  # sum of nums[lo..hi], both ends included
        total, l, r = 0, lo + self.n, hi + self.n + 1  # (5)
        while l < r:  # (6)
            if l & 1:  # (7)
                total += self.t[l]
                l += 1
            if r & 1:  # (8)
                r -= 1
                total += self.t[r]
            l, r = l // 2, r // 2  # (9)
        return total


s = SegTree([1, 3, 5])
assert s.query(0, 2) == 9 and s.query(1, 2) == 8
s.update(1, 2)
assert s.query(0, 2) == 8 and s.query(1, 1) == 2
assert SegTree([5, 2, 9, 1, 7]).query(1, 3) == 12
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | The values sit in the second half: position `i` is slot `n + i` | Node `j` has children `2j` and `2j + 1`, so the first `n` slots are the inner nodes. No padding to a power of two is needed for a sum. |
| 2 | Fill the inner nodes from the last down to 1 | A child always has a larger index than its parent, so both children are ready when the parent is computed. |
| 3 | Start at the leaf of position `i` | |
| 4 | Recompute every ancestor from its two children, up to the root | Only the log n ancestors of a leaf can change. Recomputing from the children (instead of adding the difference) also works for min and max, which cannot be undone by subtraction. |
| 5 | Turn `[lo, hi]` into the half-open leaf range `[l, r)` | Half-open makes the loop test `l < r` and the two border cases below symmetric. |
| 6 | Continue while any slots remain | Each pass halves the range, so there are log n passes. |
| 7 | `l` is a right child: take it alone, then step past it | Its parent also covers `l - 1`, which is outside the range, so the parent cannot be used. |
| 8 | `r` is odd, so `r - 1` is a left child: take it alone | Its parent also covers `r`, which is outside (the range is half-open). |
| 9 | Move both ends up one level | What is left is made of whole parents, so the same two checks apply again. |

### Trace: `query(1, 2)` on `[1, 3, 5]` (`n = 3`, `t = [0, 9, 8, 1, 3, 5]`)

| step | `l` | `r` | action | `total` |
|---|---|---|---|---|
| start | 4 | 6 | positions 1..2 are leaves 4..5 | 0 |
| pass 1 | 4 | 6 | both even: nothing to take; move up | 0 |
| pass 2 | 2 | 3 | `r` odd: `r` becomes 2, take `t[2]` = 3 + 5 | 8 |
| end | 1 | 1 | `l == r`: stop | **8** |

### C. Range add, global max, nodes created on demand (My Calendar III)

```python
class Calendar:
    def __init__(self, high):
        self.high = high
        self.mx, self.add = {}, {}  # (1)

    def book(self, start, end):  # the booking is [start, end)
        self._update(1, 0, self.high, start, end - 1)  # (2)
        return self.mx[1]  # (3)

    def _update(self, node, lo, hi, left, right):  # add 1 to positions left..right
        if right < lo or hi < left:  # (4)
            return
        if left <= lo and hi <= right:  # (5)
            self.add[node] = self.add.get(node, 0) + 1
            self.mx[node] = self.mx.get(node, 0) + 1
            return
        mid = (lo + hi) // 2
        self._update(2 * node, lo, mid, left, right)  # (6)
        self._update(2 * node + 1, mid + 1, hi, left, right)
        self.mx[node] = self.add.get(node, 0) + max(  # (7)
            self.mx.get(2 * node, 0), self.mx.get(2 * node + 1, 0)
        )


c = Calendar(10**9)
assert [c.book(10, 20), c.book(50, 60), c.book(10, 40), c.book(5, 15), c.book(5, 10), c.book(25, 55)] == [1, 1, 2, 3, 3, 3]
c = Calendar(7)
assert [c.book(0, 4), c.book(2, 6), c.book(4, 8)] == [1, 2, 2]
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `mx[node]`: the largest overlap anywhere in the node's range; `add[node]`: bookings covering its whole range | Dicts, not arrays: positions go up to 10^9 and a node exists only once a booking touched it. A missing node means 0. |
| 2 | Start at the root, which covers `0..high`; `[start, end)` covers positions `start..end - 1` | Convert from half-open to closed once, here, so the recursion has one convention. |
| 3 | The root's `mx` is the answer | The busiest moment so far is the maximum over all positions: no query is needed. |
| 4 | The node's range does not touch the booking | Nothing to do: stop. |
| 5 | The node's range lies inside the booking: mark it and stop | One mark stands for the whole range, so a booking touches about log C nodes, not its length. The mark stays here and is never pushed down to the children; line 7 adds it back in. |
| 6 | Partly covered: let each half handle its part | |
| 7 | Recompute from the children, plus the marks that stay on this node | The marks on this node apply to every position below it, so they add to the best child. Writing only `max(children)` would forget the earlier bookings that covered this node whole. |

### Trace: `high = 7`, bookings `[0,4)`, `[2,6)`, `[4,8)`

| booking | positions | nodes marked (range) | `mx[2]`, `mx[3]` | returned |
|---|---|---|---|---|
| [0,4) | 0..3 | node 2 (0..3) | 1, 0 | 1 |
| [2,6) | 2..5 | node 5 (2..3), node 6 (4..5) | 2, 1 | 2 |
| [4,8) | 4..7 | node 3 (4..7) | 2, 2 | **2** |

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| What the tree is indexed by | A: line 6 | the rank of a value (Count of Smaller Numbers After Self, Reverse Pairs, Create Sorted Array); the rank of a prefix sum (Count of Range Sum); an array position (Count Number of Teams, two sweeps) |
| Sweep direction | A: line 7 | right to left for "after me"; left to right for "before me" (Reverse Pairs, Create Sorted Array) |
| The query | A: line 8 | `prefix(r - 1)` smaller; `seen - prefix(r)` larger (Create Sorted Array); two prefixes subtracted for a window (Count of Range Sum) |
| The operation | B: lines 1, 2, 4 | `+` (Range Sum Query - Mutable); `max` with 0 as the empty answer, query `[x - k, x)` then raise leaf `x` (Longest Increasing Subsequence II); `min` with `inf` |
| Range update | C | add one over a range, read the global max (My Calendar III); assign instead of add needs a tag pushed down to the children before descending (Falling Squares) |
| Not a tree | | Range Module (sorted interval lists plus `bisect`); Mysterious Function (the few distinct ANDs ending at each index) |

## Pitfalls

* Fenwick trees are 1-based inside; convert at the boundary only.
* Coordinate-compress large values (up to 10⁹) to ranks before indexing a tree by value.
* Iterative segment trees use half-open `[lo, hi)`; be consistent.

<!-- generated:ladder -->

### Problems, easiest first (11: 0 easy, 2 medium, 9 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 307 | [Range Sum Query - Mutable](307.Range_Sum_Query_Mutable.md) | Medium | segment-tree, design |  | Review |
| 1395 | [Count Number of Teams](1395.Count_Number_of_Teams.md) | Medium | fenwick-tree |  | Review |
| 315 | [Count of Smaller Numbers After Self](315.Count_of_Smaller_Numbers_After_Self.md) | Hard | fenwick-tree, merge-sort |  | Review |
| 327 | [Count of Range Sum](327.Count_of_Range_Sum.md) | Hard | fenwick-tree, prefix-sum, merge-sort |  | Review |
| 493 | [Reverse Pairs](493.Reverse_Pairs.md) | Hard | fenwick-tree, merge-sort, binary-search | A2Z | Review |
| 699 | [Falling Squares](699.Falling_Squares.md) | Hard | segment-tree, intervals |  | Review |
| 715 | [Range Module](715.Range_Module.md) | Hard | segment-tree, intervals |  | Review |
| 732 | [My Calendar III](732.My_Calendar_III.md) | Hard | segment-tree, line-sweep |  | Review |
| 1521 | [Find a Value of a Mysterious Function Closest to Target](1521.Find_a_Value_of_a_Mysterious_Function_Closest_to_Target.md) | Hard | sparse-table, bit-manipulation |  | Review |
| 1649 | [Create Sorted Array through Instructions](1649.Create_Sorted_Array_through_Instructions.md) | Hard | fenwick-tree |  | Review |
| 2407 | [Longest Increasing Subsequence II](2407.Longest_Increasing_Subsequence_II.md) | Hard | segment-tree, dp-lis |  | Review |

<!-- /generated:ladder -->
