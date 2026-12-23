---
difficulty: Medium
tags: [backtracking, grid-graph]
---

# GFG 7. Rat in Maze

**Link:** [GeeksforGeeks: Rat in Maze](https://www.geeksforgeeks.org/problems/rat-in-a-maze-problem/1)
**Sheets:** Striver A2Z, Apna College 375, Arsh Goyal, Love Babbar 450, AlgoPrep 151

## Problem Statement

A square grid has `1` for open cells and `0` for blocked ones. A rat starts at the top-left cell and must reach the bottom-right cell, moving up, down, left or right (`U`, `D`, `L`, `R`) through open cells and never entering a cell twice on one path. Return every such path as a string of moves, in lexicographic order, or an empty list when there is none.

* **Example:** `maze = [[1, 0, 0, 0], [1, 1, 0, 1], [1, 1, 0, 0], [0, 1, 1, 1]]` → `["DDRDRR", "DRDDRR"]`
* **Constraints:** `2 ≤ n ≤ 5`, so a plain exhaustive search is fine. GFG lists `O(4^(n · n))` time and `O(n · n)` space as the bound.
* **Signature:** `ratInMaze(self, maze)` returns a list of strings, GFG's current Python name.

## Recognition Signal

> [!TIP]
> "List every path" on a small grid with "no cell twice" → DFS with a visited mark that is set on entry and cleared on exit (backtracking).

## Approach Ladder

| Step | Idea | Time | Space |
|---|---|---|---|
| Brute force | Extend partial paths with an explicit stack, each carrying its own copy of the visited cells; collect the finished ones and sort. | O(4^(n²)) | O(paths · n²) |
| Optimal | One shared `seen` grid, set on entry and cleared on exit; moves tried in the order `D, L, R, U`, so no sort is needed. | O(4^(n²)) | O(n²) |

Both are exponential; the number of simple corner-to-corner paths grows quickly (`8512` on a `5 × 5` grid of open cells, `1262816` on `6 × 6`).

## Why It Works

Every valid answer is a simple path in the grid, and the DFS builds each simple path one step at a time: it extends the current path by every legal move, then removes the cell again, so the state is the same before and after each try. A path that reaches the destination is recorded and the search backs out. Because the moves are tried in alphabetical order, of any two answers the one with the smaller letter at their first difference is found first, which is the lexicographic order.

## Code Snippet (Brute Force)

```python
from typing import List


class Solution:
    def ratInMaze(self, maze: List[List[int]]) -> List[str]:
        n = len(maze)
        if maze[0][0] == 0 or maze[n - 1][n - 1] == 0:
            return []
        paths = []
        stack = [(0, 0, "", frozenset([(0, 0)]))]  # row, col, moves so far, cells used
        while stack:
            r, c, path, used = stack.pop()
            if (r, c) == (n - 1, n - 1):
                paths.append(path)
                continue
            for ch, dr, dc in (("U", -1, 0), ("D", 1, 0), ("L", 0, -1), ("R", 0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and maze[nr][nc] == 1 and (nr, nc) not in used:
                    stack.append((nr, nc, path + ch, used | {(nr, nc)}))
        return sorted(paths)
```

## Code Snippet (Optimized)

```python
from typing import List


class Solution:
    def ratInMaze(self, maze: List[List[int]]) -> List[str]:
        n = len(maze)
        if maze[0][0] == 0 or maze[n - 1][n - 1] == 0:
            return []
        moves = [("D", 1, 0), ("L", 0, -1), ("R", 0, 1), ("U", -1, 0)]  # alphabetical: output is sorted
        seen = [[False] * n for _ in range(n)]
        paths, path = [], []

        def walk(r, c):
            if r == n - 1 and c == n - 1:
                paths.append("".join(path))
                return
            seen[r][c] = True
            for ch, dr, dc in moves:
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and maze[nr][nc] == 1 and not seen[nr][nc]:
                    path.append(ch)
                    walk(nr, nc)
                    path.pop()
            seen[r][c] = False  # undo, so other paths may use this cell

        walk(0, 0)
        return paths
```

## Code, line by line

**In words:** Try all ways through the maze with recursion. Mark the current cell as used, so the path never crosses itself, and go to every open neighbor that is not used. When the last cell is reached, store the moves made so far. After all four directions have been tried, remove the mark again, because another path may use this cell. The moves are tried in alphabetical order, so the paths are found already sorted.

Uses the [Backtracking template](../Backtracking/README.md#template) (block C). Every line is explained here.

**Optimized solution**

| Line | Why it is written this way |
|---|---|
| `n = len(maze)` | The maze has `n` rows and `n` columns. |
| `if maze[0][0] == 0 or maze[n - 1][n - 1] == 0:` | A blocked start or end means no path. Return `[]` before the walk, otherwise a path could be recorded through a wall. |
| `return []` | No path can exist. |
| `return` | The path ends here. |
| `moves = [("D", 1, 0), ("L", 0, -1), ("R", 0, 1), ("U", -1, 0)]` | Letters in alphabetical order. The DFS tries the smaller letter first, so paths are found already sorted and no sort is needed at the end. |
| `seen = [[False] * n for _ in range(n)]` | Cells on the current path only, not every cell ever visited: another path may use the same cell later. The comprehension makes separate rows. |
| `paths, path = [], []` | The finished paths, and the moves of the current one. |
| `if r == n - 1 and c == n - 1:` | The last cell has been reached. |
| `paths.append("".join(path))` | Store the moves as a string. Later changes to the list cannot change it. |
| `seen[r][c] = True` | The choose step: mark this cell as on the path before trying moves, so no neighbour can step back onto it. |
| `for ch, dr, dc in moves:` | Try all four directions. |
| `nr, nc = r + dr, c + dc` | The cell in this direction. |
| `if 0 <= nr < n and 0 <= nc < n and maze[nr][nc] == 1 and not seen[nr][nc]:` | The pruning check before stepping. Bounds come first, so a negative index never wraps around. Then the cell must be open and not already on the path. |
| `path.append(ch)` | The move now belongs to the path. |
| `walk(nr, nc)` | Try every way from that cell. |
| `path.pop()` | Every `append` has exactly one `pop`, right after the recursive call returns. This puts `path` back as it was before the move. |
| `seen[r][c] = False` | The un-choose step, after all four moves were tried. Once the walk leaves this cell, other paths may pass through it again. Forget it and answers go missing. |
| `walk(0, 0)` | Begin in the first cell. |
| `return paths` | All paths in alphabetical order. |

**Brute force**

| Line | Why it is written this way |
|---|---|
| `stack = [(0, 0, "", frozenset([(0, 0)]))]` | Each stack entry carries its own path string and its own set of used cells, so branches cannot affect each other. That is why no undo is needed, but memory grows with the number of paths. |
| `used \| {(nr, nc)}` | A new set for each branch: the old cells plus the new one. Changing the shared set would leak one branch into another. |
| `return sorted(paths)` | A stack pops branches in an order that mixes the moves, so the answers arrive unsorted. The optimized version avoids this by trying moves alphabetically. |

## Dry Run

`maze = [[1, 0, 0, 0], [1, 1, 0, 1], [1, 1, 0, 0], [0, 1, 1, 1]]`; the first path found (cells are `(row, col)`):

| at | move tried | what happens |
|---|---|---|
| `(0, 0)` | `D` | go to `(1, 0)` |
| `(1, 0)` | `D` | go to `(2, 0)` |
| `(2, 0)` | `D` | `(3, 0)` is blocked |
| `(2, 0)` | `L`, `R` | `L` leaves the grid; `R` goes to `(2, 1)` |
| `(2, 1)` | `D` | go to `(3, 1)` |
| `(3, 1)` | `D`, `L`, `R` | `D` leaves the grid, `L` is blocked, `R` goes to `(3, 2)` |
| `(3, 2)` | `R` | go to `(3, 3)`: record `DDRDRR` |

Backing out to `(1, 0)`, the move `R` leads to `(1, 1)`, and then `D`, `D`, `R`, `R` records `DRDDRR`. Every other branch ends at a blocked cell, the grid edge, or a cell already on the path.

## Bugs to Watch

> [!WARNING]
> * Clear the cell when you back out (`seen[r][c] = False`); without it only the first path is ever found.
> * Return as soon as the destination is reached, before marking or expanding it.
> * Check the start and end cells first: a blocked start must give `[]`, not a crash or a path.
> * Move order matters for the output: `D, L, R, U`. The common `U, D, L, R` order gives unsorted results, and you would have to sort at the end.
> * Join the move letters with `"".join(path)` only when recording; the list is shared and mutated.

## Test Cases

* Example: `maze = [[1, 0, 0, 0], [1, 1, 0, 1], [1, 1, 0, 0], [0, 1, 1, 1]]` → `["DDRDRR", "DRDDRR"]`
* Destination blocked: `maze = [[1, 0], [1, 0]]` → `[]`
* Start blocked: `maze = [[0, 1], [1, 1]]` → `[]`
* Open `2 × 2`: `maze = [[1, 1], [1, 1]]` → `["DR", "RD"]`
* A path that must go up: `maze = [[1, 0, 0, 0], [1, 1, 1, 0], [1, 1, 1, 0], [0, 0, 1, 1]]` → `["DDRRDR", "DDRURDDR", "DRDRDR", "DRRDDR"]`
* A single corridor: `maze = [[1, 0, 1], [1, 1, 1], [0, 0, 1]]` → `["DRRD"]`
* All open, `3 × 3` → 12 paths; `4 × 4` → 184; `5 × 5` → 8512

## Clarifying Questions

* Start or end blocked? → Return `[]`.
* Order of the output? → Lexicographic: `D < L < R < U`. Trying the moves in that order makes the DFS emit them already sorted.
* May a path pass through the destination and carry on? → No: a path ends the first time it reaches the destination (it could not come back, since cells cannot repeat).
* Are all four directions allowed? → Yes, here; the classic textbook version allows only down and right.

## Follow-ups & Variations

* Only down and right (the classic version)? → Drop `L` and `U`; no `seen` grid is needed, and counting paths becomes a simple DP.
* Just one path, or the shortest? → BFS with parents for the shortest; the same DFS stopped at the first hit for any path.
* The cell value is how many steps the rat may jump (GFG's "Rat in a Maze Problem - II")? → Same search, with `maze[r][c]` as the step range per move.
* Larger grids? → The enumeration is exponential in the answer size; for existence only, use BFS.

## Related

* [79. Word Search](../Backtracking/79.Word_Search.md): the same mark, recurse, unmark loop on a grid
* [200. Number of Islands](../Graphs/200.Number_of_Islands.md): grid DFS without the undo
* [51. N-Queens](../Backtracking/51.N-Queens.md): the same backtracking skeleton on another board
* [GFG 6. M-Coloring Problem](GFG06.M-Coloring_Problem.md): backtracking on a graph
