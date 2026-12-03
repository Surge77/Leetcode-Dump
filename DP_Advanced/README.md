# DP: Interval, Bitmask, Digit, Tree & Matrix Power

DP over intervals (burst balloons), bitmasks (visit all nodes), digits (count numbers ≤ N), trees (rerooting) and matrix powers (linear recurrences with huge n). Cue: n ≤ 20 for bitmasks, "count integers in [L, R]".

## Recognise it

* **Interval DP**: the answer for `[i, j]` combines answers for smaller intervals: burst balloons, minimum cost to cut a stick, palindrome partitioning. n ≤ ~500.
* **Bitmask DP**: "visit every node once" or assign tasks to people with n ≤ ~20; the state is a subset.
* **Digit DP**: "count numbers in [L, R] whose digits satisfy …".
* **Tree DP / rerooting**: an answer for every node as the root (sum of distances), or choose / skip nodes (cameras, house robber III).
* **Matrix exponentiation**: a linear recurrence with n up to 10¹⁸.

## Core idea

Same recipe as all DP (state, transition, base, answer); only the state's shape changes. Interval DP loops over lengths, bitmask DP over masks, digit DP over positions with a "tight" flag, tree DP over children in post-order.

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. 1-D DP plus "what did I pick last" (Ninja's Training)

This shape covers most Infosys Q3 problems: plain 1-D DP, plus one extra thing the rule needs to remember.

```python
def ninja_training(points):  # points[day][task]; never the same task two days in a row
    k = len(points[0])
    best = list(points[0])  # (1)
    for day in range(1, len(points)):  # (2)
        new = [0] * k  # (3)
        for task in range(k):
            new[task] = points[day][task] + max(best[t] for t in range(k) if t != task)  # (4)
        best = new  # (5)
    return max(best)  # (6)


assert ninja_training([[1, 2, 5], [3, 1, 1], [3, 3, 3]]) == 11
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `best[t]` = most points up to today **if today's task is t** | The rule is about the previous task, so the state must remember it. Day 0: just that task's points. |
| 2 | One day at a time | Each day only needs the day before. |
| 3 | A fresh row for today | Writing into `best` directly would mix today's values with yesterday's. |
| 4 | Do `task` today, after the best **different** task yesterday | The `t != task` filter is exactly the rule. |
| 5 | Today becomes "yesterday" | Only two rows are ever kept. |
| 6 | Any task may be the last | |

Trace: day 0 `[1, 2, 5]` → day 1 `[3 + 5, 1 + 5, 1 + 2] = [8, 6, 3]` → day 2 `[3 + 6, 3 + 8, 3 + 8] = [9, 11, 11]`: **11**.

### B. 1-D DP plus a run length (no three 0s in a row)

```python
def count_no_three_zeros(n):  # binary strings of length n without "000"
    MOD = 10**9 + 7
    ways = [1, 0, 0]  # (1)
    for _ in range(n):  # (2)
        ways = [sum(ways) % MOD, ways[0], ways[1]]  # (3)
    return sum(ways) % MOD  # (4)


assert count_no_three_zeros(1) == 2 and count_no_three_zeros(3) == 7
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `ways[r]` = strings ending in exactly `r` zeros, `r` = 0, 1, 2 | A rule about runs needs the current run length in the state. Start: the empty string, which ends in 0 zeros. |
| 2 | Add one character per step | |
| 3 | The transition | Adding "1" to any string resets the run: `sum(ways)`. Adding "0" moves run 0 to 1 and run 1 to 2. Nothing moves to run 3, and that is how the rule is enforced. |
| 4 | All allowed endings count | Reduce mod 10⁹ + 7 after every step, not just at the end. |

Trace: `[1, 0, 0]` → `[1, 1, 0]` → `[2, 1, 1]` → `[4, 2, 1]`: n = 3 gives **7** (all 8 strings except "000").

### C. Bitmask DP: which items are used so far

```python
from functools import lru_cache


def shortest_superpath(dist):  # visit every node once, start anywhere
    n = len(dist)

    @lru_cache(maxsize=None)
    def best(mask, last):  # (1)
        if mask == (1 << n) - 1:  # (2)
            return 0
        return min(dist[last][j] + best(mask | 1 << j, j) for j in range(n) if not mask >> j & 1)  # (3)

    return min(best(1 << i, i) for i in range(n))  # (4)


assert shortest_superpath([[0, 1, 9], [1, 0, 1], [9, 1, 0]]) == 2
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | State: the set of visited nodes, and where we are now | Bit `j` of `mask` is 1 when node `j` is visited: one integer stores the whole set. Returns the cheapest cost to finish. |
| 2 | All `n` bits set: everyone visited | Nothing left to pay. |
| 3 | Try each unvisited `j` next | `not mask >> j & 1`: bit `j` is 0. Pay the edge, set bit `j` (`mask \| 1 << j`) and continue from `j`. |
| 4 | Start anywhere | A mask with only node `i`'s bit set. Fits only n ≤ about 20: there are 2ⁿ · n states. |

Trace: starting at node 0, the path 0 → 1 → 2 costs 1 + 1 = **2**.

### D. Digit DP: count numbers up to a limit

```python
from functools import lru_cache


def count_without_digit(limit, banned):  # numbers in [0, limit] that never use `banned`
    digits = list(map(int, str(limit)))  # (1)

    @lru_cache(maxsize=None)
    def go(pos, tight, started):  # (2)
        if pos == len(digits):  # (3)
            return 1
        top = digits[pos] if tight else 9  # (4)
        total = 0
        for d in range(top + 1):  # (5)
            if d == banned and (started or d != 0):  # (6)
                continue
            total += go(pos + 1, tight and d == top, started or d != 0)  # (7)
        return total

    return go(0, True, False)  # (8)


assert count_without_digit(20, 1) == 10  # 0, 2-9, 20
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Build numbers digit by digit, from the left | |
| 2 | State: position, `tight`, `started` | `tight`: every digit so far equals the limit's, so the next one is capped. `started`: a non-zero digit is placed, so later zeros are real digits. |
| 3 | Every position filled: one valid number | |
| 4 | The largest digit allowed here | Only a tight prefix is capped by the limit; otherwise any digit 0-9 keeps the number below it. |
| 5 | Try every allowed digit | |
| 6 | Skip the banned digit | A leading 0 is padding, not a digit of the number, so it is allowed even when `banned` is 0. |
| 7 | Stay tight only by placing exactly the cap | |
| 8 | Start tight, with nothing placed | |

Trace for limit 20, banned 1: first digit 0 (numbers 0-9) allows 0, 2-9, which is 9 numbers; first digit 1 is banned; first digit 2 must stay tight, so the second digit is 0, giving 20. Total **10**.

### The slots each problem fills in

| Slot | Question | Examples |
|---|---|---|
| Extra state | What must the rule remember? | the last choice (A: 1411, 256 Paint House); the run length (B: 552, 600); the set used (C: 698, 847); tight and started (D: 233, 902) |
| Transition | Which moves does the rule allow from each state? | not the same task; a run resets or grows by one |
| Size check | Is the state small enough? | days × tasks, n × K, 2ⁿ · n for n ≤ 20, digits × 2 × 2 |
| Other shapes | | interval DP over `[i, j]` (312, 1039); tree DP returning a tuple per node (337, 968) |

## Pitfalls

* Interval DP must iterate by increasing length so smaller intervals are ready.
* Bitmask DP is O(2ⁿ · n²): it only fits n ≤ ~20.
* Digit DP: leading zeros and the `tight` flag are where the bugs are; test small limits against brute force.

## Classics outside LeetCode

The two textbook interval DPs are GeeksforGeeks problems, so their notes live in [DP_Classics](../DP_Classics/README.md):
[Matrix Chain Multiplication](../DP_Classics/DP48.Matrix_Chain_Multiplication.md), the template for every
"split the range at k" DP, and [Evaluate Boolean Expression to True](../DP_Classics/DP52.Evaluate_Boolean_Expression_to_True.md),
which counts true and false ways per interval.

<!-- generated:ladder -->

### Problems, easiest first (25: 0 easy, 8 medium, 17 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 337 | [House Robber III](337.House_Robber_III.md) | Medium | dp-tree, tree-dfs |  | Review |
| 375 | [Guess Number Higher or Lower II](375.Guess_Number_Higher_or_Lower_II.md) | Medium | dp-interval, game-theory |  | Review |
| 516 | [Longest Palindromic Subsequence](516.Longest_Palindromic_Subsequence.md) | Medium | dp-interval, dp-strings, palindromes | A2Z | Review |
| 526 | [Beautiful Arrangement](526.Beautiful_Arrangement.md) | Medium | dp-bitmask, backtracking |  | Review |
| 698 | [Partition to K Equal Sum Subsets](698.Partition_to_K_Equal_Sum_Subsets.md) | Medium | dp-bitmask, backtracking |  | Review |
| 935 | [Knight Dialer](935.Knight_Dialer.md) | Medium | matrix-exponentiation, dp-1d, modular-arithmetic |  | Review |
| 1039 | [Minimum Score Triangulation of Polygon](1039.Minimum_Score_Triangulation_of_Polygon.md) | Medium | dp-interval |  | Review |
| 1986 | [Minimum Number of Work Sessions to Finish the Tasks](1986.Minimum_Number_of_Work_Sessions_to_Finish_the_Tasks.md) | Medium | dp-bitmask, backtracking |  | Review |
| 233 | [Number of Digit One](233.Number_of_Digit_One.md) | Hard | dp-digit, math |  | Review |
| 312 | [Burst Balloons](312.Burst_Balloons.md) | Hard | dp-interval | N150 A2Z | Review |
| 552 | [Student Attendance Record II](552.Student_Attendance_Record_II.md) | Hard | matrix-exponentiation, dp-1d |  | Review |
| 600 | [Non-negative Integers without Consecutive Ones](600.Non-negative_Integers_without_Consecutive_Ones.md) | Hard | dp-digit, bit-manipulation |  | Review |
| 664 | [Strange Printer](664.Strange_Printer.md) | Hard | dp-interval |  | Review |
| 834 | [Sum of Distances in Tree](834.Sum_of_Distances_in_Tree.md) | Hard | dp-tree, tree-dfs |  | Review |
| 847 | [Shortest Path Visiting All Nodes](847.Shortest_Path_Visiting_All_Nodes.md) | Hard | dp-bitmask, graph-bfs |  | Review |
| 902 | [Numbers At Most N Given Digit Set](902.Numbers_At_Most_N_Given_Digit_Set.md) | Hard | dp-digit, combinatorics |  | Review |
| 968 | [Binary Tree Cameras](968.Binary_Tree_Cameras.md) | Hard | dp-tree, greedy, tree-dfs |  | Review |
| 1012 | [Numbers With Repeated Digits](1012.Numbers_With_Repeated_Digits.md) | Hard | dp-digit, combinatorics |  | Review |
| 1125 | [Smallest Sufficient Team](1125.Smallest_Sufficient_Team.md) | Hard | dp-bitmask |  | Review |
| 1220 | [Count Vowels Permutation](1220.Count_Vowels_Permutation.md) | Hard | matrix-exponentiation, dp-1d, modular-arithmetic |  | Review |
| 1411 | [Number of Ways to Paint N × 3 Grid](1411.Number_of_Ways_to_Paint_N_3_Grid.md) | Hard | matrix-exponentiation, dp-1d |  | Review |
| 1434 | [Number of Ways to Wear Different Hats to Each Other](1434.Number_of_Ways_to_Wear_Different_Hats_to_Each_Other.md) | Hard | dp-bitmask |  | Review |
| 1931 | [Painting a Grid With Three Different Colors](1931.Painting_a_Grid_With_Three_Different_Colors.md) | Hard | dp-bitmask |  | Review |
| 2376 | [Count Special Integers](2376.Count_Special_Integers.md) | Hard | dp-digit, combinatorics |  | Review |
| 2581 | [Count Number of Possible Root Nodes](2581.Count_Number_of_Possible_Root_Nodes.md) | Hard | dp-tree, hashing |  | Review |

### Same pattern, filed elsewhere (11)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 110 | [Balanced Binary Tree](../Trees/110.Balanced_Binary_Tree.md) | Easy | Trees | Review |
| 543 | [Diameter of Binary Tree](../Trees/543.Diameter_of_Binary_Tree.md) | Easy | Trees | Review |
| 486 | [Predict the Winner](../Math/486.Predict_the_Winner.md) | Medium | Math | Review |
| 877 | [Stone Game](../Math/877.Stone_Game.md) | Medium | Math | Review |
| 1372 | [Longest ZigZag Path in a Binary Tree](../Trees/1372.Longest_ZigZag_Path_in_a_Binary_Tree.md) | Medium | Trees | Review |
| 124 | [Binary Tree Maximum Path Sum](../Trees/124.Binary_Tree_Maximum_Path_Sum.md) | Hard | Trees | Review |
| 730 | [Count Different Palindromic Subsequences](../DP_Grid_and_Strings/730.Count_Different_Palindromic_Subsequences.md) | Hard | DP Grid and Strings | Review |
| 1312 | [Minimum Insertion Steps to Make a String Palindrome](../DP/1312.Minimum_Insertion_Steps_to_Make_a_String_Palindrome.md) | Hard | DP | Review |
| 1373 | [Maximum Sum BST in Binary Tree](../Trees/1373.Maximum_Sum_BST_in_Binary_Tree.md) | Hard | Trees | Review |
| 1547 | [Minimum Cost to Cut a Stick](../DP/1547.Minimum_Cost_to_Cut_a_Stick.md) | Hard | DP | Review |
| 1569 | [Number of Ways to Reorder Array to Get Same BST](../Math/1569.Number_of_Ways_to_Reorder_Array_to_Get_Same_BST.md) | Hard | Math | Review |

<!-- /generated:ladder -->
