---
difficulty: Medium
tags: [backtracking, graph-dfs]
---

# GFG 6. M-Coloring Problem

**Link:** [GeeksforGeeks: M-Coloring Problem](https://www.geeksforgeeks.org/problems/m-coloring-problem-1587115620/1)
**Sheets:** Striver A2Z, Apna College 375, Arsh Goyal, Love Babbar 450

## Problem Statement

An undirected graph has `V` vertices numbered `0..V-1`, given as an adjacency list `adj`. Decide whether its vertices can be colored with at most `m` colors so that no two adjacent vertices share a color. The graph may be disconnected. Return `True` or `False`; the coloring itself is not asked for.

* **Example:** `adj = [[1, 3, 2], [0, 3], [3, 0], [1, 2, 0]], m = 3` → `True` (colors `1, 2, 2, 3`); a triangle `[[1, 2], [0, 2], [0, 1]]` with `m = 2` → `False`
* **Constraints:** `V ≤ 10`, `1 ≤ m ≤ V`. GFG expects `O(V · m^V)` time and `O(V)` space.
* **Signature:** `graphColoring(self, adj, m)`, GFG's current Python name and arguments (an adjacency list and `m`; the classic textbook version takes an adjacency matrix instead).

## Recognition Signal

> [!TIP]
> "Can this be assigned with some rule between neighbors" and `V ≤ 10` → place one vertex at a time, try each allowed color, undo on failure: backtracking.

## Approach Ladder

| Step | Idea | Time | Space |
|---|---|---|---|
| Brute force | Try all `m^V` assignments and test every edge. | O(m^V · E) | O(V + E) for the edge list |
| Better | Backtracking: color vertices in order and skip colors used by already colored neighbors, so a bad prefix dies early. | O(V · m^V) | O(V + E) for the adjacency lists |
| Optimal | The same, but vertex `u` may open at most one new color (`1..used + 1`), because colors are interchangeable. | O(V · Bell(V)) | O(V + E) for the adjacency lists |

`Bell(10) = 115975`, so for `V ≤ 10` the pruned search is small however large `m` is.

## How It Works

**Backtracking** gives the vertices their colors one after another. Before a color is used, look at the neighbors that already have one. If a neighbor has the same color, this choice can never work, so nothing after it is tried. The brute force notices such a mistake only when all vertices have a color. If no color fits, go back and change the vertex before. The optimized solution also avoids trying the same picture with exchanged colors.

**Optimized solution.** Color the vertices one after another. For each vertex, find out which colors its neighbors already have, and try only the others. If a color works, go on with the next vertex. If a later vertex cannot be colored at all, take the color back and try the next one. Colors that have not been used yet are all equivalent, so it is enough to try one new color. When every vertex has a color, the answer is yes.

## Code Snippet (Brute Force)

```python
from itertools import product
from typing import List


class Solution:
    def graphColoring(self, adj: List[List[int]], m: int) -> bool:
        edges = [(u, w) for u, row in enumerate(adj) for w in row]
        for colors in product(range(m), repeat=len(adj)):
            if all(colors[u] != colors[w] for u, w in edges):
                return True
        return False
```

## Code Snippet (Backtracking)

```python
from typing import List


class Solution:
    def graphColoring(self, adj: List[List[int]], m: int) -> bool:
        near = [set(row) for row in adj]
        for u, row in enumerate(adj):
            for v in row:
                near[v].add(u)  # an edge may be listed on one side only
        colors = [-1] * len(adj)  # -1: no color yet

        def paint(u: int) -> bool:
            if u == len(adj):
                return True
            for color in range(m):
                if all(v != u and colors[v] != color for v in near[u]):
                    colors[u] = color
                    if paint(u + 1):
                        return True
            colors[u] = -1
            return False

        return paint(0)
```

## Code Snippet (Optimized)

```python
from typing import List


class Solution:
    def graphColoring(self, adj: List[List[int]], m: int) -> bool:
        v = len(adj)
        nbrs = [set(row) for row in adj]
        for u, row in enumerate(adj):  # treat every edge as two-way
            for w in row:
                nbrs[w].add(u)
        if any(u in nbrs[u] for u in range(v)):  # a self-loop can never be colored
            return False
        color = [0] * v  # 0 = not colored yet; colors are 1..m

        def place(u, used):  # used = how many distinct colors appear so far
            if u == v:
                return True
            banned = {color[w] for w in nbrs[u]}
            for c in range(1, min(m, used + 1) + 1):  # at most one brand-new color
                if c not in banned:
                    color[u] = c
                    if place(u + 1, max(used, c)):
                        return True
                    color[u] = 0
            return False

        return place(0, 0)
```

## Code, line by line

**Brute force**

| Line | Why it is written this way |
|---|---|
| `for colors in product(range(m), repeat=len(adj)):` | Every assignment of `m` colors to the vertices, `m^V` of them. `repeat=len(adj)` gives one color slot per vertex. |
| `if all(colors[u] != colors[w] for u, w in edges):` | An assignment is valid when the two ends of every edge differ. Even one equal pair rejects it. |
| `return False` | Only reached after every assignment has failed, so no coloring with `m` colors exists. |

**Backtracking**

| Line | Why it is written this way |
|---|---|
| `near = [set(row) for row in adj]` | The neighbors of each vertex. |
| `for u, row in enumerate(adj):` | Go through every edge of the input. |
| `for v in row:` | v is a neighbor of u. |
| `near[v].add(u)` | So u is a neighbor of v too, even if the input lists the edge only once. |
| `colors = [-1] * len(adj)` | One entry for each vertex. |
| `if u == len(adj):` | Every vertex has a color that fits. |
| `return True` | One valid coloring is enough. |
| `for color in range(m):` | Try every color for this vertex. |
| `if all(v != u and colors[v] != color for v in near[u]):` | No neighbor has this color; a vertex that is its own neighbor can never get one. |
| `colors[u] = color` | Choose it for now. |
| `if paint(u + 1):` | Can all later vertices be colored? |
| `colors[u] = -1` | No color worked, so take it away again before going back. |
| `return False` | An earlier vertex must change its color. |
| `return paint(0)` | Begin with the first vertex. |

**Optimized solution**

| Line | Why it is written this way |
|---|---|
| `v = len(adj)` | The number of vertices. |
| `nbrs = [set(row) for row in adj]` | The neighbors of each vertex, as sets. |
| `for u, row in enumerate(adj):` | Go through all edges once more. |
| `for w in row:` | `u` has an edge to `w`. |
| `nbrs[w].add(u)` | Edges may be listed one way only, but two adjacent vertices must differ either way round. Adding the reverse edge makes the sets symmetric, so a clash is found whichever of the two is colored second. |
| `if any(u in nbrs[u] for u in range(v)):` | A vertex joined to itself can never differ from itself, so no coloring exists. Return False before any search. |
| `return False` | So the answer is no before any search. |
| `color = [0] * v` | The color of each vertex. 0 means that it has none yet; the real colors are 1 to `m`. |
| `if u == v:` | Every vertex has got a color. |
| `return True` | A complete coloring has been found. |
| `banned = {color[w] for w in nbrs[u]}` | The colors that the neighbors already have. A neighbor without a color adds 0, which is never tried. |
| `for c in range(1, min(m, used + 1) + 1):` | Only colors 1 up to `used + 1`, and never above `m`. A brand-new color is interchangeable with any other unused color, so trying one of them is enough. The final `+ 1` is because `range` excludes its end. |
| `if c not in banned:` | No neighbor has this color. |
| `color[u] = c` | Try this color for the vertex. |
| `if place(u + 1, max(used, c)):` | Can all later vertices be colored as well? The number of used colors only grows if `c` is a new one. |
| `color[u] = 0` | It did not work out, so take the color back before the next try. |
| `return place(0, 0)` | Start at vertex 0 with no colors used yet. |

## Dry Run

`adj = [[1, 3, 2], [0, 3], [3, 0], [1, 2, 0]]`, `m = 3` (`used` is how many colors appear so far):

| vertex | colored neighbors' colors | allowed range | pick |
|---|---|---|---|
| 0 | none | `1..1` | 1 |
| 1 | `{1}` (from 0) | `1..2` | 2 |
| 2 | `{1}` (from 0; vertex 3 is not colored yet) | `1..3` | 2 |
| 3 | `{2, 2, 1}` | `1..3` | 3 |

All four placed, so `True`. For the triangle with `m = 2`: vertices `0, 1` get `1, 2`; vertex `2` sees `{1, 2}` and has no color; vertex `1` has nothing left to try, vertex `0` can only be `1` (range `1..1`), so the answer is `False`.

## Bugs to Watch

> [!WARNING]
> * Reset `color[u] = 0` after a failed branch; a stale color blocks later attempts.
> * Read neighbors from the symmetrized sets: a one-way adjacency list would let a later vertex ignore an earlier one.
> * Pass `max(used, c)` down, not `used + 1`; otherwise the range grows even when an old color was reused.
> * Color every vertex in `0..V-1`, not only those reachable from vertex `0`.
> * A neighbor that is not colored yet reads `0`, which no color in `1..m` equals, so it never blocks anything.

## Test Cases

* Example: `adj = [[1, 3, 2], [0, 3], [3, 0], [1, 2, 0]]`, `m = 3` → `true`
* Triangle, two colors: `adj = [[1, 2], [0, 2], [0, 1]]`, `m = 2` → `false`
* Triangle, three colors: `adj = [[1, 2], [0, 2], [0, 1]]`, `m = 3` → `true`
* One vertex: `adj = [[]]`, `m = 1` → `true`
* No edges: `adj = [[], [], []]`, `m = 1` → `true`
* Odd cycle (`C5`), two colors: `adj = [[1, 4], [0, 2], [1, 3], [2, 4], [3, 0]]`, `m = 2` → `false`
* Odd cycle (`C5`), three colors: `adj = [[1, 4], [0, 2], [1, 3], [2, 4], [3, 0]]`, `m = 3` → `true`
* Disconnected, a triangle plus an isolated vertex: `adj = [[1, 2], [0, 2], [0, 1], []]`, `m = 3` → `true`

## Clarifying Questions

* Is `adj` symmetric? → For an undirected graph it should be; the code symmetrizes it anyway.
* Disconnected graph? → Allowed; loop over all vertices in order, not a DFS from vertex `0`.
* Self-loop? → A vertex adjacent to itself can never be colored; the code returns `False` for it.
* Must all `m` colors be used? → No, "at most `m`".

## Follow-ups & Variations

* Return the coloring? → Keep the `color` array when `place` returns `True`.
* Fewest colors (the chromatic number)? → Try `m = 1, 2, 3, ...` until it works.
* Exactly two colors? → Just a bipartite check: BFS or DFS in `O(V + E)`, as in 785 and 886.
* Bigger graphs? → The problem is [NP-hard](../Interview_Prep/Complexity.md#p-np-and-np-hard) for `m ≥ 3`; real tools use heuristics such as DSATUR (color the most constrained vertex first).

## Related

* [785. Is Graph Bipartite?](../Graphs/785.Is_Graph_Bipartite.md): `m = 2`, solved in linear time
* [886. Possible Bipartition](../Graphs/886.Possible_Bipartition.md): the same two-coloring idea
* [51. N-Queens](../Backtracking/51.N-Queens.md): the same place, check, recurse, undo skeleton
* [37. Sudoku Solver](../Backtracking/37.Sudoku_Solver.md): coloring with row, column and box constraints
