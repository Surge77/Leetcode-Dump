# Graphs: BFS, DFS & Topological Sort

Explore nodes with BFS (shortest path in unweighted graphs) or DFS (components, cycles), on explicit edges or a grid; topological sort orders dependencies. Cue: islands, flood fill, prerequisites, word ladders.

## Recognise it

* Islands, regions, flood fill, "rotting oranges": a grid is a graph.
* Connected components, cycle detection, bipartite checks, clone a graph.
* Shortest path when every edge costs the same: BFS.
* Prerequisites and build orders: **topological sort**.

## Core idea

BFS explores level by level (shortest paths in unweighted graphs; multi-source BFS starts from all sources at once). DFS goes deep (components, cycles). Kahn's algorithm repeatedly removes nodes with in-degree 0; if some remain, there's a cycle.

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. BFS over a grid (Number of Islands)

```python
from collections import deque


def num_islands(grid):
    rows, cols, seen, count = len(grid), len(grid[0]), set(), 0  # (1)
    for r in range(rows):  # (2)
        for c in range(cols):
            if grid[r][c] == "1" and (r, c) not in seen:  # (3)
                count += 1  # (4)
                q = deque([(r, c)])  # (5)
                seen.add((r, c))
                while q:  # (6)
                    i, j = q.popleft()
                    for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):  # (7)
                        if not (0 <= ni < rows and 0 <= nj < cols):  # (8)
                            continue
                        if grid[ni][nj] == "1" and (ni, nj) not in seen:  # (9)
                            seen.add((ni, nj))  # (10)
                            q.append((ni, nj))
    return count


assert num_islands(["110", "010", "001"]) == 2
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Grid size, visited set, answer | Each cell is a node; `seen` stops a cell from being processed twice. |
| 2 | Scan every cell | An island can start anywhere; the scan finds every one. |
| 3 | Land that no earlier BFS reached | It belongs to an island not counted yet. |
| 4 | Count it now | The BFS below marks the rest of this island, so the scan will not count it again. |
| 5 | Start the BFS from this cell, marked | Mark when a cell **enters** the queue, never later. |
| 6 | Process cells until the island is exhausted | `popleft` gives first in, first out: level by level. |
| 7 | The four neighbours | The neighbour rule is the only grid-specific line; diagonals would add four more pairs. |
| 8 | Skip cells off the grid | Check bounds **before** indexing `grid`; otherwise -1 wraps around in Python. |
| 9 | Unvisited land joins this island | |
| 10 | Mark on enqueue | Marking on dequeue lets the same cell enter the queue from several neighbours. |

Trace on `["110", "010", "001"]`:

| step | event | queue after | count |
|---|---|---|---|
| 1 | scan finds new land (0,0) | [(0,0)] | 1 |
| 2 | pop (0,0), add (0,1) | [(0,1)] | 1 |
| 3 | pop (0,1), add (1,1) | [(1,1)] | 1 |
| 4 | pop (1,1), no new land | [] | 1 |
| 5 | scan skips (0,1), (1,1): already seen; finds new land (2,2) | [(2,2)] | 2 |
| 6 | pop (2,2), no new land | [] | **2** |

### B. Topological sort (Kahn's algorithm)

```python
from collections import deque


def topo_order(n, edges):  # (a, b) means a must come before b; [] if there is a cycle
    adj, indegree = [[] for _ in range(n)], [0] * n  # (1)
    for a, b in edges:  # (2)
        adj[a].append(b)
        indegree[b] += 1
    q = deque(i for i in range(n) if indegree[i] == 0)  # (3)
    order = []
    while q:  # (4)
        u = q.popleft()
        order.append(u)
        for v in adj[u]:  # (5)
            indegree[v] -= 1
            if indegree[v] == 0:  # (6)
                q.append(v)
    return order if len(order) == n else []  # (7)


assert topo_order(4, [(0, 1), (0, 2), (1, 3), (2, 3)]) == [0, 1, 2, 3]
assert topo_order(3, [(0, 1), (1, 2)]) == [0, 1, 2] and topo_order(2, [(0, 1), (1, 0)]) == []
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Adjacency list and in-degree per node | `indegree[v]` = how many nodes must still come before `v`. |
| 2 | Build both from the edge list | Edge `a → b`: `b` waits for `a`. |
| 3 | Start with nodes that wait for nothing | They can go first, in any order. |
| 4 | Take a ready node and place it next | Everything it waited for is already in `order`. |
| 5 | `u` is placed: its successors wait for one fewer | |
| 6 | Nothing left to wait for: ready | Each node enters the queue exactly once, when its last prerequisite is placed. |
| 7 | Some nodes never became ready: a cycle | Nodes on a cycle wait for each other forever, so they never reach in-degree 0. |

Trace, edges `0→1, 0→2, 1→3, 2→3`: in-degrees `[0, 1, 1, 2]`, queue `[0]` → place 0 (1 and 2 become ready) → place 1 (3 waits for 1 more) → place 2 (3 ready) → place 3: **[0, 1, 2, 3]**.

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| What a node is | A: line 1 | a cell, a course, a word, a lock combination |
| Neighbours | A: line 7 | 4 directions, adjacency list, words one letter apart |
| Start | A: line 5 | one source; **all** sources at once (Rotting Oranges, 01 Matrix) |
| What to record | A: lines 4, 10 | a count, a distance per level (process `len(q)` items per round), a parent |
| Order constraints | B | prerequisites, build order, alien dictionary |

## Pitfalls

* Mark visited when you **enqueue**; marking on dequeue lets a node enter the queue many times.
* Recursive DFS on a 10⁵-cell grid overflows Python's stack: use BFS or an explicit stack.
* Directed cycle detection needs three colours (unvisited, in progress, done), not just a visited set.

<!-- generated:ladder -->

### Problems, easiest first (30: 1 easy, 23 medium, 6 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 733 | [Flood Fill](733.Flood_Fill.md) | Easy | grid-graph, graph-dfs | A2Z G169 | Review |
| 130 | [Surrounded Regions](130.Surrounded_Regions.md) | Medium | graph-dfs, grid-graph, matrix | N150 TI150 A2Z | Review |
| 133 | [Clone Graph](133.Clone_Graph.md) | Medium | graph-bfs, hashing | N150 TI150 G169 | Review |
| 200 | [Number of Islands](200.Number_of_Islands.md) | Medium | grid-graph, graph-bfs | N150 TI150 A2Z G169 | Re-check |
| 207 | [Course Schedule](207.Course_Schedule.md) | Medium | topological-sort, graph-bfs | N150 TI150 A2Z G169 | Review |
| 210 | [Course Schedule II](210.Course_Schedule_II.md) | Medium | topological-sort, graph-bfs | N150 TI150 A2Z G169 | Review |
| 286 | [Walls and Gates](286.Walls_and_Gates.md) | Medium | grid-graph, graph-bfs | N150 | Review |
| 310 | [Minimum Height Trees](310.Minimum_Height_Trees.md) | Medium | topological-sort, graph-bfs | G169 | Review |
| 417 | [Pacific Atlantic Water Flow](417.Pacific_Atlantic_Water_Flow.md) | Medium | grid-graph, graph-bfs | N150 G169 | Review |
| 433 | [Minimum Genetic Mutation](433.Minimum_Genetic_Mutation.md) | Medium | graph-bfs, strings | TI150 | Review |
| 542 | [01 Matrix](542.01_Matrix.md) | Medium | grid-graph, graph-bfs | A2Z G169 | Review |
| 547 | [Number of Provinces](547.Number_of_Provinces.md) | Medium | graph-dfs, union-find | A2Z LC75 | Review |
| 695 | [Max Area of Island](695.Max_Area_of_Island.md) | Medium | grid-graph, graph-dfs | N150 | Review |
| 785 | [Is Graph Bipartite?](785.Is_Graph_Bipartite.md) | Medium | graph-bfs | A2Z | Review |
| 802 | [Find Eventual Safe States](802.Find_Eventual_Safe_States.md) | Medium | topological-sort, graph-bfs | A2Z | Review |
| 841 | [Keys and Rooms](841.Keys_and_Rooms.md) | Medium | graph-dfs | LC75 | Review |
| 886 | [Possible Bipartition](886.Possible_Bipartition.md) | Medium | graph-bfs |  | Review |
| 909 | [Snakes and Ladders](909.Snakes_and_Ladders.md) | Medium | graph-bfs, matrix | TI150 | Review |
| 994 | [Rotting Oranges](994.Rotting_Oranges.md) | Medium | grid-graph, graph-bfs | N150 A2Z G169 LC75 | Review |
| 1020 | [Number of Enclaves](1020.Number_of_Enclaves.md) | Medium | grid-graph, graph-dfs | A2Z | Review |
| 1197 | [Minimum Knight Moves](1197.Minimum_Knight_Moves.md) | Medium | graph-bfs | G169 | Review |
| 1466 | [Reorder Routes to Make All Paths Lead to the City Zero](1466.Reorder_Routes_to_Make_All_Paths_Lead_to_the_City_Zero.md) | Medium | graph-bfs | LC75 | Review |
| 1730 | [Shortest Path to Get Food](1730.Shortest_Path_to_Get_Food.md) | Medium | grid-graph, graph-bfs | G169 | Review |
| 1926 | [Nearest Exit from Entrance in Maze](1926.Nearest_Exit_from_Entrance_in_Maze.md) | Medium | grid-graph, graph-bfs | LC75 | Review |
| 126 | [Word Ladder II](126.Word_Ladder_II.md) | Hard | graph-bfs, backtracking, hashing | A2Z | Review |
| 127 | [Word Ladder](127.Word_Ladder.md) | Hard | graph-bfs, hashing | N150 TI150 A2Z G169 | Review |
| 269 | [Alien Dictionary](269.Alien_Dictionary.md) | Hard | topological-sort, strings | N150 G169 | Review |
| 815 | [Bus Routes](815.Bus_Routes.md) | Hard | graph-bfs, hashing | G169 | Review |
| 827 | [Making A Large Island](827.Making_A_Large_Island.md) | Hard | grid-graph, graph-dfs, hashing | A2Z | Review |
| 1857 | [Largest Color Value in a Directed Graph](1857.Largest_Color_Value_in_a_Directed_Graph.md) | Hard | topological-sort, dp-1d |  | Review |

### Same pattern, filed elsewhere (11)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 45 | [Jump Game II](../Greedy/45.Jump_Game_II.md) | Medium | Greedy | Review |
| 79 | [Word Search](../Backtracking/79.Word_Search.md) | Medium | Backtracking | Review |
| 863 | [All Nodes Distance K in Binary Tree](../Trees/863.All_Nodes_Distance_K_in_Binary_Tree.md) | Medium | Trees | Review |
| 2385 | [Amount of Time for Binary Tree to Be Infected](../Trees/2385.Amount_of_Time_for_Binary_Tree_to_Be_Infected.md) | Medium | Trees | Review |
| 212 | [Word Search II](../Trie/212.Word_Search_II.md) | Hard | Trie | Review |
| 301 | [Remove Invalid Parentheses](../Backtracking/301.Remove_Invalid_Parentheses.md) | Hard | Backtracking | Review |
| 329 | [Longest Increasing Path in a Matrix](../DP_Grid_and_Strings/329.Longest_Increasing_Path_in_a_Matrix.md) | Hard | DP Grid and Strings | Review |
| 847 | [Shortest Path Visiting All Nodes](../DP_Advanced/847.Shortest_Path_Visiting_All_Nodes.md) | Hard | DP Advanced | Review |
| 1192 | [Critical Connections in a Network](../Graph_Advanced/1192.Critical_Connections_in_a_Network.md) | Hard | Graph Advanced | Review |
| 1368 | [Minimum Cost to Make at Least One Valid Path in a Grid](../Graph_Shortest_Path/1368.Minimum_Cost_to_Make_at_Least_One_Valid_Path_in_a_Grid.md) | Hard | Graph Shortest Path | Review |
| 2360 | [Longest Cycle in a Graph](../Graph_Advanced/2360.Longest_Cycle_in_a_Graph.md) | Hard | Graph Advanced | Review |

<!-- /generated:ladder -->
