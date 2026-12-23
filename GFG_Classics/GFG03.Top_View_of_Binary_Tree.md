---
difficulty: Medium
tags: [tree-bfs, hashing]
---

# GFG 3. Top View of Binary Tree

**Link:** [GeeksforGeeks: Top View of Binary Tree](https://www.geeksforgeeks.org/problems/top-view-of-binary-tree/1)
**Sheets:** Striver A2Z, Love Babbar 450, Apna College 375, AlgoPrep 151

## Problem Statement

Look at a binary tree from above. Give each node a column: the root is column `0`, a left child is one column less than its parent, a right child one more. Return the node values you would see, from the leftmost column to the rightmost. When several nodes share a column, only the one nearest the root is visible; if two sit at the same depth, take the one that comes first in level order (the left one).

* **Example:** `root = [10, 20, 30, 40, 60, 90, 100]` → `[40, 20, 10, 30, 100]` (`60` and `90` are in column `0`, hidden under `10`)
* **Constraints:** `1 ≤ n ≤ 10^5`, `1 ≤ data ≤ 10^5`. GFG expects `O(n)` time and space.
* **Signature:** `topView(self, root)` returns a list of `data` values. Nodes have `data`, `left` and `right`; in level-order lists `null` marks a missing child (GFG writes `N`).

## Recognition Signal

> [!TIP]
> "What is visible from above, below or the side of a tree" → give every node a column and run BFS, because BFS meets nodes from the top down.

## Approach Ladder

| Step | Idea | Time | Space |
|---|---|---|---|
| Brute force | DFS records `(column, depth, data)` for every node; for each column, scan all records for the shallowest. | O(n · c) | O(n) |
| Better | One DFS keeping, per column, the shallowest entry seen (replace only when strictly shallower). | O(n) | O(h + c) |
| Optimal | BFS with a queue of `(node, column)`; the first node to reach a column is its top. | O(n) | O(n) |

`c` is the number of columns, at most `n`.

## Why It Works

BFS visits nodes in non-decreasing depth, level by level and left to right, so the first node seen in a column is the shallowest one and, at equal depth, the leftmost. A child's column differs from its parent's by exactly one, so the columns of a tree form an unbroken range; reading `min..max` of the dict gives the view in order with no sort.

## Code Snippet (Brute Force)

```python
class Solution:
    def topView(self, root):
        seen = []  # (column, depth, data) in preorder

        def walk(node, col, depth):
            if node:
                seen.append((col, depth, node.data))
                walk(node.left, col - 1, depth + 1)
                walk(node.right, col + 1, depth + 1)

        walk(root, 0, 0)
        view = []
        for col in sorted({c for c, _, _ in seen}):
            best = None
            for c, depth, data in seen:  # strictly shallower wins, so the first of equals stays
                if c == col and (best is None or depth < best[0]):
                    best = (depth, data)
            view.append(best[1])
        return view
```

## Code Snippet (Optimized)

```python
from collections import deque


class Solution:
    def topView(self, root):
        if root is None:
            return []
        top = {}  # column -> data of the first node BFS met in it
        queue = deque([(root, 0)])
        while queue:
            node, col = queue.popleft()
            if col not in top:
                top[col] = node.data
            if node.left:
                queue.append((node.left, col - 1))
            if node.right:
                queue.append((node.right, col + 1))
        return [top[c] for c in range(min(top), max(top) + 1)]
```

## Code, line by line

**In words:** Give every node a column: the root has column 0, a left child is one column to the left, and a right child one to the right. From above, only the highest node of each column can be seen. A queue visits the tree level by level, so the first node met in a column is the highest one. Store only this first one. At the end, list the columns from left to right.

Uses the [Trees & BST template](../Trees/README.md#template) (block C). Every line is explained here.

**Optimized solution**

| Line | Why it is written this way |
|---|---|
| `if root is None:` | An empty tree has no columns, and `min(top)` would fail. |
| `return []` | So the view is empty. |
| `top = {}` | Maps a column to the value of its top node. A dict, because columns can be negative, which a list cannot index. |
| `queue = deque([(root, 0)])` | Pairs of a node and its column; the root has column 0. |
| `while queue:` | Visit the nodes level by level. |
| `node, col = queue.popleft()` | The next node, from top to bottom. |
| `if col not in top:` | BFS reaches shallower nodes first, so the first node seen in a column is the topmost. Later ones are below it and must not overwrite it. |
| `top[col] = node.data` | It is the highest node of this column. |
| `if node.left:` | Only real children are used; a missing one is skipped. |
| `queue.append((node.left, col - 1))` | A left child is one column to the left. Left is added before right, so on equal depth the leftmost node reaches a column first. |
| `if node.right:` | The same check for the right child. |
| `queue.append((node.right, col + 1))` | A right child is one column to the right. |
| `return [top[c] for c in range(min(top), max(top) + 1)]` | Each child is one column from its parent, so the columns have no gaps. Walking from the smallest to the largest column lists them left to right without sorting. `+ 1` because `range` excludes its end. |

**Brute force**

| Line | Why it is written this way |
|---|---|
| `seen.append((col, depth, node.data))` | Depth is recorded as well as the column, because DFS order is not depth order: a deeper node can be reached before a shallower one in the same column. |
| `for col in sorted({c for c, _, _ in seen}):` | The distinct columns, sorted so the view comes out from left to right. |
| `if c == col and (best is None or depth < best[0]):` | Strictly shallower replaces the current best. On equal depth the first one seen stays, and preorder visits the left one first, which matches BFS. |

## Dry Run

`root = [10, 20, 30, 40, 60, 90, 100]` (BFS order):

| node | column | action |
|---|---|---|
| 10 | 0 | first in column 0, keep |
| 20 | -1 | keep |
| 30 | 1 | keep |
| 40 | -2 | keep |
| 60 | 0 | column 0 already has 10, skip |
| 90 | 0 | skip |
| 100 | 2 | keep |

Columns `-2..2` give `[40, 20, 10, 30, 100]`.

## Bugs to Watch

> [!WARNING]
> * `if col not in top` keeps the first node; overwriting always (as the bottom view does) would show the deepest instead.
> * Adding to the answer when a column is first seen gives discovery order, not left-to-right. Keep a dict and read the columns in order.
> * Use `deque.popleft()`. `list.pop(0)` is `O(n)` and turns a `10^5` node tree into a quadratic loop.
> * "Left spine, root, right spine" is not the top view: a node in a right-hanging branch of the left subtree can stick out past the root (the last test case).

## Test Cases

* Example: `root = [10, 20, 30, 40, 60, 90, 100]` → `[40, 20, 10, 30, 100]`
* Three nodes: `root = [1, 2, 3]` → `[2, 1, 3]`
* Single node: `root = [5]` → `[5]`
* Left chain: `root = [1, 2, null, 3, null, 4]` → `[4, 3, 2, 1]`
* Right chain: `root = [1, null, 2, null, 3]` → `[1, 2, 3]`
* Deeper nodes hidden: `root = [1, 2, 3, null, 4, 5]` → `[2, 1, 3]` (`4` and `5` fall in column `0`, under `1`)
* A view node off the two root spines: `root = [1, 2, null, null, 4, null, 5]` → `[2, 1, 5]`

## Clarifying Questions

* Same column, same depth? → The one earlier in level order, which BFS gives for free. (GFG's statement only says "topmost"; level order is the usual tie-break.)
* Why not DFS? → A DFS can reach a deeper node of a column first, so it has to carry depths and compare them. BFS needs no comparison.
* Output order? → Smallest column first, so no sorting if you read the columns `lo..hi` of a dict.

## Follow-ups & Variations

* Bottom view? → Same walk, overwrite instead of keeping the first ([GFG 4](GFG04.Bottom_View_of_Binary_Tree.md)).
* Left or right side view? → Keep the first node per depth instead of per column ([199](../Trees/199.Binary_Tree_Right_Side_View.md)).
* Every node by column? → Keep all, and order ties by depth, then value ([987](../Trees/987.Vertical_Order_Traversal_of_a_Binary_Tree.md)).
* Deep skewed tree? → BFS is iterative, so it has no recursion limit.

## Related

* [987. Vertical Order Traversal of a Binary Tree](../Trees/987.Vertical_Order_Traversal_of_a_Binary_Tree.md): the same column labels, every node kept
* [199. Binary Tree Right Side View](../Trees/199.Binary_Tree_Right_Side_View.md): one node per depth instead of per column
* [102. Binary Tree Level Order Traversal](../Trees/102.Binary_Tree_Level_Order_Traversal.md): the BFS skeleton
* [GFG 4. Bottom View of Binary Tree](GFG04.Bottom_View_of_Binary_Tree.md): the mirror problem
