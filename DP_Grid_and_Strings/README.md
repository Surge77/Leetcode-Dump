# DP: Grids, Strings & State Machines

Two-dimensional states: dp[i][j] over a grid or over prefixes of two strings, plus state machines such as buy/sell/cooldown. Cue: edit distance, LCS, unique paths, stock problems with limits.

## Recognise it

* Two strings and "edit distance / longest common subsequence / interleaving / distinct subsequences / wildcard match".
* A grid and "number of paths / minimum path sum / largest square".
* Buy and sell stock with a cooldown, fee or at most k transactions: a **state machine** DP.

## Core idea

`dp[i][j]` describes prefixes `a[:i]` and `b[:j]` (or the cell `(i, j)`). Each cell depends on its left, top and top-left neighbours, so fill row by row; one rolling row is usually enough. State machines keep one value per state (holding, not holding, cooling down) per day.

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. Two strings, one rolling row (Longest Common Subsequence)

```python
def lcs(a, b):  # length of the longest common subsequence
    prev = [0] * (len(b) + 1)  # (1)
    for ch in a:  # (2)
        cur = [0] * (len(b) + 1)  # (3)
        for j in range(1, len(b) + 1):  # (4)
            if ch == b[j - 1]:  # (5)
                cur[j] = prev[j - 1] + 1  # (6)
            else:
                cur[j] = max(prev[j], cur[j - 1])  # (7)
        prev = cur  # (8)
    return prev[-1]  # (9)


assert lcs("abcde", "ace") == 3 and lcs("abc", "abc") == 3
assert lcs("abc", "def") == 0 and lcs("", "x") == 0
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | The row for an empty `a`: `prev[j]` is the answer for `a[:0]` and `b[:j]` | An empty string has nothing in common with anything, so zeros. The row has `len(b) + 1` entries so that column 0 means "empty `b`". |
| 2 | Move to the next row: one more character of `a` | A row depends only on the row above it, so two rows are enough: O(len(b)) memory instead of a full table. |
| 3 | A new row; its first entry stays 0 | Column 0 is "empty `b`", which again shares nothing. The row is new so that `prev` stays intact for lines 6 and 7. |
| 4 | Go through the prefixes of `b` | `cur[j]` is the answer for `a[:i]` and `b[:j]`, where `ch` is the last character of `a[:i]`. |
| 5 | Compare the two last characters | Off by one on purpose: column `j` covers `b[:j]`, so its last character is `b[j - 1]`. |
| 6 | They match: use both, and add 1 to the diagonal | Taking a matching pair is never worse than skipping it, and the rest is the answer for both strings without their last character: `prev[j - 1]`. |
| 7 | They do not match: drop one of them, keep the better | `prev[j]` drops the last character of `a`, `cur[j - 1]` drops the last character of `b`. |
| 8 | The new row becomes the previous row | Rebinding, not copying. |
| 9 | Whole `a` against whole `b` | The last row, the last column. |

### Trace: `a = "abcde"`, `b = "ace"`

| after reading | row (`b` prefix lengths 0, 1, 2, 3) |
|---|---|
| (start) | [0, 0, 0, 0] |
| a | [0, 1, 1, 1] |
| b | [0, 1, 1, 1] |
| c | [0, 1, 2, 2] |
| d | [0, 1, 2, 2] |
| e | [0, 1, 2, **3**] |

The common subsequence is `ace`, length 3.

### B. A grid, one rolling row (Minimum Path Sum)

```python
def min_path_sum(grid):  # moves: right or down
    cols = len(grid[0])
    dp = [float("inf")] * cols  # (1)
    dp[0] = 0  # (2)
    for row in grid:  # (3)
        dp[0] += row[0]  # (4)
        for j in range(1, cols):  # (5)
            dp[j] = row[j] + min(dp[j], dp[j - 1])  # (6)
    return dp[-1]  # (7)


assert min_path_sum([[1, 3, 1], [1, 5, 1], [4, 2, 1]]) == 7
assert min_path_sum([[1, 2, 3], [4, 5, 6]]) == 12 and min_path_sum([[5]]) == 5 and min_path_sum([[1], [2]]) == 3
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `dp[j]`: the cheapest way to reach column `j` of the row being processed | A cell needs only the cell above (the old `dp[j]`) and the cell to its left (the new `dp[j - 1]`), so one row is enough. Infinity means "not reachable yet". |
| 2 | The cost before the first row is 0 | Line 4 adds the first cell's own cost to it. |
| 3 | One row at a time, top to bottom | Every cell above the current row is final. |
| 4 | Column 0 can only be entered from above | There is no left neighbour: the old value plus this cell. |
| 5 | The other columns, left to right | The left neighbour must already hold this row's value, which is why the order matters. |
| 6 | This cell plus the cheaper way in | `dp[j]` is still last row's value (from above); `dp[j - 1]` is already this row's (from the left). |
| 7 | The bottom-right cell | The last column after the last row. |

### Trace: `[[1, 3, 1], [1, 5, 1], [4, 2, 1]]`

| after row | `dp` |
|---|---|
| (start) | [0, inf, inf] |
| [1, 3, 1] | [1, 4, 5] |
| [1, 5, 1] | [2, 7, 6] |
| [4, 2, 1] | [6, 8, **7**] |

The cheapest path goes right, right, down, down (1, 3, 1, 1, 1): **7**.

### C. A state machine per day (Best Time to Buy and Sell Stock IV)

```python
def max_profit(k, prices):  # at most k buy-then-sell transactions
    buy = [float("-inf")] * (k + 1)  # (1)
    sell = [0] * (k + 1)  # (2)
    for p in prices:  # (3)
        for j in range(1, k + 1):  # (4)
            buy[j] = max(buy[j], sell[j - 1] - p)  # (5)
            sell[j] = max(sell[j], buy[j] + p)  # (6)
    return sell[k]  # (7)


assert max_profit(2, [3, 2, 6, 5, 0, 3]) == 7 and max_profit(1, [7, 1, 5, 3, 6, 4]) == 5
assert max_profit(2, [7, 6, 4, 3, 1]) == 0 and max_profit(2, []) == 0
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `buy[j]`: the most money possible while holding a share bought in transaction `j` | Money spent is negative. Minus infinity because nothing can be held before the first price is seen. |
| 2 | `sell[j]`: the most money possible after `j` finished transactions | `sell[0] = 0` is "never traded". Every other entry starts at 0 too: using fewer than `j` transactions is allowed, so the answer is for at most `k`. |
| 3 | One day at a time | Each price is a chance to buy or to sell. |
| 4 | Each transaction number | Transaction `j` starts only after `j - 1` have ended, which is why `buy[j]` reads `sell[j - 1]`. |
| 5 | Hold a share for transaction `j` | Either keep the share already held, or buy today with the money after `j - 1` transactions. |
| 6 | Finish transaction `j` | Either keep the earlier result, or sell the share held. Using today's `buy[j]` here is safe: buying and selling on the same day gains 0 and cannot invent a profit. |
| 7 | The best result after all days | `sell[k]`; entries never decrease with `j`, so it already allows fewer than `k` transactions. |

### Trace: `k = 2`, `prices = [3, 2, 6, 5, 0, 3]`

| price | `buy[1]` | `sell[1]` | `buy[2]` | `sell[2]` |
|---|---|---|---|---|
| 3 | -3 | 0 | -3 | 0 |
| 2 | -2 | 0 | -2 | 0 |
| 6 | -2 | 4 | -2 | 4 |
| 5 | -2 | 4 | -1 | 4 |
| 0 | 0 | 4 | 4 | 4 |
| 3 | 0 | 4 | 4 | **7** |

Buy at 2, sell at 6 (gain 4), buy at 0, sell at 3 (gain 3): **7**.

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| First row | A: line 1; B: lines 1-2 | zeros for LCS; `range(len(b) + 1)` for Edit Distance (turning an empty string into `b[:j]` costs `j`, and `cur = [i] + ...` for column 0); `[1] * n` for Unique Paths |
| When the characters match | A: line 6 | LCS adds 1 to the diagonal; Edit Distance copies `prev[j - 1]`; Distinct Subsequences adds `ways[j - 1]` to `ways[j]` |
| When they do not | A: line 7 | LCS takes the `max` of the two neighbours; Edit Distance takes `1 + min(prev[j], cur[j - 1], prev[j - 1])` (delete, insert, replace); Delete Operation for Two Strings is `m + n - 2 * lcs` |
| Combining neighbours | B: line 6 | `min` for Minimum Path Sum; a sum for Unique Paths (`dp[j] += dp[j - 1]`); an obstacle sets `dp[j] = 0` (Unique Paths II); Triangle starts from the last row and works up |
| The diagonal as well | B: line 6 | Maximal Square: save `diag = up` before `dp[j]` is overwritten |
| The states | C: lines 1-2, 5-6 | `buy` and `sell` per transaction; with a cooldown, `hold, sold, rest = max(hold, rest - p), hold + p, max(rest, sold)`, all three from yesterday's values; Stock III is `k = 2`; when `2 * k >= len(prices)` the limit never binds, so sum every rise |

## Pitfalls

* Off-by-one between string index `i - 1` and table row `i`.
* Rolling arrays: a cell needing the top-left value must read it before it's overwritten (keep `prev`).
* State machines: update all states from the *previous* day's values (simultaneous assignment).

<!-- generated:ladder -->

### Problems, easiest first (17: 0 easy, 9 medium, 8 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 62 | [Unique Paths](62.Unique_Paths.md) | Medium | dp-grid, combinatorics | N150 A2Z G169 LC75 | Review |
| 63 | [Unique Paths II](63.Unique_Paths_II.md) | Medium | dp-grid | TI150 A2Z | Review |
| 64 | [Minimum Path Sum](64.Minimum_Path_Sum.md) | Medium | dp-grid | TI150 A2Z | Review |
| 72 | [Edit Distance](72.Edit_Distance.md) | Medium | dp-strings | N150 TI150 A2Z LC75 | Review |
| 97 | [Interleaving String](97.Interleaving_String.md) | Medium | dp-strings, strings | N150 TI150 | Review |
| 120 | [Triangle](120.Triangle.md) | Medium | dp-grid | TI150 A2Z | Review |
| 221 | [Maximal Square](221.Maximal_Square.md) | Medium | dp-grid, matrix | TI150 G169 | Review |
| 583 | [Delete Operation for Two Strings](583.Delete_Operation_for_Two_Strings.md) | Medium | dp-strings |  | Review |
| 1143 | [Longest Common Subsequence](1143.Longest_Common_Subsequence.md) | Medium | dp-strings | N150 A2Z LC75 | Review |
| 10 | [Regular Expression Matching](10.Regular_Expression_Matching.md) | Hard | dp-strings, memoization, strings | N150 | Review |
| 115 | [Distinct Subsequences](115.Distinct_Subsequences.md) | Hard | dp-strings | N150 A2Z | Review |
| 123 | [Best Time to Buy and Sell Stock III](123.Best_Time_to_Buy_and_Sell_Stock_III.md) | Hard | dp-2d, dp-1d | TI150 A2Z | Review |
| 188 | [Best Time to Buy and Sell Stock IV](188.Best_Time_to_Buy_and_Sell_Stock_IV.md) | Hard | dp-2d | TI150 A2Z | Review |
| 329 | [Longest Increasing Path in a Matrix](329.Longest_Increasing_Path_in_a_Matrix.md) | Hard | dp-grid, topological-sort, memoization | N150 G169 | Review |
| 730 | [Count Different Palindromic Subsequences](730.Count_Different_Palindromic_Subsequences.md) | Hard | dp-strings, dp-interval, palindromes |  | Review |
| 1463 | [Cherry Pickup II](1463.Cherry_Pickup_II.md) | Hard | dp-grid, dp-2d |  | Review |
| 2328 | [Number of Increasing Paths in a Grid](2328.Number_of_Increasing_Paths_in_a_Grid.md) | Hard | dp-grid, memoization |  | Review |

### Same pattern, filed elsewhere (20)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 91 | [Decode Ways](../DP/91.Decode_Ways.md) | Medium | DP | Review |
| 131 | [Palindrome Partitioning](../Backtracking/131.Palindrome_Partitioning.md) | Medium | Backtracking | Review |
| 139 | [Word Break](../DP/139.Word_Break.md) | Medium | DP | Review |
| 309 | [Best Time to Buy and Sell Stock with Cooldown](../DP/309.Best_Time_to_Buy_and_Sell_Stock_with_Cooldown.md) | Medium | DP | Review |
| 516 | [Longest Palindromic Subsequence](../DP_Advanced/516.Longest_Palindromic_Subsequence.md) | Medium | DP Advanced | Review |
| 714 | [Best Time to Buy and Sell Stock with Transaction Fee](../DP/714.Best_Time_to_Buy_and_Sell_Stock_with_Transaction_Fee.md) | Medium | DP | Review |
| 718 | [Maximum Length of Repeated Subarray](../Strings/718.Maximum_Length_of_Repeated_Subarray.md) | Medium | Strings | Review |
| 931 | [Minimum Falling Path Sum](../DP/931.Minimum_Falling_Path_Sum.md) | Medium | DP | Review |
| 1277 | [Count Square Submatrices with All Ones](../DP/1277.Count_Square_Submatrices_with_All_Ones.md) | Medium | DP | Review |
| 44 | [Wildcard Matching](../DP/44.Wildcard_Matching.md) | Hard | DP | Review |
| 85 | [Maximal Rectangle](../Stack/85.Maximal_Rectangle.md) | Hard | Stack | Review |
| 132 | [Palindrome Partitioning II](../DP/132.Palindrome_Partitioning_II.md) | Hard | DP | Review |
| 140 | [Word Break II](../Backtracking/140.Word_Break_II.md) | Hard | Backtracking | Review |
| 403 | [Frog Jump](../DP/403.Frog_Jump.md) | Hard | DP | Review |
| 727 | [Minimum Window Subsequence](../Sliding_Window/727.Minimum_Window_Subsequence.md) | Hard | Sliding Window | Review |
| 887 | [Super Egg Drop](../DP/887.Super_Egg_Drop.md) | Hard | DP | Review |
| 1092 | [Shortest Common Supersequence](../DP/1092.Shortest_Common_Supersequence.md) | Hard | DP | Review |
| 1312 | [Minimum Insertion Steps to Make a String Palindrome](../DP/1312.Minimum_Insertion_Steps_to_Make_a_String_Palindrome.md) | Hard | DP | Review |
| 1335 | [Minimum Difficulty of a Job Schedule](../DP/1335.Minimum_Difficulty_of_a_Job_Schedule.md) | Hard | DP | Review |
| 1547 | [Minimum Cost to Cut a Stick](../DP/1547.Minimum_Cost_to_Cut_a_Stick.md) | Hard | DP | Review |

<!-- /generated:ladder -->
