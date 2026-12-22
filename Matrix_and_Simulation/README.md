# Matrix & Simulation

Carefully implement a process exactly as described: spirals, rotations, in-place markers, text layout, numeral conversions. Cue: no clever algorithm needed, just index bookkeeping without off-by-one errors.

## Recognise it

* Spiral order, rotate an image, set matrix zeroes, game of life: index bookkeeping on a grid.
* Integer ↔ Roman, zigzag conversion, text justification, count-and-say: follow the rules exactly.

## Core idea

No clever algorithm: be precise. Keep explicit boundaries (top, bottom, left, right) and shrink them; transform in place with a two-step trick (rotate = transpose + reverse each row); mark state changes in place with sentinel values or extra bits when O(1) space is required.

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. Four edges that shrink (Spiral Matrix)

```python
def spiral(matrix):
    out = []
    top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1  # (1)
    while top <= bottom and left <= right:  # (2)
        for j in range(left, right + 1):  # (3)
            out.append(matrix[top][j])
        top += 1  # (4)
        for i in range(top, bottom + 1):  # (5)
            out.append(matrix[i][right])
        right -= 1
        if top <= bottom:  # (6)
            for j in range(right, left - 1, -1):  # (7)
                out.append(matrix[bottom][j])
        bottom -= 1
        if left <= right:  # (8)
            for i in range(bottom, top - 1, -1):  # (9)
                out.append(matrix[i][left])
        left += 1
    return out


assert spiral([[1, 2, 3], [4, 5, 6], [7, 8, 9]]) == [1, 2, 3, 6, 9, 8, 7, 4, 5]
assert spiral([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]) == [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]
assert spiral([[1, 2, 3]]) == [1, 2, 3] and spiral([[1], [2], [3]]) == [1, 2, 3]
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | The four edges of the part not yet visited, all inclusive | Inclusive on both ends, so a single row has `top == bottom` and a single column has `left == right`. |
| 2 | Go on while that part still has a cell | `<=`, not `<`: one remaining row or column is still a rectangle with cells. Both tests are needed because the height and the width run out at different times. |
| 3 | Top row, left to right | `right + 1` because `range` excludes its end. |
| 4 | That row is done: move `top` down | Moving an edge straight after its side is walked means the next side starts below the corner that was just printed, so no corner is printed twice. `right`, `bottom` and `left` move the same way after their sides. |
| 5 | Right column, top to bottom | Starts at the new `top`, below the corner already printed. |
| 6 | Is there a bottom row left? | After line 4 the rectangle can have no rows. For `[[1, 2, 3]]` without this test the bottom row would be walked again, backwards, and print `1 2 3 2 1`. |
| 7 | Bottom row, right to left | `right` was already moved in, so the corner is not repeated. The stop is `left - 1` so that `left` itself is included. |
| 8 | Is there a left column left? | For `[[1], [2], [3]]` the right column eats the whole column; without this test the left column would print `2` a second time. |
| 9 | Left column, bottom to top | The stop is `top - 1`: the top-left corner was printed by line 3, so it is excluded. |

### Trace: `[[1, 2, 3], [4, 5, 6], [7, 8, 9]]`

| pass | edges (top, bottom, left, right) | top row | right column | bottom row | left column |
|---|---|---|---|---|---|
| 1 | 0, 2, 0, 2 | 1 2 3 | 6 9 | 8 7 | 4 |
| 2 | 1, 1, 1, 1 | 5 | none | skipped (line 6) | skipped (line 8) |

Result **[1, 2, 3, 6, 9, 8, 7, 4, 5]**.

### B. Two states in one cell (Game of Life)

```python
def game_of_life(board):  # in place: bit 0 is the current state, bit 1 the next one
    m, n = len(board), len(board[0])
    for i in range(m):
        for j in range(n):
            live = sum(board[r][c] & 1 for r in range(max(0, i - 1), min(m, i + 2))  # (1)
                       for c in range(max(0, j - 1), min(n, j + 2))) - board[i][j]  # (2)
            if live == 3 or (live == 2 and board[i][j]):  # (3)
                board[i][j] |= 2  # (4)
    for i in range(m):
        for j in range(n):
            board[i][j] >>= 1  # (5)


b = [[0, 1, 0], [0, 0, 1], [1, 1, 1], [0, 0, 0]]
game_of_life(b)
assert b == [[0, 0, 0], [1, 0, 1], [0, 1, 1], [0, 1, 0]]
b = [[1, 1, 1]]
game_of_life(b)
assert b == [[0, 1, 0]]
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Add up the 3x3 window around the cell, reading only bit 0 | Cells earlier in this pass may already hold their next state in bit 1. `& 1` ignores it and reads the **old** state; without it a cell holding 3 would count as 3 neighbours. `max` and `min` clip the window at the edges, so there are no bounds checks. |
| 2 | Take the cell itself out of the sum | The window includes the centre. Its bit 1 is written only after this line, so `board[i][j]` is still 0 or 1 here. |
| 3 | The rules: 3 neighbours always lives, 2 keeps a live cell alive | `live == 3` covers both a birth and a survival. Every other case is a death or stays dead, which needs no write because bit 1 starts at 0. |
| 4 | Record the next state in bit 1 | Bit 0 is untouched, so cells not yet processed still see this cell's old state. Writing 0 or 1 straight into the cell would corrupt them. |
| 5 | Shift every cell right by one | Bit 1 becomes the state and the old state falls off: 3 becomes 1, 2 becomes 1, 1 becomes 0, 0 stays 0. |

### Trace: `[[1, 1, 1]]`

| cell | value now | neighbours read with `& 1` | action | value after the pass |
|---|---|---|---|---|
| (0, 0) | 1 | 1 | `live == 1`: no write | 1 |
| (0, 1) | 1 | 2 | `live == 2` and alive: `\|= 2` | 3 |
| (0, 2) | 1 | 1 (the 3 next to it reads as 1) | no write | 1 |

The second loop shifts `1, 3, 1` to `0, 1, 0`: **[[0, 1, 0]]**.

### C. Walk a table of symbols (Integer to Roman, Roman to Integer)

```python
TOKENS = ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
          (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"))  # (1)


def int_to_roman(num):
    parts = []
    for value, symbol in TOKENS:  # (2)
        count, num = divmod(num, value)  # (3)
        parts.append(symbol * count)  # (4)
    return "".join(parts)  # (5)


VALUE = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}  # (6)


def roman_to_int(s):
    total = 0
    for i, ch in enumerate(s):
        if i + 1 < len(s) and VALUE[ch] < VALUE[s[i + 1]]:  # (7)
            total -= VALUE[ch]  # (8)
        else:
            total += VALUE[ch]  # (9)
    return total


assert int_to_roman(1994) == "MCMXCIV" and int_to_roman(58) == "LVIII" and int_to_roman(4) == "IV"
assert roman_to_int("MCMXCIV") == 1994 and roman_to_int("LVIII") == 58 and roman_to_int("IV") == 4
assert all(roman_to_int(int_to_roman(n)) == n for n in range(1, 4000))
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Symbols from largest to smallest, with the six subtractive forms as entries of their own | With 900 (`CM`) and 4 (`IV`) in the table, the subtractive rule becomes plain greedy, with no special case in the loop. The order is what makes greedy correct: a larger entry must be tried first. |
| 2 | Walk the table from the top | Each entry is used as often as it fits, then the loop moves to the next smaller one and never goes back. |
| 3 | How many times it fits, and what is left | One `divmod` gives both, and `num` only shrinks. |
| 4 | Add the symbol that many times | An entry that does not fit gives `symbol * 0`, the empty string, so there is no `if`. Because 4 and 9 are in the table, no symbol repeats more than three times. |
| 5 | Join once at the end | Building the string with `+=` in a loop is quadratic. |
| 6 | Symbol to value | A dictionary lookup replaces a chain of `if`s. |
| 7 | A symbol directly before a larger one | `IV`, `IX`, `XL`, ...: the subtractive pairs. `i + 1 < len(s)` keeps the last character from reading past the end. |
| 8 | Subtract it | Its larger neighbour is added on the next step, so `IV` gives -1 + 5 = 4. |
| 9 | Otherwise add it | The common case, including a smaller symbol that comes last. |

### Trace: `int_to_roman(1994)`

| value | symbol | `divmod(num, value)` | `parts` after |
|---|---|---|---|
| 1000 | M | (1, 994) | M |
| 900 | CM | (1, 94) | M, CM |
| 90 | XC | (1, 4) | M, CM, XC |
| 4 | IV | (1, 0) | M, CM, XC, IV |

Every other entry fits 0 times and adds an empty string: **MCMXCIV**.

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| The part still to visit | A: lines 1-2 | the four edges for Spiral Matrix; for Rotate Image no edges are needed: `matrix.reverse()`, then swap `[i][j]` with `[j][i]` for `j > i`, turns it 90 degrees clockwise in place |
| Where the next state is kept | B: lines 4-5 | bit 1 of each cell (Game of Life). Set Matrix Zeroes has the same shape: pass one only **marks** the rows and columns that hold a zero, pass two changes the cells |
| What the table holds | C: lines 1, 6 | value and symbol pairs for Integer to Roman; symbol and value for Roman to Integer |
| Rules that are not a table | | Zigzag Conversion: `step` flips to +1 at the top row and to -1 at the bottom row; Count and Say: `itertools.groupby` on the previous term; Text Justification: pack words greedily, then `divmod(spaces, gaps)` gives the gap width and how many left gaps get one extra space |

## Pitfalls

* Single-row and single-column cases in spirals (the `top < bottom` / `left < right` guards).
* Updating cells in place that later reads depend on: encode old and new state together (game of life uses 2 bits).
* Write a tiny example on paper first; these problems are lost to off-by-one errors, not to the algorithm.

<!-- generated:ladder -->

### Problems, easiest first (9: 1 easy, 7 medium, 1 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 13 | [Roman to Integer](13.Roman_to_Integer.md) | Easy | simulation, strings | TI150 A2Z G169 | Review |
| 6 | [Zigzag Conversion](6.Zigzag_Conversion.md) | Medium | simulation, strings | TI150 | Review |
| 12 | [Integer to Roman](12.Integer_to_Roman.md) | Medium | simulation, greedy | TI150 | Review |
| 38 | [Count and Say](38.Count_and_Say.md) | Medium | simulation, strings | A2Z | Re-check |
| 48 | [Rotate Image](48.Rotate_Image.md) | Medium | matrix | N150 TI150 A2Z G169 | Re-check |
| 54 | [Spiral Matrix](54.Spiral_Matrix.md) | Medium | matrix, simulation | N150 TI150 A2Z G169 | Re-check |
| 73 | [Set Matrix Zeroes](73.Set_Matrix_Zeroes.md) | Medium | matrix, arrays | N150 TI150 A2Z G169 | Re-check |
| 289 | [Game of Life](289.Game_of_Life.md) | Medium | matrix, simulation, bit-manipulation | TI150 | Review |
| 68 | [Text Justification](68.Text_Justification.md) | Hard | simulation, strings, greedy | TI150 | Review |

### Same pattern, filed elsewhere (24)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 860 | [Lemonade Change](../Greedy/860.Lemonade_Change.md) | Easy | Greedy | Review |
| 1046 | [Last Stone Weight](../Top_K_Elements/1046.Last_Stone_Weight.md) | Easy | Top K Elements | Review |
| 2 | [Add Two Numbers](../Linked_List/2.Add_Two_Numbers.md) | Medium | Linked List | Review |
| 8 | [String to Integer (atoi)](../Strings/8.String_to_Integer_atoi.md) | Medium | Strings | Review |
| 36 | [Valid Sudoku](../Arrays_and_Hashing/36.Valid_Sudoku.md) | Medium | Arrays and Hashing | Re-check |
| 74 | [Search a 2D Matrix](../Binary_Search/74.Search_a_2D_Matrix.md) | Medium | Binary Search | Re-check |
| 79 | [Word Search](../Backtracking/79.Word_Search.md) | Medium | Backtracking | Review |
| 130 | [Surrounded Regions](../Graphs/130.Surrounded_Regions.md) | Medium | Graphs | Review |
| 221 | [Maximal Square](../DP_Grid_and_Strings/221.Maximal_Square.md) | Medium | DP Grid and Strings | Review |
| 240 | [Search a 2D Matrix II](../Binary_Search/240.Search_a_2D_Matrix_II.md) | Medium | Binary Search | Review |
| 304 | [Range Sum Query 2D - Immutable](../Prefix_Sum/304.Range_Sum_Query_2D_Immutable.md) | Medium | Prefix Sum | Review |
| 378 | [Kth Smallest Element in a Sorted Matrix](../Binary_Search/378.Kth_Smallest_Element_in_a_Sorted_Matrix.md) | Medium | Binary Search | Review |
| 427 | [Construct Quad Tree](../Divide_and_Conquer/427.Construct_Quad_Tree.md) | Medium | Divide and Conquer | Review |
| 649 | [Dota2 Senate](../Greedy/649.Dota2_Senate.md) | Medium | Greedy | Review |
| 735 | [Asteroid Collision](../Stack/735.Asteroid_Collision.md) | Medium | Stack | Re-check |
| 909 | [Snakes and Ladders](../Graphs/909.Snakes_and_Ladders.md) | Medium | Graphs | Review |
| 946 | [Validate Stack Sequences](../Stack/946.Validate_Stack_Sequences.md) | Medium | Stack | Review |
| 1277 | [Count Square Submatrices with All Ones](../DP/1277.Count_Square_Submatrices_with_All_Ones.md) | Medium | DP | Review |
| 1901 | [Find a Peak Element II](../Binary_Search/1901.Find_a_Peak_Element_II.md) | Medium | Binary Search | Review |
| 2352 | [Equal Row and Column Pairs](../Arrays_and_Hashing/2352.Equal_Row_and_Column_Pairs.md) | Medium | Arrays and Hashing | Review |
| 3335 | [Total Characters in String After Transformations I](../DP/3335.Total_Characters_in_String_After_Transformations_I.md) | Medium | DP | Review |
| 37 | [Sudoku Solver](../Backtracking/37.Sudoku_Solver.md) | Hard | Backtracking | Review |
| 85 | [Maximal Rectangle](../Stack/85.Maximal_Rectangle.md) | Hard | Stack | Review |
| 1074 | [Number of Submatrices That Sum to Target](../Prefix_Sum/1074.Number_of_Submatrices_That_Sum_to_Target.md) | Hard | Prefix Sum | Review |

<!-- /generated:ladder -->
