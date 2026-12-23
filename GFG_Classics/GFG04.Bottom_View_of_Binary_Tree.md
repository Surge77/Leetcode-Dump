---
difficulty: Medium
tags: [tree-bfs, hashing]
---

# GFG 4. Bottom View of Binary Tree

**Link:** [GeeksforGeeks: Bottom View of Binary Tree](https://www.geeksforgeeks.org/problems/bottom-view-of-binary-tree/1)
**Sheets:** Striver A2Z, Love Babbar 450, Apna College 375, AlgoPrep 151

## Problem Statement

Look at a binary tree from below. Give each node a column: the root is column `0`, a left child is one less than its parent, a right child one more. Return the values you would see, from the leftmost column to the rightmost. In each column the visible node is the deepest one; if several are equally deep, take the one that comes later in level order (the right one).

* **Example:** `root = [1, 2, 3, 4, 5, null, 6]` → `[4, 2, 5, 3, 6]` (`5` is in column `0`, below the root `1`)
* **Constraints:** `1 ≤ n ≤ 10^5`, `1 ≤ data ≤ 10^5`. GFG expects `O(n)` time and space.
* **Signature:** `bottomView(self, root)` returns a list of `data` values. Nodes have `data`, `left` and `right`; in level-order lists `null` marks a missing child (GFG writes `N`).

## Recognition Signal

> [!TIP]
> The mirror of the top view: "visible from below" → column labels plus BFS, where a later node in a column replaces an earlier one.

## Approach Ladder

| Step | Idea | Time | Space |
|---|---|---|---|
| Brute force | DFS records `(column, depth, data)` for every node; for each column, scan all records for the deepest. | O(n · c) | O(n) |
| Better | One DFS keeping, per column, the deepest entry seen (replace when at least as deep). | O(n) | O(h + c) |
| Optimal | BFS with `(node, column)`; every node overwrites its column's entry, so the last one stays. | O(n) | O(n) |

`c` is the number of columns, at most `n`.

## Why It Works

BFS visits nodes in non-decreasing depth, left to right within a level. The last node written to a column is therefore the deepest one, and among equally deep ones the rightmost. Each child sits one column away from its parent, so the columns form an unbroken range and no sort is needed.

## Code Snippet (Brute Force)

```python
class Solution:
    def bottomView(self, root):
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
            for c, depth, data in seen:  # at least as deep wins, so the last of equals stays
                if c == col and (best is None or depth >= best[0]):
                    best = (depth, data)
            view.append(best[1])
        return view
```

## Code Snippet (Optimized)

```python
from collections import deque


class Solution:
    def bottomView(self, root):
        if root is None:
            return []
        bottom = {}  # column -> data of the last node BFS met in it
        queue = deque([(root, 0)])
        while queue:
            node, col = queue.popleft()
            bottom[col] = node.data  # a later node is deeper, or equally deep and further right
            if node.left:
                queue.append((node.left, col - 1))
            if node.right:
                queue.append((node.right, col + 1))
        return [bottom[c] for c in range(min(bottom), max(bottom) + 1)]
```

## Code, line by line

**In words:** Give every node a column: the root has column 0, a left child is one column to the left, and a right child one to the right. From below, only the lowest node of each column can be seen. A queue visits the tree level by level, so the last node met in a column is the lowest one. So let every node replace the earlier one in its column. At the end, list the columns from left to right.

Uses the [Trees & BST template](../Trees/README.md#template) (block C). Every line is explained here.

**Optimized solution**

| Line | Why it is written this way |
|---|---|
| `if root is None:` | An empty tree has no view. Return early, because `min(bottom)` on an empty dict would raise an error. |
| `return []` | So the view is empty. |
| `bottom = {}` | Maps a column to the value of its bottom node. A dict, because columns can be negative. |
| `queue = deque([(root, 0)])` | Pairs of a node and its column; the root has column 0. |
| `while queue:` | Visit the nodes level by level. |
| `node, col = queue.popleft()` | The next node, from top to bottom. |
| `bottom[col] = node.data` | Always overwrite. A node seen later in BFS is deeper, or equally deep and further right, so the last write in a column is the bottom node. The top view only writes when the column is empty. |
| `if node.left:` | Only real children are used; a missing one is skipped. |
| `queue.append((node.left, col - 1))` | A left child is one column to the left. |
| `if node.right:` | The same check for the right child. |
| `queue.append((node.right, col + 1))` | A right child is one column to the right (and left is `col - 1`). Left goes in first, so on equal depth the right node is written last. |
| `return [bottom[c] for c in range(min(bottom), max(bottom) + 1)]` | Each child is one column from its parent, so the columns have no gaps. Walking from smallest to largest lists them left to right with no sort. `+ 1` because `range` excludes its end. |

**Brute force**

| Line | Why it is written this way |
|---|---|
| `seen.append((col, depth, node.data))` | Depth is recorded with the column, because DFS order is not depth order: a shallower node can be reached after a deeper one in the same column. |
| `for col in sorted({c for c, _, _ in seen}):` | The distinct columns, sorted so the view comes out from left to right. |
| `depth >= best[0]` | At least as deep replaces the current best, so on equal depth the later one wins. Preorder visits the right one later, which matches BFS. With `>` the leftmost of equals would stay. |

## Dry Run

`root = [1, 2, 3, 4, 5, null, 6]` (BFS order):

| node | column | `bottom` after the write |
|---|---|---|
| 1 | 0 | `{0: 1}` |
| 2 | -1 | `{0: 1, -1: 2}` |
| 3 | 1 | `{0: 1, -1: 2, 1: 3}` |
| 4 | -2 | adds `-2: 4` |
| 5 | 0 | `0: 5` replaces `1` |
| 6 | 2 | adds `2: 6` |

Columns `-2..2` give `[4, 2, 5, 3, 6]`.

## Bugs to Watch

> [!WARNING]
> * Always overwrite (`bottom[col] = node.data`). The top view's `if col not in top` guard here would keep the shallowest.
> * Equal depth needs the later node: with a DFS, replace on `depth >= best` (not `>`), because preorder meets the left one first.
> * Use `deque.popleft()`; `list.pop(0)` makes a `10^5` node tree quadratic.
> * The answer is read by column, `min..max`, not in the order the dict was filled.

## Test Cases

* Example: `root = [1, 2, 3, 4, 5, null, 6]` → `[4, 2, 5, 3, 6]`
* Larger: `root = [20, 8, 22, 5, 3, 4, 25, null, null, 10, 14, null, null, 28, null]` → `[5, 10, 4, 28, 25]`
* Single node: `root = [5]` → `[5]`
* Same depth, same column: `root = [1, 2, 3, null, 4, 5]` → `[2, 5, 3]` (`4` and `5` share column `0` and depth `2`, so the later one, `5`, shows)
* Left chain: `root = [1, 2, null, 3, null, 4]` → `[4, 3, 2, 1]`
* Right chain: `root = [1, null, 2, null, 3]` → `[1, 2, 3]`
* A deeper node hides the root's column: `root = [1, 2, 3, null, 4]` → `[2, 4, 3]`

## Clarifying Questions

* Same column, same depth? → The later one in level order wins. GFG's statement says so explicitly.
* Why BFS? → Level order visits deeper nodes later, so a plain overwrite leaves the deepest, and the rightmost among equals, with no depth comparison.
* Output order? → Smallest column first; the columns are an unbroken range.

## Follow-ups & Variations

* Top view? → Keep the first node instead of the last ([GFG 3](GFG03.Top_View_of_Binary_Tree.md)).
* Left or right side view? → One node per depth ([199](../Trees/199.Binary_Tree_Right_Side_View.md)).
* Every node by column? → [987](../Trees/987.Vertical_Order_Traversal_of_a_Binary_Tree.md).
* Print the nodes of each column from top to bottom? → Keep a list per column in BFS order.

## Related

* [987. Vertical Order Traversal of a Binary Tree](../Trees/987.Vertical_Order_Traversal_of_a_Binary_Tree.md): the same column labels, every node kept
* [199. Binary Tree Right Side View](../Trees/199.Binary_Tree_Right_Side_View.md): one node per depth instead of per column
* [102. Binary Tree Level Order Traversal](../Trees/102.Binary_Tree_Level_Order_Traversal.md): the BFS skeleton
* [GFG 3. Top View of Binary Tree](GFG03.Top_View_of_Binary_Tree.md): the mirror problem
