# Backtracking

Build candidates one choice at a time and undo the choice on the way back, pruning dead branches early. Cue: "all subsets / permutations / combinations", constraint puzzles, n up to about 15-20.

## Recognise it

* "Return **all** subsets / permutations / combinations / partitions / boards".
* Constraint puzzles: N-Queens, Sudoku, word search.
* Small n (about 15–20), because the answer itself is exponential.

## Core idea

Build a candidate one choice at a time; recurse; undo the choice (backtrack). Prune as early as possible: a partial candidate that already breaks a rule is abandoned with its whole subtree.

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way. All three blocks do the same three moves: **choose** (change the state), **explore** (recurse), **un-choose** (change it back).

### A. Choose from a start index, skip equal siblings (Combination Sum II)

```python
def combination_sum2(candidates, target):
    candidates = sorted(candidates)  # (1)
    result, path = [], []  # (2)

    def dfs(start, remain):  # (3)
        if remain == 0:  # (4)
            result.append(path[:])  # (5)
            return
        for i in range(start, len(candidates)):  # (6)
            if i > start and candidates[i] == candidates[i - 1]:  # (7)
                continue
            if candidates[i] > remain:  # (8)
                break
            path.append(candidates[i])  # (9)
            dfs(i + 1, remain - candidates[i])  # (10)
            path.pop()  # (11)

    dfs(0, target)
    return result


assert combination_sum2([1, 2, 2, 3], 4) == [[1, 3], [2, 2]]
assert combination_sum2([10, 1, 2, 7, 6, 1, 5], 8) == [[1, 1, 6], [1, 2, 5], [1, 7], [2, 6]]
assert combination_sum2([2], 1) == []
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Sort the candidates | Equal values become neighbours, so line 7 can spot a repeat by looking one step back. Sorted order also lets line 8 stop the loop early. |
| 2 | `result` holds the answers, `path` is the one list that is built and undone in place | Pushing and popping on a shared list costs O(1). Passing `path + [x]` down copies the list at every call. |
| 3 | `start` is the first index still allowed, `remain` is what is left to add | `start` only moves forward, so each combination is built in one order: `[1, 2]` is found, `[2, 1]` is not. Without `start` every order of the same set is reported. |
| 4 | The target is reached | With positive numbers `remain == 0` means the path is complete and nothing can be added to it. |
| 5 | Store a **copy** of the path | `path` keeps changing. Storing `path` itself puts the same list in `result` many times, and at the end it is empty. |
| 6 | Each index from `start` on is one branch | Looping from `start` instead of 0 is what stops an element used earlier from coming back. |
| 7 | Skip a value equal to its left neighbour, but only inside this loop | The test is `i > start`, not `i > 0`. At a deeper level the equal value that was just used sits at index `start - 1` and must stay allowed (`[1, 1, 6]`). Only a repeat among siblings would grow the same subtree twice. |
| 8 | Stop at a candidate larger than `remain` | The list is sorted, so everything after it is larger too: `break`, not `continue`. Whole subtrees are never built. |
| 9 | Choose: put the candidate on the path | |
| 10 | Explore from the next index | `i + 1` uses each element at most once. `dfs(i, ...)` would allow reuse (Combination Sum). |
| 11 | Un-choose: remove what line 9 added | Every `append` has exactly one `pop`. Forget it and the next iteration starts from a path that still holds the previous candidate. |

### Trace: `candidates = [1, 2, 2, 3]`, `target = 4`

| call | `path` | what happens |
|---|---|---|
| `dfs(0, 4)` | `[]` | i = 0: take 1 |
| `dfs(1, 3)` | `[1]` | i = 1: take 2 |
| `dfs(2, 1)` | `[1, 2]` | i = 2: 2 > 1, so `break`; return and pop the 2 |
| `dfs(1, 3)` | `[1]` | i = 2: equal to its left neighbour and `i > start`, skip; i = 3: take 3 |
| `dfs(4, 0)` | `[1, 3]` | `remain == 0`: record **[1, 3]**; return and pop |
| `dfs(0, 4)` | `[]` | i = 1: take 2 |
| `dfs(2, 2)` | `[2]` | i = 2: take 2 (`i == start`, so this is not a skip) |
| `dfs(3, 0)` | `[2, 2]` | `remain == 0`: record **[2, 2]**; return and pop |
| `dfs(2, 2)` | `[2]` | i = 3: 3 > 2, so `break` |
| `dfs(0, 4)` | `[]` | i = 2: equal to its left neighbour, skip; i = 3: take 3, and `dfs(4, 1)` has no candidates left |

### B. Fill the positions one by one: swap into place (Permutations)

```python
def permutations(nums):
    result = []

    def dfs(idx):  # (1)
        if idx == len(nums):  # (2)
            result.append(nums[:])  # (3)
            return
        for i in range(idx, len(nums)):  # (4)
            nums[idx], nums[i] = nums[i], nums[idx]  # (5)
            dfs(idx + 1)  # (6)
            nums[idx], nums[i] = nums[i], nums[idx]  # (7)

    dfs(0)
    return result


assert permutations([1, 2, 3]) == [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 2, 1], [3, 1, 2]]
assert permutations([1]) == [[1]] and permutations([]) == [[]]
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `nums[:idx]` is already decided, `nums[idx:]` is still free | The array itself is the state, so there is no `path` and no `used` list. |
| 2 | Every position is filled | `idx == len(nums)` is the leaf of the tree. |
| 3 | Store a **copy** | `nums` is swapped in place all the time; `result` would end up holding one list n times, in the order it was left in. |
| 4 | Any element from `idx` on can go into position `idx` | The range starts at `idx`, not 0: the elements before it are placed already, and reusing them would repeat an element. It includes `i == idx`: keeping the current element is one of the choices. |
| 5 | Choose: swap the candidate into position `idx` | The element that was at `idx` is not lost, it moves into the free part. |
| 6 | Explore the next position | `idx + 1`, not `i + 1`: positions are filled in order. |
| 7 | Un-choose: the same swap again | A swap undoes itself. Skip it and the array stays shuffled, so the next iteration swaps from a different arrangement and permutations are missed or repeated. |

### Trace: `nums = [1, 2, 3]`

| `idx = 0` takes | array after the swap | answers recorded beneath it |
|---|---|---|
| `nums[0]` (swap 0, 0) | `[1, 2, 3]` | `[1, 2, 3]`, `[1, 3, 2]` |
| `nums[1]` (swap 0, 1) | `[2, 1, 3]` | `[2, 1, 3]`, `[2, 3, 1]` |
| `nums[2]` (swap 0, 2) | `[3, 2, 1]` | `[3, 2, 1]`, `[3, 1, 2]` |

Inside each row `idx = 1` runs the same loop on the last two positions, and line 7 restores `[1, 2, 3]` before the next row starts.

### C. Place, check, undo: constraint puzzles (N-Queens)

```python
def solve_n_queens(n):  # the column of the queen in each row, for every solution
    cols, diag, anti = set(), set(), set()  # (1)
    queen_col, solutions = [0] * n, []  # (2)

    def place(r):  # (3)
        if r == n:  # (4)
            solutions.append(queen_col[:])
            return
        for c in range(n):  # (5)
            if c in cols or (r - c) in diag or (r + c) in anti:  # (6)
                continue
            cols.add(c)  # (7)
            diag.add(r - c)
            anti.add(r + c)
            queen_col[r] = c  # (8)
            place(r + 1)  # (9)
            cols.remove(c)  # (10)
            diag.remove(r - c)
            anti.remove(r + c)

    place(0)
    return solutions


assert solve_n_queens(4) == [[1, 3, 0, 2], [2, 0, 3, 1]]
assert len(solve_n_queens(6)) == 4 and len(solve_n_queens(8)) == 92 and solve_n_queens(3) == []
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Three sets: columns, diagonals and anti-diagonals that are already taken | A queen on `(r, c)` attacks its column, every cell with the same `r - c` and every cell with the same `r + c`. A set lookup is O(1); scanning the board for each candidate would be O(n). |
| 2 | `queen_col[r]` is the column of the queen in row `r` | The recursion puts one queen per row, so the answer is just n numbers and there is no board to draw and erase. |
| 3 | `place(r)`: rows `0..r-1` already have a queen | One row per level, so the only choice left is the column. |
| 4 | Every row has a queen: a solution | Save a copy; `queen_col` is overwritten by the later tries. |
| 5 | Try each column of this row | |
| 6 | An attacked square is skipped before recursing | This is the pruning. A dead square never grows a subtree. Checking only when the board is full would visit every one of the n^n boards. |
| 7 | Choose: mark the column and both diagonals as taken (three lines) | These marks are what line 6 reads in the rows below. |
| 8 | Record the queen in this row | No undo line needed: the next column simply overwrites it. |
| 9 | Explore the next row | |
| 10 | Un-choose: remove exactly what line 7 added (three lines) | Forget one and that square looks attacked forever, so valid placements are missed. `remove`, not `discard`, so a mismatch between add and remove raises `KeyError` at once. |

### Trace: `n = 4`, up to the first solution

| step | row | columns tried | result |
|---|---|---|---|
| 1 | 0 | 0 | safe: place, go down |
| 2 | 1 | 0, 1 | column 0 is taken; `(1, 1)` is on the diagonal of `(0, 0)` |
| 3 | 1 | 2 | safe: place, go down |
| 4 | 2 | 0, 1, 2, 3 | every square is attacked: return; row 1 removes its queen at `(1, 2)` |
| 5 | 1 | 3 | safe: place, go down |
| 6 | 2 | 1 | safe: place, go down |
| 7 | 3 | 0, 1, 2, 3 | every square is attacked: return; row 2 removes its queen at `(2, 1)` |
| 8 | 2 | 2, 3 | both attacked: return; row 1 removes its queen at `(1, 3)` |
| 9 | 1 | none left | return; row 0 removes its queen at `(0, 0)`: the whole subtree under column 0 is a dead end |
| 10 | 0 | 1 | safe: place, go down |
| 11 | 1 | 3 | safe (columns 0 and 2 are on diagonals of `(0, 1)`) |
| 12 | 2 | 0 | safe |
| 13 | 3 | 2 | safe; `r == 4 == n`: record **[1, 3, 0, 2]** |

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| What `path` holds | A: line 2; B: the array; C: `queen_col` | numbers (Combination Sum I, II, III), substrings (Palindrome Partitioning), characters (Letter Combinations of a Phone Number), brackets (Generate Parentheses), digits and operators (Expression Add Operators) |
| When a path is complete | A: line 4; B: line 2; C: line 4 | `remain == 0` (Combination Sum); `len(path) == k` (Combinations, Combination Sum III); the end of the input (Palindrome Partitioning, Permutations); the last row (N-Queens); at **every** node (Subsets, Subsets II) |
| The loop range | A: line 6; B: line 4; C: line 5 | from `start` (order does not matter); from `idx` with a swap, or every index with a `used` list (order matters); every column; two fixed choices, include or exclude (Subsets), `(` or `)` (Generate Parentheses) |
| Pruning | A: lines 7-8; C: line 6 | equal sibling; value too big; square attacked; closing bracket with nothing open; a sum that can no longer reach the target (Combination Sum III) |
| Reuse of an element | A: line 10 | `dfs(i, ...)` reuses (Combination Sum), `dfs(i + 1, ...)` does not |
| How a choice is undone | A: line 11; B: line 7; C: line 10 | `pop`; swap back; `remove` from the sets; Word Search writes the cell back after marking it `#`; Sudoku Solver clears a bit of a bitmask |

## Pitfalls

* Append a **copy** (`path[:]`), not `path`, or every answer ends up empty.
* Duplicates: sort, then skip `nums[i] == nums[i - 1]` when `i > start`.
* Combination sum with reuse recurses on `i`; without reuse on `i + 1`.

<!-- generated:ladder -->

### Problems, easiest first (17: 0 easy, 11 medium, 6 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 17 | [Letter Combinations of a Phone Number](17.Letter_Combinations_of_a_Phone_Number.md) | Medium | backtracking | N150 TI150 A2Z G169 LC75 | Re-check |
| 22 | [Generate Parentheses](22.Generate_Parentheses.md) | Medium | backtracking | N150 TI150 A2Z G169 | Re-check |
| 39 | [Combination Sum](39.Combination_Sum.md) | Medium | backtracking | N150 TI150 A2Z G169 | Review |
| 40 | [Combination Sum II](40.Combination_Sum_II.md) | Medium | backtracking | N150 A2Z | Review |
| 46 | [Permutations](46.Permutations.md) | Medium | backtracking | N150 TI150 G169 | Re-check |
| 77 | [Combinations](77.Combinations.md) | Medium | backtracking, combinatorics | TI150 | Re-check |
| 78 | [Subsets](78.Subsets.md) | Medium | backtracking, bit-manipulation | N150 A2Z G169 | Re-check |
| 79 | [Word Search](79.Word_Search.md) | Medium | backtracking, grid-graph, matrix | N150 TI150 A2Z G169 | Review |
| 90 | [Subsets II](90.Subsets_II.md) | Medium | backtracking | N150 A2Z | Re-check |
| 131 | [Palindrome Partitioning](131.Palindrome_Partitioning.md) | Medium | backtracking, palindromes, dp-strings | N150 A2Z | Review |
| 216 | [Combination Sum III](216.Combination_Sum_III.md) | Medium | backtracking | A2Z LC75 | Review |
| 37 | [Sudoku Solver](37.Sudoku_Solver.md) | Hard | backtracking, bit-manipulation, matrix | A2Z G169 | Review |
| 51 | [N-Queens](51.N-Queens.md) | Hard | backtracking | N150 A2Z G169 | Review |
| 52 | [N-Queens II](52.N-Queens_II.md) | Hard | backtracking, bit-manipulation | TI150 | Review |
| 140 | [Word Break II](140.Word_Break_II.md) | Hard | backtracking, memoization, dp-strings |  | Review |
| 282 | [Expression Add Operators](282.Expression_Add_Operators.md) | Hard | backtracking, math, strings | A2Z | Review |
| 301 | [Remove Invalid Parentheses](301.Remove_Invalid_Parentheses.md) | Hard | backtracking, graph-bfs |  | Review |

### Same pattern, filed elsewhere (7)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 257 | [Binary Tree Paths](../Trees/257.Binary_Tree_Paths.md) | Easy | Trees | Review |
| 113 | [Path Sum II](../Trees/113.Path_Sum_II.md) | Medium | Trees | Review |
| 526 | [Beautiful Arrangement](../DP_Advanced/526.Beautiful_Arrangement.md) | Medium | DP Advanced | Review |
| 698 | [Partition to K Equal Sum Subsets](../DP_Advanced/698.Partition_to_K_Equal_Sum_Subsets.md) | Medium | DP Advanced | Review |
| 1986 | [Minimum Number of Work Sessions to Finish the Tasks](../DP_Advanced/1986.Minimum_Number_of_Work_Sessions_to_Finish_the_Tasks.md) | Medium | DP Advanced | Review |
| 126 | [Word Ladder II](../Graphs/126.Word_Ladder_II.md) | Hard | Graphs | Review |
| 212 | [Word Search II](../Trie/212.Word_Search_II.md) | Hard | Trie | Review |

<!-- /generated:ladder -->
