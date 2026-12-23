---
difficulty: Medium
tags: [tree-dfs]
---

# GFG 5. Tree Boundary Traversal

**Link:** [GeeksforGeeks: Tree Boundary Traversal](https://www.geeksforgeeks.org/problems/boundary-traversal-of-binary-tree/1)
**Sheets:** Striver A2Z, Love Babbar 450, Apna College 375

## Problem Statement

Return the outline of a binary tree, anticlockwise, as three parts glued together. First the root and the left boundary: the non-leaf nodes on the path that starts at the root's left child and always steps to the left child, or to the right child when there is no left one. Then every leaf, left to right. Then the right boundary in reverse: the non-leaf nodes on the path from the root's right child that prefers the right child, listed bottom to top. The root appears once; if the root is a leaf, the answer is just the root.

* **Example:** `root = [1, 2, 3, 4, 5, 6, 7, null, null, 8, 9]` → `[1, 2, 4, 8, 9, 6, 7, 3]` (left boundary `[2]`, leaves `[4, 8, 9, 6, 7]`, right boundary `[3]`)
* **Constraints:** `1 ≤ n ≤ 10^5`, `1 ≤ data ≤ 10^5`. GFG expects `O(n)` time and `O(h)` space.
* **Signature:** `boundaryTraversal(self, root)` returns a list of `data` values. Nodes have `data`, `left` and `right`; in level-order lists `null` marks a missing child (GFG writes `N`).

## Recognition Signal

> [!TIP]
> "The outline of a tree" → three separate walks (left edge down, leaves across, right edge up), with leaves left out of the two edge walks so nothing is listed twice.

## Approach Ladder

| Step | Idea | Time | Space |
|---|---|---|---|
| Brute force | Three recursive helpers: left edge, leaves, right edge (recursion returns the right edge bottom-up). | O(n²) worst case: on a chain each level copies the list built below it | O(n) |
| Optimal | The same three parts: both edges as plain loops, leaves with an explicit stack, so a 10^5-deep tree cannot hit Python's recursion limit. | O(n) | O(h) for the stack, plus the O(n) lists that form the answer |

The problem is a definition to implement, so there is no middle rung.

## Why It Works

Every node of the outline is exactly one of: the root, a non-leaf on the left edge, a leaf, or a non-leaf on the right edge. The two edges start at different children of the root, so they cannot overlap, and both stop before leaves, which are collected separately in left-to-right order by a DFS that visits the left child first. Collecting the right edge top-down and reversing it lists it bottom-up, as required.

## Code Snippet (Brute Force)

```python
class Solution:
    def boundaryTraversal(self, root):
        if root is None:
            return []
        if root.left is None and root.right is None:
            return [root.data]

        def is_leaf(node):
            return node.left is None and node.right is None

        def left_edge(node):  # non-leaf nodes, top to bottom
            if node is None or is_leaf(node):
                return []
            return [node.data] + left_edge(node.left or node.right)

        def leaves(node):  # left to right
            if node is None:
                return []
            if is_leaf(node):
                return [node.data]
            return leaves(node.left) + leaves(node.right)

        def right_edge(node):  # non-leaf nodes, bottom to top
            if node is None or is_leaf(node):
                return []
            return right_edge(node.right or node.left) + [node.data]

        return [root.data] + left_edge(root.left) + leaves(root) + right_edge(root.right)
```

## Code Snippet (Optimized)

```python
class Solution:
    def boundaryTraversal(self, root):
        if root is None:
            return []

        def is_leaf(node):
            return node.left is None and node.right is None

        if is_leaf(root):
            return [root.data]

        left = []
        node = root.left
        while node and not is_leaf(node):
            left.append(node.data)
            node = node.left or node.right  # prefer left, else right

        right = []
        node = root.right
        while node and not is_leaf(node):
            right.append(node.data)
            node = node.right or node.left  # prefer right, else left

        leaves, stack = [], [root]
        while stack:  # pop order is left to right because the right child is pushed first
            node = stack.pop()
            if is_leaf(node):
                leaves.append(node.data)
                continue
            if node.right:
                stack.append(node.right)
            if node.left:
                stack.append(node.left)

        return [root.data] + left + leaves + right[::-1]
```

## Code, line by line

**In words:** The boundary consists of four parts: the root, the left edge from top to bottom, all leaves from left to right, and the right edge from bottom to top. Collect each part on its own. Leaves are left out of the two edges, so no node appears twice. An edge follows the outer child, and if this one is missing, the other child. The right edge is collected from top to bottom and turned around at the end. Every node is visited a few times at most, so the time is O(n).

No pattern template fits this solution, so every key line is explained.

**Optimized solution**

| Line | Why it is written this way |
|---|---|
| `if root is None:` | The tree is empty. |
| `return []` | So there is no boundary. |
| `return node.left is None and node.right is None` | A leaf has no children at all. A node with only one child is not a leaf. All three parts use this test, which keeps a leaf from being listed twice. |
| `if is_leaf(root):` | A one-node tree: the root is also its only leaf. Without this early return the root would be listed twice, once as the root and once in the leaf pass. |
| `return [root.data]` | The only node is the whole boundary. |
| `left = []` | The left edge without its leaf. |
| `node = root.left` | Begin at the left child of the root. |
| `while node and not is_leaf(node):` | Walk down the edge while there is a node that is not a leaf. Leaves are left out here because the leaf pass collects them. `node` is `None` at the start when the root has no child on that side, so the loop is skipped. |
| `left.append(node.data)` | This node belongs to the left edge. |
| `node = node.left or node.right` | The left edge follows the left child, and falls back to the right child when the left is missing, since the outline then continues down the right. `or` picks the right child when the left is `None`. |
| `right = []` | The right edge without its leaf. |
| `node = root.right` | Begin at the right child of the root. |
| `right.append(node.data)` | This node belongs to the right edge. |
| `node = node.right or node.left` | The mirror for the right edge: prefer the right child, fall back to the left. |
| `leaves, stack = [], [root]` | Leaves come from an explicit stack instead of recursion, so a very deep tree cannot hit Python's recursion limit. |
| `while stack:` | Go through the whole tree to find the leaves. |
| `node = stack.pop()` | The next node, always from left to right. |
| `if is_leaf(node):` | The node has no children. |
| `leaves.append(node.data)` | Add it to the row of leaves. |
| `continue` | A leaf has nothing below it. |
| `if node.right:` | The right child exists. |
| `stack.append(node.right)` | The right child is pushed first so the left one is popped first. A stack is last in, first out, so this gives leaves left to right. |
| `if node.left:` | The left child exists. |
| `stack.append(node.left)` | The left child lies on top, so it comes first. |
| `return [root.data] + left + leaves + right[::-1]` | The root, the left edge from top to bottom, the leaves from left to right, and the right edge from bottom to top. The right edge was collected from the top, so it is reversed. |

**Brute force**

| Line | Why it is written this way |
|---|---|
| `if node is None or is_leaf(node):` | Stops at a leaf and returns nothing. Leaves belong to the leaf part, and listing them here as well would repeat them. |
| `return [node.data] + left_edge(node.left or node.right)` | The node's own value goes first, since the left edge is listed top to bottom. It continues to the left child, or to the right child when there is no left one. |
| `return right_edge(node.right or node.left) + [node.data]` | The recursive call comes first and the node's own value last, so the list is already bottom to top and no reverse is needed. |

## Dry Run

`root = [1, 2, 3, 4, 5, 6, 7, null, null, 8, 9]` (`5` has children `8` and `9`):

| part | walk | result |
|---|---|---|
| root | `1` is not a leaf | `[1]` |
| left edge | `2` is a non-leaf, add it; step to `4`, a leaf, stop | `[2]` |
| leaves | `4`, then under `5`: `8`, `9`, then `6`, `7` | `[4, 8, 9, 6, 7]` |
| right edge | `3` is a non-leaf, add it; step to `7`, a leaf, stop; reverse | `[3]` |

Joined: `[1, 2, 4, 8, 9, 6, 7, 3]`.

## Bugs to Watch

> [!WARNING]
> * Both edge walks stop at a leaf (`not is_leaf`); letting them add leaves lists every edge leaf twice.
> * Reverse only the right edge, not the leaves.
> * Step with `node.left or node.right` on the left edge and `node.right or node.left` on the right edge; the preference matters when a node has one child.
> * The single-node tree must return early, otherwise the root is added as the root and again as a leaf.
> * Deep chains: the iterative edge loops and the explicit leaf stack avoid recursion; the brute force recurses and is only for small trees.

## Test Cases

* Example: `root = [1, 2, 3, 4, 5, 6, 7, null, null, 8, 9]` → `[1, 2, 4, 8, 9, 6, 7, 3]`
* Right chain: `root = [1, null, 2, null, 3, null, 4]` → `[1, 4, 3, 2]`
* Single node: `root = [7]` → `[7]`
* Left chain: `root = [1, 2, null, 3, null, 4]` → `[1, 2, 3, 4]`
* Root with one child: `root = [1, 2]` → `[1, 2]`
* Left edge turns right: `root = [1, 2, 3, null, 4, 5, 6]` → `[1, 2, 4, 5, 6, 3]`
* Right edge turns left: `root = [1, 2, 3, 4, 5, 6, null]` → `[1, 2, 4, 5, 6, 3]`

## Clarifying Questions

* Root is a leaf? → Return `[root]`; do not list it as root and as a leaf.
* No left subtree? → The left boundary is empty; the right boundary still starts at the root's right child.
* An edge node with only a right child (on the left edge)? → Step to that child; the path prefers left but never stops at a missing one.
* Is a non-leaf off the path part of the answer? → No. In the example, `5` has children but is not on either edge.

## Follow-ups & Variations

* Clockwise boundary? → Reverse the whole answer, then fix the root back to the front (or swap the roles of left and right).
* Include non-leaf nodes that are on neither edge? → That is a full level-order or in-order traversal, not a boundary.
* Print only the leaves? → The DFS part alone.
* One pass? → Recurse once with two flags (`on_left_edge`, `on_right_edge`) and decide at each node; shorter, but harder to get right on the first try.

## Related

* [199. Binary Tree Right Side View](../Trees/199.Binary_Tree_Right_Side_View.md): the right edge, by depth rather than by path
* [872. Leaf-Similar Trees](../Trees/872.Leaf-Similar_Trees.md): left-to-right leaves
* [987. Vertical Order Traversal of a Binary Tree](../Trees/987.Vertical_Order_Traversal_of_a_Binary_Tree.md): another tree outline, by column
* [GFG 3. Top View of Binary Tree](GFG03.Top_View_of_Binary_Tree.md): a different "what do you see" tree view
