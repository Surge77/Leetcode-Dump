# Prefix Sum & Difference Arrays

Precompute running totals so any range sum is one subtraction; difference arrays do the reverse for range updates. Cue: many range-sum queries, "subarray sum equals k" (prefix sum + hash map).

## Recognise it

* Many "sum of range [l, r]" queries on a static array (or a 2-D grid).
* "Number of subarrays with sum k / divisible by k": prefix sums + a hash map of counts.
* Many range *updates* followed by reads: a **difference array**.

## Core idea

`prefix[i]` = sum of the first i elements, so `sum(l..r) = prefix[r + 1] - prefix[l]`. A subarray with sum k ends at i when some earlier prefix equals `prefix[i] - k`. A difference array records `+v at l, -v at r + 1` and recovers values with one prefix pass.

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. Range sums

```python
def build_prefix(nums):
    prefix = [0] * (len(nums) + 1)  # (1)
    for i, x in enumerate(nums):
        prefix[i + 1] = prefix[i] + x  # (2)
    return prefix


def range_sum(prefix, l, r):  # sum of nums[l..r], both ends included
    return prefix[r + 1] - prefix[l]  # (3)


p = build_prefix([3, 1, 4, 1, 5])
assert p == [0, 3, 4, 8, 9, 14]
assert range_sum(p, 1, 3) == 6 and range_sum(p, 0, 4) == 14
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | One extra slot, `prefix[0] = 0` | `prefix[i]` = sum of the first `i` elements; the empty prefix makes ranges that start at 0 need no special case. |
| 2 | Each prefix extends the previous one | Shifted by one: `prefix[i + 1]` includes `nums[i]`. |
| 3 | Range sum = two prefixes subtracted | Sum of the first `r + 1` minus sum of the first `l` leaves exactly `nums[l..r]`. O(1) per query. |

### B. Count subarrays with sum k (prefix sum + hash map)

```python
from collections import defaultdict


def subarrays_with_sum(nums, k):
    seen, run, total = defaultdict(int), 0, 0  # (1)
    seen[0] = 1  # (2)
    for x in nums:  # (3)
        run += x  # (4)
        total += seen[run - k]  # (5)
        seen[run] += 1  # (6)
    return total


assert subarrays_with_sum([1, 1, 1], 2) == 2
assert subarrays_with_sum([1, -1, 0], 0) == 3
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `seen[p]` = how many earlier prefixes summed to `p` | `run` is the prefix sum so far, `total` the answer. |
| 2 | The empty prefix exists | Without it, subarrays that start at index 0 are never counted. |
| 3 | `x` is the right end of the subarray | Count, for each right end, how many left ends work. |
| 4 | Prefix sum up to and including `x` | |
| 5 | **The key line** | A subarray ending here sums to `k` exactly when an earlier prefix equals `run - k` (because `run - earlier = k`). Each such prefix is one subarray. |
| 6 | Store this prefix **after** counting | Storing first would let the prefix pair with itself: an empty subarray when `k = 0`. |

Trace, `k = 2` on `[1, 1, 1]`:

| x | run | look up `run - k` | found | total | seen after |
|---|---|---|---|---|---|
| (start) | 0 | | | 0 | {0:1} |
| 1 | 1 | -1 | 0 | 0 | {0:1, 1:1} |
| 1 | 2 | 0 | 1 | 1 | {0:1, 1:1, 2:1} |
| 1 | 3 | 1 | 1 | **2** | {0:1, 1:1, 2:1, 3:1} |

### C. Many range updates (difference array)

```python
from itertools import accumulate


def apply_range_adds(n, updates):  # (l, r, v): add v to every index in [l, r]
    diff = [0] * (n + 1)  # (1)
    for l, r, v in updates:
        diff[l] += v  # (2)
        diff[r + 1] -= v  # (3)
    return list(accumulate(diff))[:n]  # (4)


assert apply_range_adds(5, [(1, 3, 2), (2, 4, 1)]) == [0, 2, 3, 3, 1]
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | n + 1 slots | So `r + 1` is a valid index even when `r = n - 1`. |
| 2 | "From `l` on, everything is `v` higher" | One write instead of `r - l + 1`. |
| 3 | "From `r + 1` on, undo it" | The increase stops after `r`. |
| 4 | A running sum turns the markers into values | Each position adds up every start before it minus every stop before it. The extra slot is dropped. |

Trace: after both updates `diff = [0, 2, 1, 0, -2, -1]`; running sums `[0, 2, 3, 3, 1, 0]`; first 5 → **[0, 2, 3, 3, 1]**.

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| What runs | B: line 4 | the sum; the count of odd numbers (Nice Subarrays); `+1 / -1` balance (Contiguous Array); `run % k` (Subarray Sums Divisible by K) |
| What to look up | B: line 5 | `run - k`; the same remainder `run % k`; the same balance |
| What the map stores | B: lines 1, 6 | a **count** to count subarrays; the **first index** to find the longest one (store only if absent, length = `i - first[...]`) |

## Pitfalls

* Forgetting `seen[0] = 1` misses subarrays that start at index 0.
* Use n + 1 slots so `prefix[0] = 0`; off-by-one errors live here.
* Modulo with negatives: Python's `%` is already non-negative; in Java add `k` and take `% k` again.

<!-- generated:ladder -->

### Problems, easiest first (13: 3 easy, 9 medium, 1 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 724 | [Find Pivot Index](724.Find_Pivot_Index.md) | Easy | prefix-sum | LC75 | Review |
| 1732 | [Find the Highest Altitude](1732.Find_the_Highest_Altitude.md) | Easy | prefix-sum | LC75 | Review |
| 2894 | [Divisible and Non-divisible Sums Difference](2894.Divisible_and_Non-divisible_Sums_Difference.md) | Easy | math, prefix-sum |  | Re-check |
| 238 | [Product of Array Except Self](238.Product_of_Array_Except_Self.md) | Medium | prefix-sum, arrays | N150 TI150 G169 LC75 | Re-check |
| 304 | [Range Sum Query 2D - Immutable](304.Range_Sum_Query_2D_Immutable.md) | Medium | prefix-sum, matrix, design |  | Review |
| 523 | [Continuous Subarray Sum](523.Continuous_Subarray_Sum.md) | Medium | prefix-sum, hashing, modular-arithmetic |  | Review |
| 525 | [Contiguous Array](525.Contiguous_Array.md) | Medium | prefix-sum, hashing | G169 | Review |
| 528 | [Random Pick with Weight](528.Random_Pick_with_Weight.md) | Medium | prefix-sum, binary-search, randomized, design | G169 | Review |
| 560 | [Subarray Sum Equals K](560.Subarray_Sum_Equals_K.md) | Medium | prefix-sum, hashing | A2Z G169 | Review |
| 974 | [Subarray Sums Divisible by K](974.Subarray_Sums_Divisible_by_K.md) | Medium | prefix-sum, hashing, modular-arithmetic |  | Review |
| 1094 | [Car Pooling](1094.Car_Pooling.md) | Medium | difference-array, prefix-sum, line-sweep |  | Review |
| 2381 | [Shifting Letters II](2381.Shifting_Letters_II.md) | Medium | difference-array, prefix-sum, strings |  | Review |
| 1074 | [Number of Submatrices That Sum to Target](1074.Number_of_Submatrices_That_Sum_to_Target.md) | Hard | prefix-sum, hashing, matrix |  | Review |

### Same pattern, filed elsewhere (11)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 134 | [Gas Station](../Greedy/134.Gas_Station.md) | Medium | Greedy | Review |
| 209 | [Minimum Size Subarray Sum](../Sliding_Window/209.Minimum_Size_Subarray_Sum.md) | Medium | Sliding Window | Re-check |
| 437 | [Path Sum III](../Trees/437.Path_Sum_III.md) | Medium | Trees | Review |
| 930 | [Binary Subarrays With Sum](../Sliding_Window/930.Binary_Subarrays_With_Sum.md) | Medium | Sliding Window | Review |
| 1155 | [Number of Dice Rolls With Target Sum](../DP_Knapsack/1155.Number_of_Dice_Rolls_With_Target_Sum.md) | Medium | DP Knapsack | Review |
| 1248 | [Count Number of Nice Subarrays](../Sliding_Window/1248.Count_Number_of_Nice_Subarrays.md) | Medium | Sliding Window | Review |
| 1423 | [Maximum Points You Can Obtain from Cards](../Sliding_Window/1423.Maximum_Points_You_Can_Obtain_from_Cards.md) | Medium | Sliding Window | Review |
| 42 | [Trapping Rain Water](../Stack/42.Trapping_Rain_Water.md) | Hard | Stack | Review |
| 327 | [Count of Range Sum](../Range_Queries/327.Count_of_Range_Sum.md) | Hard | Range Queries | Review |
| 862 | [Shortest Subarray with Sum at Least K](../Sliding_Window/862.Shortest_Subarray_with_Sum_at_Least_K.md) | Hard | Sliding Window | Review |
| 2846 | [Minimum Edge Weight Equilibrium Queries in a Tree](../Trees/2846.Minimum_Edge_Weight_Equilibrium_Queries_in_a_Tree.md) | Hard | Trees | Review |

<!-- /generated:ladder -->
