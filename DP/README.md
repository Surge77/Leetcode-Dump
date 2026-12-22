# Dynamic Programming (1-D & General)

Define a state, write the recurrence from smaller states, then fill a table bottom-up or memoize top-down. Cue: "number of ways", "min/max cost", choices at each step with overlapping subproblems.

## Recognise it

* "Number of ways", "minimum / maximum cost", "is it possible" with choices at every step.
* The brute force recursion recomputes the same subproblems (draw the recursion tree: repeated nodes).
* House robber, climbing stairs, decode ways, coin change, longest increasing subsequence, word break, Kadane.

## Core idea

Define the **state** (what you need to know to finish from here), the **transition** (how a state is built from smaller ones), the **base case**, and the **answer**. Then memoize top-down or fill a table bottom-up; keep only the last row or two when a transition looks only one step back.

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. Bottom-up table, then two variables (House Robber)

```python
def rob(houses):
    n = len(houses)
    dp = [0] * (n + 1)  # (1)
    for i in range(1, n + 1):  # (2)
        skip = dp[i - 1]  # (3)
        take = houses[i - 1] + (dp[i - 2] if i >= 2 else 0)  # (4)
        dp[i] = max(skip, take)  # (5)
    return dp[n]  # (6)


def rob_two_vars(houses):
    prev2, prev1 = 0, 0  # (7)
    for x in houses:
        prev2, prev1 = prev1, max(prev1, prev2 + x)  # (8)
    return prev1


assert rob([2, 7, 9, 3, 1]) == 12 and rob_two_vars([2, 7, 9, 3, 1]) == 12
assert rob([5]) == 5 and rob_two_vars([]) == 0
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `dp[i]` = best total using the **first i houses** | Size n + 1 so `dp[0]` means "no houses", which is 0. |
| 2 | Fill from small to large | `dp[i]` needs `dp[i - 1]` and `dp[i - 2]`, so those must already be filled. |
| 3 | Choice 1: skip house `i` | Then the best is whatever the first `i - 1` houses give. |
| 4 | Choice 2: rob house `i` | Its neighbour is off limits, so add the best of the first `i - 2` houses. House `i` is `houses[i - 1]` because of the shift by one. |
| 5 | Take the better choice | This is the recurrence: `dp[i] = max(dp[i-1], houses[i-1] + dp[i-2])`. |
| 6 | The answer covers all n houses | |
| 7 | Keep only the last two `dp` values | `prev2 = dp[i - 2]`, `prev1 = dp[i - 1]`: the table is never looked at further back. |
| 8 | Lines 3-5 in one step | Python evaluates the right side first, so both use the **old** values. |

Trace on `[2, 7, 9, 3, 1]`:

| i | house | skip = dp[i-1] | take = house + dp[i-2] | dp[i] |
|---|---|---|---|---|
| 1 | 2 | 0 | 2 + 0 | 2 |
| 2 | 7 | 2 | 7 + 0 | 7 |
| 3 | 9 | 7 | 9 + 2 | 11 |
| 4 | 3 | 11 | 3 + 7 | 11 |
| 5 | 1 | 11 | 1 + 11 | **12** |

### B. The same recurrence two ways (Coin Change)

```python
from functools import lru_cache

INF = float("inf")


def coin_change(coins, amount):  # top-down: recursion + memo
    @lru_cache(maxsize=None)
    def best(rest):  # (1)
        if rest == 0:  # (2)
            return 0
        options = [best(rest - c) for c in coins if c <= rest]  # (3)
        return 1 + min(options) if options else INF  # (4)

    answer = best(amount)
    return -1 if answer == INF else answer  # (5)


def coin_change_table(coins, amount):  # bottom-up: the same recurrence as a loop
    dp = [0] + [INF] * amount  # (6)
    for rest in range(1, amount + 1):  # (7)
        for c in coins:
            if c <= rest:
                dp[rest] = min(dp[rest], dp[rest - c] + 1)  # (8)
    return -1 if dp[amount] == INF else dp[amount]


assert coin_change([1, 2, 5], 11) == 3 and coin_change([2], 3) == -1
assert coin_change_table([1, 2, 5], 11) == 3 and coin_change_table([2], 3) == -1
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | State: fewest coins to make `rest` | `lru_cache` remembers each answer, so every `rest` is solved once. |
| 2 | Base case | Making 0 needs no coins. |
| 3 | Try every coin as the **last** coin | After using coin `c`, the rest is a smaller version of the same problem. |
| 4 | One coin plus the best of the rest | No coin fits: impossible, `INF`. `1 + INF` stays `INF`, so impossible paths never win a `min`. |
| 5 | Translate `INF` to LeetCode's `-1` | |
| 6 | Same state as line 1, as a table | `dp[0] = 0` is line 2; everything else starts as impossible. |
| 7 | Small amounts first | `dp[rest]` reads `dp[rest - c]`, which is smaller and already final. |
| 8 | Lines 3-4 as one update per coin | |

Table for `coins = [1, 2, 5]` (each value is `1 +` the best of `rest - 1`, `rest - 2`, `rest - 5`):

| rest | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dp | 0 | 1 | 1 | 2 | 2 | 1 | 2 | 2 | 3 | 3 | 2 | **3** |

### C. Longest increasing subsequence in O(n log n)

```python
from bisect import bisect_left


def lis_length(nums):
    tails = []  # (1)
    for x in nums:
        i = bisect_left(tails, x)  # (2)
        tails[i:i + 1] = [x]  # (3)
    return len(tails)  # (4)


assert lis_length([10, 9, 2, 5, 3, 7, 101, 18]) == 4
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `tails[k]` = smallest possible last value of an increasing run of length `k + 1` | It is always sorted, which allows the binary search. |
| 2 | First tail that is `>= x` | `x` can extend every run whose tail is smaller, i.e. the runs before position `i`. |
| 3 | Append if `i == len(tails)`, else replace | A longer run is found, or a run of the same length now ends lower, leaving more room for later numbers. |
| 4 | The number of lengths reached | `tails` is not itself an increasing subsequence; only its length is the answer. |

Trace on `[10, 9, 2, 5, 3, 7, 101, 18]`: `[10]` → `[9]` → `[2]` → `[2, 5]` → `[2, 3]` → `[2, 3, 7]` → `[2, 3, 7, 101]` → `[2, 3, 7, 18]`: length **4**.

### The slots each problem fills in

| Slot | Question | Here (House Robber) |
|---|---|---|
| State | What does `dp[i]` mean, in one sentence? | best total from the first `i` houses |
| Choices | What is decided at step `i`? | rob house `i` or skip it |
| Transition | How do the choices combine smaller states? | `max(dp[i-1], houses[i-1] + dp[i-2])` |
| Base case | What is the smallest state's answer? | `dp[0] = 0` |
| Order | Which states must be filled first? | increasing `i` |
| Answer | Which entry is returned? | `dp[n]` |

Write the six answers as comments first; the code is then a direct translation.

## Pitfalls

* Write the recurrence in words before coding; most bugs are a wrong state definition.
* Base cases and n + 1 sized tables: index 0 usually means "empty prefix".
* `lru_cache` recursion on n = 10⁵ hits the recursion limit; go bottom-up.

<!-- generated:ladder -->

### Problems, easiest first (35: 4 easy, 20 medium, 11 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 70 | [Climbing Stairs](70.Climbing_Stairs.md) | Easy | dp-1d, memoization | N150 TI150 A2Z G169 | Re-check |
| 118 | [Pascal's Triangle](118.Pascals_Triangle.md) | Easy | dp-1d, combinatorics | A2Z | Re-check |
| 746 | [Min Cost Climbing Stairs](746.Min_Cost_Climbing_Stairs.md) | Easy | dp-1d | N150 LC75 | Review |
| 1137 | [N-th Tribonacci Number](1137.N-th_Tribonacci_Number.md) | Easy | dp-1d | LC75 | Review |
| 53 | [Maximum Subarray](53.Maximum_Subarray.md) | Medium | dp-1d, greedy | N150 TI150 A2Z G169 | Re-check |
| 91 | [Decode Ways](91.Decode_Ways.md) | Medium | dp-1d, dp-strings | N150 G169 | Review |
| 139 | [Word Break](139.Word_Break.md) | Medium | dp-1d, dp-strings, trie | N150 TI150 A2Z G169 | Review |
| 152 | [Maximum Product Subarray](152.Maximum_Product_Subarray.md) | Medium | dp-1d | N150 A2Z G169 | Re-check |
| 198 | [House Robber](198.House_Robber.md) | Medium | dp-1d | N150 TI150 A2Z G169 LC75 | Review |
| 213 | [House Robber II](213.House_Robber_II.md) | Medium | dp-1d | N150 A2Z | Review |
| 300 | [Longest Increasing Subsequence](300.Longest_Increasing_Subsequence.md) | Medium | dp-lis, binary-search | N150 TI150 A2Z G169 | Review |
| 309 | [Best Time to Buy and Sell Stock with Cooldown](309.Best_Time_to_Buy_and_Sell_Stock_with_Cooldown.md) | Medium | dp-2d | N150 A2Z | Review |
| 368 | [Largest Divisible Subset](368.Largest_Divisible_Subset.md) | Medium | dp-lis, sorting, math | A2Z | Review |
| 673 | [Number of Longest Increasing Subsequence](673.Number_of_Longest_Increasing_Subsequence.md) | Medium | dp-lis | A2Z | Review |
| 714 | [Best Time to Buy and Sell Stock with Transaction Fee](714.Best_Time_to_Buy_and_Sell_Stock_with_Transaction_Fee.md) | Medium | dp-2d, greedy | A2Z LC75 | Review |
| 790 | [Domino and Tromino Tiling](790.Domino_and_Tromino_Tiling.md) | Medium | dp-1d | LC75 | Review |
| 918 | [Maximum Sum Circular Subarray](918.Maximum_Sum_Circular_Subarray.md) | Medium | dp-1d | TI150 | Review |
| 931 | [Minimum Falling Path Sum](931.Minimum_Falling_Path_Sum.md) | Medium | dp-grid, dp-2d | A2Z | Review |
| 1043 | [Partition Array for Maximum Sum](1043.Partition_Array_for_Maximum_Sum.md) | Medium | dp-1d | A2Z | Review |
| 1048 | [Longest String Chain](1048.Longest_String_Chain.md) | Medium | dp-lis, hashing, strings | A2Z | Review |
| 1277 | [Count Square Submatrices with All Ones](1277.Count_Square_Submatrices_with_All_Ones.md) | Medium | dp-grid, dp-2d, matrix | A2Z | Review |
| 1696 | [Jump Game VI](1696.Jump_Game_VI.md) | Medium | dp-1d, monotonic-queue |  | Review |
| 1884 | [Egg Drop With 2 Eggs and N Floors](1884.Egg_Drop_With_2_Eggs_and_N_Floors.md) | Medium | dp-1d, math |  | Review |
| 3335 | [Total Characters in String After Transformations I](3335.Total_Characters_in_String_After_Transformations_I.md) | Medium | dp-1d, counting, simulation |  | Review |
| 44 | [Wildcard Matching](44.Wildcard_Matching.md) | Hard | dp-2d, dp-strings, greedy | A2Z | Review |
| 132 | [Palindrome Partitioning II](132.Palindrome_Partitioning_II.md) | Hard | dp-1d, dp-strings, palindromes | A2Z | Review |
| 354 | [Russian Doll Envelopes](354.Russian_Doll_Envelopes.md) | Hard | dp-lis, binary-search, sorting |  | Review |
| 403 | [Frog Jump](403.Frog_Jump.md) | Hard | dp-2d, memoization, hashing |  | Review |
| 887 | [Super Egg Drop](887.Super_Egg_Drop.md) | Hard | dp-2d, binary-search, math |  | Review |
| 1092 | [Shortest Common Supersequence](1092.Shortest_Common_Supersequence.md) | Hard | dp-2d, dp-strings | A2Z | Review |
| 1235 | [Maximum Profit in Job Scheduling](1235.Maximum_Profit_in_Job_Scheduling.md) | Hard | dp-1d, binary-search, intervals | G169 | Review |
| 1312 | [Minimum Insertion Steps to Make a String Palindrome](1312.Minimum_Insertion_Steps_to_Make_a_String_Palindrome.md) | Hard | dp-interval, dp-2d, palindromes | A2Z | Review |
| 1335 | [Minimum Difficulty of a Job Schedule](1335.Minimum_Difficulty_of_a_Job_Schedule.md) | Hard | dp-2d |  | Review |
| 1547 | [Minimum Cost to Cut a Stick](1547.Minimum_Cost_to_Cut_a_Stick.md) | Hard | dp-interval, dp-2d | A2Z | Review |
| 2272 | [Substring With Largest Variance](2272.Substring_With_Largest_Variance.md) | Hard | dp-1d |  | Review |

### Same pattern, filed elsewhere (23)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 338 | [Counting Bits](../Bit_Manipulation/338.Counting_Bits.md) | Easy | Bit Manipulation | Re-check |
| 509 | [Fibonacci Number](../Math/509.Fibonacci_Number.md) | Easy | Math | Review |
| 96 | [Unique Binary Search Trees](../Math/96.Unique_Binary_Search_Trees.md) | Medium | Math | Review |
| 334 | [Increasing Triplet Subsequence](../Greedy/334.Increasing_Triplet_Subsequence.md) | Medium | Greedy | Review |
| 718 | [Maximum Length of Repeated Subarray](../Strings/718.Maximum_Length_of_Repeated_Subarray.md) | Medium | Strings | Review |
| 935 | [Knight Dialer](../DP_Advanced/935.Knight_Dialer.md) | Medium | DP Advanced | Review |
| 1140 | [Stone Game II](../Math/1140.Stone_Game_II.md) | Medium | Math | Review |
| 10 | [Regular Expression Matching](../DP_Grid_and_Strings/10.Regular_Expression_Matching.md) | Hard | DP Grid and Strings | Review |
| 32 | [Longest Valid Parentheses](../Stack/32.Longest_Valid_Parentheses.md) | Hard | Stack | Review |
| 85 | [Maximal Rectangle](../Stack/85.Maximal_Rectangle.md) | Hard | Stack | Review |
| 123 | [Best Time to Buy and Sell Stock III](../DP_Grid_and_Strings/123.Best_Time_to_Buy_and_Sell_Stock_III.md) | Hard | DP Grid and Strings | Review |
| 140 | [Word Break II](../Backtracking/140.Word_Break_II.md) | Hard | Backtracking | Review |
| 188 | [Best Time to Buy and Sell Stock IV](../DP_Grid_and_Strings/188.Best_Time_to_Buy_and_Sell_Stock_IV.md) | Hard | DP Grid and Strings | Review |
| 329 | [Longest Increasing Path in a Matrix](../DP_Grid_and_Strings/329.Longest_Increasing_Path_in_a_Matrix.md) | Hard | DP Grid and Strings | Review |
| 552 | [Student Attendance Record II](../DP_Advanced/552.Student_Attendance_Record_II.md) | Hard | DP Advanced | Review |
| 1220 | [Count Vowels Permutation](../DP_Advanced/1220.Count_Vowels_Permutation.md) | Hard | DP Advanced | Review |
| 1406 | [Stone Game III](../Math/1406.Stone_Game_III.md) | Hard | Math | Review |
| 1411 | [Number of Ways to Paint N × 3 Grid](../DP_Advanced/1411.Number_of_Ways_to_Paint_N_3_Grid.md) | Hard | DP Advanced | Review |
| 1463 | [Cherry Pickup II](../DP_Grid_and_Strings/1463.Cherry_Pickup_II.md) | Hard | DP Grid and Strings | Review |
| 1510 | [Stone Game IV](../Math/1510.Stone_Game_IV.md) | Hard | Math | Review |
| 1857 | [Largest Color Value in a Directed Graph](../Graphs/1857.Largest_Color_Value_in_a_Directed_Graph.md) | Hard | Graphs | Review |
| 2328 | [Number of Increasing Paths in a Grid](../DP_Grid_and_Strings/2328.Number_of_Increasing_Paths_in_a_Grid.md) | Hard | DP Grid and Strings | Review |
| 2407 | [Longest Increasing Subsequence II](../Range_Queries/2407.Longest_Increasing_Subsequence_II.md) | Hard | Range Queries | Review |

<!-- /generated:ladder -->
