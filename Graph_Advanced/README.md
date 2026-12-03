# Union-Find, MST & Advanced Graphs

Union-Find for dynamic connectivity, Kruskal or Prim for minimum spanning trees, Tarjan for bridges and articulation points, Eulerian paths. Cue: "connect everything cheaply", "critical connection", merging groups.

## Recognise it

* Merging groups as edges arrive: "accounts merge", "redundant connection", "number of provinces": **Union-Find**.
* "Connect all points with minimum total cost": a **minimum spanning tree** (Kruskal = sort edges + union-find).
* "Critical connections" (bridges) and cut vertices: Tarjan's low-link.
* "Use every edge once" (itinerary): an Eulerian path (Hierholzer).

## Core idea

Union-Find keeps a forest of sets; with path compression and union by size each operation is effectively O(1) (inverse Ackermann). Kruskal adds edges in increasing weight, skipping any that would close a cycle.

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. Union-find (Number of Connected Components)

```python
def count_components(n, edges):
    parent, size = list(range(n)), [1] * n  # (1)

    def find(x):  # (2)
        while parent[x] != x:
            parent[x] = parent[parent[x]]  # (3)
            x = parent[x]
        return x

    components = n  # (4)
    for a, b in edges:
        ra, rb = find(a), find(b)  # (5)
        if ra == rb:  # (6)
            continue
        if size[ra] < size[rb]:  # (7)
            ra, rb = rb, ra
        parent[rb] = ra  # (8)
        size[ra] += size[rb]  # (9)
        components -= 1  # (10)
    return components


assert count_components(5, [(0, 1), (1, 2), (3, 4)]) == 2
assert count_components(5, [(0, 1), (2, 3), (1, 3), (4, 3)]) == 1
assert count_components(3, [(0, 1), (1, 0), (0, 1)]) == 2
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Every node is the root of its own one-node tree | `parent[x] == x` marks a root; `size[r]` is how many nodes hang under root `r`. |
| 2 | `find`: walk up to the root of `x`'s tree | Two nodes are in the same group exactly when their roots are equal. Compare roots, never raw `parent[...]`, which may be an interior node. |
| 3 | Path halving: point `x` at its grandparent on the way up | Every later `find` on this branch is shorter. A loop instead of recursion, so a long chain cannot overflow Python's stack. |
| 4 | One group per node at the start | Each successful merge removes one group, so the count is kept by subtraction, never recomputed. |
| 5 | Roots of both endpoints | Union works on roots: find both before changing anything. |
| 6 | Same root: the edge joins nothing | Merging a root with itself would add its size to itself and miscount `components`. In Redundant Connection and Graph Valid Tree this exact test is the answer: the edge closes a cycle. |
| 7 | Make `ra` the larger tree | Hanging the larger tree under the smaller one makes paths longer; smaller under larger keeps depth at most log n. |
| 8 | Hang the smaller root under the larger | One pointer write merges the two groups. |
| 9 | The merged group's size | Only a root's size is read, and `rb` is no longer a root, so only `ra` needs updating. |
| 10 | One group fewer | `components` is the answer here; Graph Valid Tree checks it is 1 after exactly `n - 1` edges. |

### Trace: `n = 5`, edges `(0,1) (2,3) (1,3) (4,3)`

| edge | roots `ra`, `rb` | action | `parent` after | `components` |
|---|---|---|---|---|
| start | | | `[0,1,2,3,4]` | 5 |
| (0,1) | 0, 1 | sizes tie: 1 goes under 0 | `[0,0,2,3,4]` | 4 |
| (2,3) | 2, 3 | sizes tie: 3 goes under 2 | `[0,0,2,2,4]` | 3 |
| (1,3) | 0, 2 | sizes tie: 2 goes under 0 | `[0,0,0,2,4]` | 2 |
| (4,3) | 4, 0 | `find(3)` halves: `parent[3]` 2 becomes 0. Size 1 < 4, so swap: 4 goes under 0 | `[0,0,0,0,0]` | **1** |

### B. Kruskal's minimum spanning tree (Min Cost to Connect All Points)

```python
def mst_cost(n, edges):  # edges are (weight, u, v); -1 if the graph is not connected
    parent = list(range(n))

    def find(x):  # the same find as in A
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    total = used = 0  # (1)
    for w, u, v in sorted(edges):  # (2)
        ru, rv = find(u), find(v)
        if ru != rv:  # (3)
            parent[ru] = rv  # (4)
            total += w  # (5)
            used += 1
            if used == n - 1:  # (6)
                break
    return total if used == n - 1 else -1  # (7)


assert mst_cost(4, [(1, 0, 1), (2, 1, 2), (3, 0, 2), (4, 2, 3)]) == 7
assert mst_cost(4, [(1, 0, 1), (4, 1, 2), (3, 0, 2), (2, 2, 3), (5, 1, 3)]) == 6
assert mst_cost(3, [(1, 0, 1)]) == -1 and mst_cost(1, []) == 0
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Weight taken so far, edges taken so far | `used` says when the tree is complete and whether the graph was connected at all. |
| 2 | Cheapest edge first | Tuples start with the weight, so plain `sorted` orders by weight. Cheapest-first is what makes greedy safe: an edge that joins two groups is never worse than a later edge that would join the same two. |
| 3 | Take only edges that join two separate groups | An edge inside a group would close a cycle, and a spanning tree has none. |
| 4 | Merge the groups | No sizes here: each edge is looked at once, and path halving alone keeps `find` short. Use A's size rule if you also run many queries. |
| 5 | Pay for the edge | |
| 6 | `n - 1` edges form a spanning tree: stop | The remaining, more expensive edges cannot improve it, so skip the rest of the sort order. |
| 7 | Fewer than `n - 1` edges: some node was never reached | Returning `total` there would report a cost for a graph that cannot be connected. |

### Trace: `n = 4`, edges `(1,0,1) (2,1,2) (3,0,2) (4,2,3)`

| edge (w, u, v) | different groups? | action | `total` | `used` |
|---|---|---|---|---|
| (1,0,1) | yes | take | 1 | 1 |
| (2,1,2) | yes | take | 3 | 2 |
| (3,0,2) | no: 0, 1, 2 are already one group | skip: it would close a cycle | 3 | 2 |
| (4,2,3) | yes | take; `used == n - 1`, stop | **7** | 3 |

### C. Bridges with Tarjan's low-link (Critical Connections in a Network)

```python
def bridges(n, edges):
    adj = [[] for _ in range(n)]
    for eid, (u, v) in enumerate(edges):  # (1)
        adj[u].append((v, eid))
        adj[v].append((u, eid))
    disc, low, timer, found = [-1] * n, [0] * n, 0, []  # (2)
    for root in range(n):
        if disc[root] != -1:
            continue
        disc[root] = low[root] = timer  # (3)
        timer += 1
        stack = [(root, -1, 0)]  # (4)
        while stack:
            u, enter, i = stack[-1]
            if i < len(adj[u]):  # (5)
                stack[-1] = (u, enter, i + 1)  # (6)
                v, eid = adj[u][i]
                if eid == enter:  # (7)
                    continue
                if disc[v] == -1:  # (8)
                    disc[v] = low[v] = timer
                    timer += 1
                    stack.append((v, eid, 0))
                else:  # (9)
                    low[u] = min(low[u], disc[v])
            else:  # (10)
                stack.pop()
                if stack:
                    p = stack[-1][0]
                    low[p] = min(low[p], low[u])  # (11)
                    if low[u] > disc[p]:  # (12)
                        found.append([p, u])
    return found


assert bridges(4, [(0, 1), (1, 2), (2, 0), (1, 3)]) == [[1, 3]]
assert sorted(bridges(3, [(0, 1), (1, 2)])) == [[0, 1], [1, 2]]
assert bridges(2, [(0, 1), (0, 1)]) == []
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Adjacency list whose entries carry the edge's id | Line 7 must skip the exact edge we arrived by. Skipping by parent node would also skip a parallel edge back to the parent, and a doubled cable is not a bridge. |
| 2 | `disc[u]`: when `u` was first reached; `low[u]`: the earliest `disc` reachable from `u`'s subtree using one back edge | `-1` in `disc` doubles as the visited flag. |
| 3 | A new node starts with `low` equal to its own time | It can only go down from here, as back edges are found. |
| 4 | Explicit stack of (node, edge it was entered by, next neighbour index) | A path of 10^5 nodes overflows Python's recursion limit. The index lets a node resume its neighbour loop after a child finishes. |
| 5 | `u` still has a neighbour to look at | Otherwise `u` is finished (line 10). |
| 6 | Move `u`'s index on before doing anything with the neighbour | Done before the child is pushed; otherwise `u` would resume at the same neighbour and loop forever. |
| 7 | Do not walk back along the edge just used | Going back would make every node look as if it could reach its own parent, so no edge would ever be a bridge. |
| 8 | `v` is new: a tree edge | Give it its time and push it; the DFS continues from `v`. |
| 9 | `v` was reached already: a back edge | `u` can reach `v`'s time without using its parent edge. Use `disc[v]`: the one back edge counts, not what lies behind `v`. |
| 10 | `u` has no neighbours left: it is finished | Finishing order puts all of `u`'s subtree before it, so `low[u]` is final now. |
| 11 | Pass `u`'s reach up to its parent | `p`'s subtree contains `u`'s, so whatever `u` reaches, `p` reaches. |
| 12 | The bridge test | `low[u] > disc[p]`: nothing in `u`'s subtree reaches `p` or earlier except through edge `p-u`. With `>=` you would also flag edges that sit on a cycle through `p`. |

### Trace: edges `0-1, 1-2, 2-0, 1-3`

| step | event | `disc` | `low` | `found` |
|---|---|---|---|---|
| 1 | start at 0 | `[0,-,-,-]` | `[0,-,-,-]` | |
| 2 | 0 to 1: tree edge | `[0,1,-,-]` | `[0,1,-,-]` | |
| 3 | 1 to 2: tree edge | `[0,1,2,-]` | `[0,1,2,-]` | |
| 4 | at 2: skip edge 1-2; edge 2-0 is a back edge | | `[0,1,0,-]` | |
| 5 | 2 finished: `low[1]` = 0; `low[2]` = 0 is not above `disc[1]` = 1 | | `[0,0,0,-]` | |
| 6 | 1 to 3: tree edge | `[0,1,2,3]` | `[0,0,0,3]` | |
| 7 | 3 finished: `low[3]` = 3 is above `disc[1]` = 1 | | | **`[[1,3]]`** |
| 8 | 1 finished: `low[1]` = 0 is not above `disc[0]` = 0; 0 finishes | | | `[[1,3]]` |

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| What a node is | A: line 1 | an index; an account (Accounts Merge: join accounts that share an email); a row or a column as its own node (Most Stones Removed) |
| What an edge does | A: lines 5-10 | merge two groups (Number of Provinces); "already connected" means a cycle (Redundant Connection, Graph Valid Tree: also needs `n - 1` edges) |
| What to count | A: line 10 | groups left (Connected Components); cables to spare (Network Connected: `components - 1`, and `-1` if `len(edges) < n - 1`) |
| Edge order | B: line 2 | all pairs by Manhattan distance (Min Cost to Connect All Points); the same Kruskal run with one edge banned or forced (Critical and Pseudo-Critical Edges) |
| Bridge test | C: line 12 | `low[u] > disc[p]` for bridges (Critical Connections) |
| Not these templates | | Longest Cycle in a Graph (stamp each walk with its start and step, a cycle is a walk re-entering its own stamp); Reconstruct Itinerary (Hierholzer: stack, route reversed) |

## Pitfalls

* Compare roots (`find`), never raw parents.
* A graph is a tree iff it is connected with exactly n − 1 edges.
* Tarjan: bridges use `low[v] > disc[u]`; articulation points use `>=` (plus the root special case).

<!-- generated:ladder -->

### Problems, easiest first (12: 0 easy, 8 medium, 4 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 261 | [Graph Valid Tree](261.Graph_Valid_Tree.md) | Medium | union-find | N150 G169 | Review |
| 323 | [Number of Connected Components in an Undirected Graph](323.Number_of_Connected_Components_in_an_Undirected_Graph.md) | Medium | union-find | N150 G169 | Review |
| 399 | [Evaluate Division](399.Evaluate_Division.md) | Medium | union-find | TI150 LC75 | Review |
| 684 | [Redundant Connection](684.Redundant_Connection.md) | Medium | union-find | N150 | Review |
| 721 | [Accounts Merge](721.Accounts_Merge.md) | Medium | union-find, hashing | A2Z G169 | Review |
| 947 | [Most Stones Removed with Same Row or Column](947.Most_Stones_Removed_with_Same_Row_or_Column.md) | Medium | union-find | A2Z | Review |
| 1319 | [Number of Operations to Make Network Connected](1319.Number_of_Operations_to_Make_Network_Connected.md) | Medium | union-find | A2Z | Review |
| 1584 | [Min Cost to Connect All Points](1584.Min_Cost_to_Connect_All_Points.md) | Medium | mst, union-find | N150 | Review |
| 332 | [Reconstruct Itinerary](332.Reconstruct_Itinerary.md) | Hard | graph-advanced | N150 | Review |
| 1192 | [Critical Connections in a Network](1192.Critical_Connections_in_a_Network.md) | Hard | graph-advanced, graph-dfs |  | Review |
| 1489 | [Find Critical and Pseudo-Critical Edges in Minimum Spanning Tree](1489.Find_Critical_and_Pseudo-Critical_Edges_in_Minimum_Spanning_Tree.md) | Hard | mst, union-find |  | Review |
| 2360 | [Longest Cycle in a Graph](2360.Longest_Cycle_in_a_Graph.md) | Hard | graph-advanced, graph-dfs |  | Review |

### Same pattern, filed elsewhere (1)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 547 | [Number of Provinces](../Graphs/547.Number_of_Provinces.md) | Medium | Graphs | Review |

<!-- /generated:ladder -->
