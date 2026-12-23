# Shortest Paths

Dijkstra for non-negative weights, 0-1 BFS for weights of 0 or 1, Bellman-Ford with negative edges or a hop limit, Floyd-Warshall for all pairs on small graphs. Cue: "cheapest / fastest route".

## Recognize it

* Weighted edges and "cheapest / fastest / minimum cost route".
* Edge weights only 0 or 1: 0-1 BFS with a deque.
* "At most k stops": Bellman-Ford with k + 1 rounds of relaxation.
* Negative edges, or "can the cost go down forever?" (a negative cycle): Bellman-Ford with n - 1 rounds and one more to check.
* All pairs on a small graph (n ≤ ~400): Floyd-Warshall.

## Core idea

Dijkstra settles nodes in increasing distance using a min-heap; it is correct only for non-negative weights. A popped entry whose distance is stale is skipped. Complexity O((V + E) log V).

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. Dijkstra with a heap and lazy deletion (Network Delay Time)

```python
import heapq


def dijkstra(n, edges, source):  # edges are (u, v, weight), directed, weight >= 0
    adj = [[] for _ in range(n)]  # (1)
    for u, v, w in edges:
        adj[u].append((v, w))
    dist = [float("inf")] * n  # (2)
    dist[source] = 0
    heap = [(0, source)]  # (3)
    while heap:
        d, u = heapq.heappop(heap)  # (4)
        if d > dist[u]:  # (5)
            continue
        for v, w in adj[u]:  # (6)
            if d + w < dist[v]:  # (7)
                dist[v] = d + w  # (8)
                heapq.heappush(heap, (dist[v], v))  # (9)
    return dist


assert dijkstra(4, [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1)], 0) == [0, 3, 1, 4]
assert dijkstra(3, [(0, 1, 5)], 0) == [0, 5, float("inf")]
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Out-edges of each node, as (neighbor, cost) | The loop on line 6 needs "everything leaving `u`" in one lookup. On a grid, skip this and compute the neighbors of a cell on the fly. |
| 2 | Best cost found so far to each node; `inf` means not reached | An entry can still drop until the node is popped. Nodes that stay `inf` are unreachable: callers turn that into -1. |
| 3 | Heap of (cost, node), seeded with the source at cost 0 | The cost comes first in the tuple because the heap orders tuples left to right: the cheapest candidate is always on top. |
| 4 | Take the cheapest candidate | With non-negative weights nothing later can reach `u` more cheaply, so this cost is final. A negative edge breaks exactly this claim. |
| 5 | A popped cost larger than `dist[u]` is stale: skip it | The heap cannot lower a key, so an old entry stays inside after `dist[u]` improves. Without this line the answer is still right, but every stale entry repeats `u`'s whole neighbor loop. |
| 6 | Every edge leaving the settled node | |
| 7 | Is this route to `v` strictly better? | Strict `<`: with `<=`, a zero-weight cycle would push the same nodes forever. |
| 8 | Record the better cost | |
| 9 | Push a new entry; do not edit the old one | `heapq` has no decrease-key. The old entry is skipped later by line 5. |

### Trace: edges `0→1 (4)`, `0→2 (1)`, `2→1 (2)`, `1→3 (1)`, source 0

| pop | action | `dist` after | heap after |
|---|---|---|---|
| (0, 0) | push (4, 1) and (1, 2) | `[0, 4, 1, inf]` | (1,2) (4,1) |
| (1, 2) | 1 + 2 = 3 beats 4: push (3, 1) | `[0, 3, 1, inf]` | (3,1) (4,1) |
| (3, 1) | 3 + 1 = 4: push (4, 3) | `[0, 3, 1, 4]` | (4,1) (4,3) |
| (4, 1) | 4 > `dist[1]` = 3: stale, skipped | `[0, 3, 1, 4]` | (4,3) |
| (4, 3) | no outgoing edges | `[0, 3, 1, 4]` | empty |

### B. Bellman-Ford with a hop limit (Cheapest Flights Within K Stops)

```python
def cheapest(n, flights, src, dst, k):  # flights are (u, v, price); at most k stops
    INF = float("inf")
    price = [INF] * n  # (1)
    price[src] = 0
    for _ in range(k + 1):  # (2)
        nxt = price[:]  # (3)
        for u, v, w in flights:  # (4)
            if price[u] + w < nxt[v]:  # (5)
                nxt[v] = price[u] + w
        price = nxt  # (6)
    return price[dst] if price[dst] < INF else -1  # (7)


flights = [(0, 1, 100), (1, 2, 100), (0, 2, 500)]
assert cheapest(3, flights, 0, 2, 1) == 200
assert cheapest(3, flights, 0, 2, 0) == 500
assert cheapest(4, [(0, 1, 100), (1, 2, 100), (2, 0, 100), (1, 3, 600), (2, 3, 200)], 0, 3, 1) == 700
assert cheapest(3, [(0, 1, 5)], 0, 2, 1) == -1
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `price[v]` = cheapest cost to `v` found so far; only the source is known | After round `r` it holds the cheapest cost using at most `r` flights. |
| 2 | `k + 1` rounds | `k` stops are the airports in between, so a trip has `k + 1` flights, and each round adds one. With no limit, `n - 1` rounds suffice. |
| 3 | Copy the prices: read from `price`, write to `nxt` | Updating in place lets a flight use a price that was lowered earlier in the same round: two flights in one round, and the limit is gone. With `k = 0` the example above would return 200 instead of 500. |
| 4 | Try every flight, once per round | No adjacency list and no ordering of the edges is needed. Negative prices are fine here, unlike Dijkstra. |
| 5 | Is arriving by this flight cheaper? | Compare against `nxt[v]`, which already holds this round's best for `v`; the cost to `u` comes from the previous round. |
| 6 | The finished round becomes the base of the next | |
| 7 | `inf` means no route within the limit | Return -1 rather than `inf`. |

### Trace: flights `0→1 (100)`, `1→2 (100)`, `0→2 (500)`, from 0 to 2, `k = 1`

| round | `price` read | improvements | `price` after |
|---|---|---|---|
| 1 | `[0, inf, inf]` | (0,1): 100; (1,2): inf + 100, no; (0,2): 500 | `[0, 100, 500]` |
| 2 | `[0, 100, 500]` | (0,1): 100, no gain; (1,2): 100 + 100 = 200 beats 500; (0,2): no gain | `[0, 100, 200]` |

Two rounds, so the answer is **200**. With `k = 0` only round 1 runs and the answer is 500.

### C. Floyd-Warshall, all pairs (Find the City With the Smallest Number of Neighbors)

```python
def floyd_warshall(n, edges):  # edges are (u, v, weight), undirected
    INF = float("inf")
    d = [[0 if i == j else INF for j in range(n)] for i in range(n)]  # (1)
    for u, v, w in edges:
        d[u][v] = d[v][u] = min(d[u][v], w)  # (2)
    for k in range(n):  # (3)
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:  # (4)
                    d[i][j] = d[i][k] + d[k][j]
    return d


d = floyd_warshall(3, [(0, 1, 5), (1, 2, 1), (0, 2, 10)])
assert d[0][2] == 6 and d[1][0] == 5
assert floyd_warshall(4, [(0, 2, 3), (1, 3, 4), (2, 3, 5)])[0][1] == 12
assert floyd_warshall(3, [(0, 1, 2)])[0][2] == float("inf")
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `d[i][j]` = best known cost from `i` to `j`; 0 on the diagonal, `inf` elsewhere | The zero diagonal lets a route "through `k`" start or end at `k` itself with no special case. |
| 2 | Direct roads, in both directions | `min` because the input may list parallel roads; drop the second assignment for directed edges. |
| 3 | `k` is the **outermost** loop | After round `k`, `d[i][j]` is the best cost whose in-between nodes are all among `0..k`. With `k` innermost that guarantee is gone: the path 0-2-3-1 in the last assert comes out as `inf`, because the middle steps are tried before they are known. |
| 4 | Is going via `k` cheaper than the best known route? | One comparison covers every pair `(i, j)`. In place is safe: row `k` and column `k` do not change during round `k`, as `d[k][k]` is 0. |

### Trace: edges `0-1 (5)`, `1-2 (1)`, `0-2 (10)`

| `k` | improvements | `d` after |
|---|---|---|
| start | | row 0: `[0, 5, 10]`, row 1: `[5, 0, 1]`, row 2: `[10, 1, 0]` |
| 0 | via 0: `d[1][2]` would be 5 + 10 = 15, no gain | unchanged |
| 1 | via 1: `d[0][2]` = 5 + 1 = 6 beats 10 (and `d[2][0]` likewise) | `d[0][2] = d[2][0] = 6` |
| 2 | via 2: `d[0][1]` would be 6 + 1 = 7, no gain | unchanged: `d[0][2]` = **6** |

### D. Bellman-Ford with negative weights, and finding a negative cycle

```python
def bellman_ford(n, edges, source):  # edges are (u, v, weight), directed; None if a negative cycle is reachable
    dist = [float("inf")] * n  # (1)
    dist[source] = 0
    for _ in range(n - 1):  # (2)
        changed = False
        for u, v, w in edges:
            if dist[u] + w < dist[v]:  # (3)
                dist[v] = dist[u] + w
                changed = True
        if not changed:  # (4)
            return dist
    if any(dist[u] + w < dist[v] for u, v, w in edges):  # (5)
        return None
    return dist


assert bellman_ford(3, [(0, 1, 4), (0, 2, 5), (2, 1, -3)], 0) == [0, 2, 5]
assert bellman_ford(4, [(0, 1, 1), (1, 2, 1), (2, 3, -3), (3, 1, 1)], 0) is None
assert bellman_ford(3, [(1, 2, -1), (2, 1, -1)], 0) == [0, float("inf"), float("inf")]
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Best cost found so far; only the source is known | As in Dijkstra. An edge that starts at an unreached node changes nothing, because `inf + w` is still `inf`. |
| 2 | `n - 1` rounds over all edges | A shortest path without a cycle visits each node at most once, so it has at most `n - 1` edges. After round `r`, every shortest path with up to `r` edges is right. |
| 3 | Is the way through `u` cheaper? | No copy of the list is needed here, unlike in block B. Using a cost that improved in the same round only gets there faster, and there is no limit on the number of edges. |
| 4 | A round without any change: finished | The next round would read the same numbers and change nothing either. |
| 5 | One more round: can anything **still** improve? | Without a negative cycle everything is final after `n - 1` rounds. If a cost still drops, the path is going around a cycle whose total is below 0. Each time around makes it cheaper, so a shortest path does not exist. |

Dijkstra gets the first example wrong if it never looks at a finished node again: it fixes node 1 at cost 4, before it sees the way through node 2 that costs 5 - 3 = 2.

### Trace: edges `0→1 (1)`, `1→2 (1)`, `2→3 (-3)`, `3→1 (1)`, source 0

The cycle 1 → 2 → 3 → 1 costs 1 - 3 + 1 = -1.

| round | `dist` after |
|---|---|
| start | `[0, inf, inf, inf]` |
| 1 | `[0, 0, 2, -1]` |
| 2 | `[0, -1, 1, -2]` |
| 3 | `[0, -2, 0, -3]` |
| check | `1→2`: -2 + 1 = -1 is still less than 0, so there is a negative cycle |

Three rounds are enough for four nodes, but the costs keep falling.

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| Graph | A: lines 1, 6 | an edge list (Network Delay Time, numbered from 1: size `n + 1`); a grid whose neighbors are computed on the fly (Path With Minimum Effort, Swim in Rising Water) |
| Cost of a step | A: line 7 | `d + w`; `max(d, abs(height difference))` (Path With Minimum Effort); `max(d, cell)` (Swim in Rising Water). `max` works because a path's cost never goes down |
| Extra value per node | A: lines 2, 8 | number of shortest routes (Number of Ways to Arrive: `ways[v] = ways[u]` on a strictly better cost, add on an equal one) |
| When to stop | A: line 4 | when the target is popped (Path With Minimum Effort); or run dry and take `max(dist)`, -1 if any is `inf` (Network Delay Time) |
| Weights only 0 or 1 | A, with a deque | `appendleft` for cost 0, `append` for cost 1: the deque stays sorted, so no heap (Minimum Cost to Make at Least One Valid Path) |
| Hop limit | B | stops allowed (Cheapest Flights Within K Stops) |
| Negative edges, negative cycles | D | currency exchange: with the weight `-log(rate)`, a negative cycle is a round of trades that ends with more money than it started with |
| Every pair | C | count the cities within a threshold in each row `d[i]` (Find the City With the Smallest Number of Neighbors) |

## Pitfalls

* Negative edges break Dijkstra silently; check the constraints.
* `bellman_ford` finds only the cycles that the source can reach. To find any negative cycle in the graph, start with `dist = [0] * n`.
* "Minimize the maximum edge on the path" (minimax) is Dijkstra with `max` instead of `+`.
* State-space Dijkstra (node, extra state) is common in hard problems: put the state in the heap tuple and in `dist`.

<!-- generated:ladder -->

### Problems, easiest first (7: 0 easy, 5 medium, 2 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets |
|---|---|---|---|---|
| 743 | [Network Delay Time](743.Network_Delay_Time.md) | Medium | shortest-path, heap | N150 A2Z |
| 787 | [Cheapest Flights Within K Stops](787.Cheapest_Flights_Within_K_Stops.md) | Medium | shortest-path | N150 A2Z G169 |
| 1334 | [Find the City With the Smallest Number of Neighbors at a Threshold Distance](1334.Find_the_City_With_the_Smallest_Number_of_Neighbors_at_a_Threshold_Distance.md) | Medium | shortest-path | A2Z |
| 1631 | [Path With Minimum Effort](1631.Path_With_Minimum_Effort.md) | Medium | shortest-path, heap | A2Z |
| 1976 | [Number of Ways to Arrive at Destination](1976.Number_of_Ways_to_Arrive_at_Destination.md) | Medium | shortest-path, heap | A2Z |
| 778 | [Swim in Rising Water](778.Swim_in_Rising_Water.md) | Hard | shortest-path, heap | N150 A2Z |
| 1368 | [Minimum Cost to Make at Least One Valid Path in a Grid](1368.Minimum_Cost_to_Make_at_Least_One_Valid_Path_in_a_Grid.md) | Hard | shortest-path, graph-bfs |  |

<!-- /generated:ladder -->
