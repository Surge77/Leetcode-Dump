---
difficulty: Hard
tags: [tree-dfs, linked-list]
---

# GFG 2. Binary Tree to DLL

**Link:** [GeeksforGeeks: Binary Tree to DLL](https://www.geeksforgeeks.org/problems/binary-tree-to-dll/1)
**Sheets:** Apna College 375, Arsh Goyal, Love Babbar 450, AlgoPrep 151

## Problem Statement

Turn a binary tree into a doubly linked list in place, reusing the same nodes: `left` becomes the previous pointer and `right` the next pointer. The list follows the in-order traversal (left, node, right), so the leftmost node is the head. Return the head.

* **Example:** `root = [10, 20, 30, 40, 60]` (`10` has children `20` and `30`; `20` has children `40` and `60`) → in-order `40, 20, 60, 10, 30`, so the list is `40 ⇄ 20 ⇄ 60 ⇄ 10 ⇄ 30` and its head is the node `40`
* **Constraints:** `1 ≤ n ≤ 10^6`, `0 ≤ data ≤ 10^5`. GFG expects `O(n)` time and counts `O(1)` extra space (it does not count the recursion stack).
* **Signature:** `treeToDLL(self, root)`, GFG's current Python name (the older name was `bToDLL`). Nodes have `data`, `left` and `right`. In level-order lists, `null` marks a missing child (GFG writes `N`).

## Recognition Signal

> [!TIP]
> "Rearrange the nodes of a tree into a list, in place, in sorted or in-order order" → walk in-order and keep a `prev` pointer; each visit links the current node to `prev`.

## Approach Ladder

| Step | Idea | Time | Space |
|---|---|---|---|
| Brute force | Collect the nodes in in-order into a list, then link each neighbour pair. | O(n) | O(n) |
| Better | Recursive in-order carrying a `prev` pointer; link as you visit. | O(n) | O(h) call stack |
| Optimal | The same walk with an explicit stack: no recursion limit, links made in one pass. | O(n) | O(h) |

`h` is the height. Morris traversal reaches GFG's `O(1)`; see Follow-ups.

## Why It Works

In-order visits a node after its whole left subtree and before its right subtree, so two nodes visited one after the other are exactly neighbours in the list. Linking each node to `prev` as it is visited builds the list in one pass. Overwriting pointers is safe: `cur.left` is no longer needed once the left subtree is done, and `cur.right` is only overwritten at the next visit, by which time the walk has already moved into that right subtree.

## Code Snippet (Brute Force)

```python
class Solution:
    def treeToDLL(self, root):
        nodes = []

        def inorder(node):
            if node:
                inorder(node.left)
                nodes.append(node)
                inorder(node.right)

        inorder(root)
        for i, node in enumerate(nodes):
            node.left = nodes[i - 1] if i else None
            node.right = nodes[i + 1] if i + 1 < len(nodes) else None
        return nodes[0] if nodes else None
```

## Code Snippet (Optimized)

```python
class Solution:
    def treeToDLL(self, root):
        head = prev = None
        stack, cur = [], root
        while stack or cur:
            while cur:  # go as far left as possible
                stack.append(cur)
                cur = cur.left
            cur = stack.pop()
            cur.left = prev  # its left subtree is done, so this pointer is free to reuse
            if prev:
                prev.right = cur
            else:
                head = cur  # the first node visited is the leftmost
            prev = cur
            cur = cur.right  # still the original right child: it changes at the next visit
        return head
```

## Code, line by line

**In words:** The list must hold the nodes in inorder, so walk through the tree in this order with a stack: go left as far as possible, handle the top node, and go on with its right subtree. Remember the node handled before. When a new node is handled, connect the two in both directions: `left` points to the previous node and `right` to the next one. The first node handled is the head of the list. No new nodes are created.

Uses the [Trees & BST template](../Trees/README.md#template) (block D). Every line is explained here.

**Optimized solution**

| Line | Why it is written this way |
|---|---|
| `head = prev = None` | `prev` is the node visited just before, `head` will be the first node visited. Both are `None` because nothing has been visited yet. |
| `stack, cur = [], root` | The nodes that are waiting, and the current node. |
| `while stack or cur:` | Continue while a node is waiting or still has to be visited. |
| `while cur:` | Go down to the left as far as possible. |
| `stack.append(cur)` | The node waits until its left subtree is finished. |
| `cur = cur.left` | The left subtree comes before the node itself. |
| `cur = stack.pop()` | The next node in inorder. |
| `cur.left = prev` | In the list, `left` means the previous node. Overwriting is safe: the left subtree is already fully visited, so the old `left` pointer is not needed again. |
| `if prev:` | There is a node before this one. |
| `prev.right = cur` | Completes the link in the other direction, so the pair points at each other. It runs for every node except the first, which has no `prev`. |
| `head = cur` | With no `prev`, this is the very first visit, which is the leftmost node: the head of the list. It runs once. |
| `prev = cur` | After linking, this node becomes the previous one for the next visit. Doing it before the links would link a node to itself. |
| `cur = cur.right` | The right subtree comes next. This pointer is still the old one, because it is only changed when the next node is handled. |
| `return head` | The first node visited. An empty tree never sets it, so it returns `None`. |

**Brute force**

| Line | Why it is written this way |
|---|---|
| `nodes.append(node)` | Placed between the two recursive calls, which is what makes it in-order: left subtree, the node, then the right subtree. |
| `node.left = nodes[i - 1] if i else None` | The first node has no predecessor. Without the `if i`, `nodes[-1]` would wrap around to the last node. |
| `node.right = nodes[i + 1] if i + 1 < len(nodes) else None` | The last node has no successor, and `nodes[i + 1]` would be out of range. |

## Dry Run

`root = [10, 20, 30, 40, 60]`, in-order visits:

| visit | prev | links made | head |
|---|---|---|---|
| 40 | none | `40.left = None` | 40 |
| 20 | 40 | `40.right = 20`, `20.left = 40` | 40 |
| 60 | 20 | `20.right = 60`, `60.left = 20` | 40 |
| 10 | 60 | `60.right = 10`, `10.left = 60` | 40 |
| 30 | 10 | `10.right = 30`, `30.left = 10` | 40 |

The last node's `right` was already `None`, so the list ends cleanly.

## Bugs to Watch

> [!WARNING]
> * Link at visit time, after the left subtree is finished. Overwriting `cur.left` while still descending cuts the path to the left subtree.
> * Only the first node has no `prev`, so it is the one that sets `head`; do not set `head` on every visit.
> * Both directions need to be right. A forward walk can look correct while a `left` link is stale, so check the list backwards from the tail too.
> * The last node's `right` must be `None`; it is, because the last in-order node has no right child, but a version that builds a new list must set it.

## Test Cases

* Example: `root = [10, 20, 30, 40, 60]` → forwards `[40, 20, 60, 10, 30]`, backwards `[30, 10, 60, 20, 40]`
* Three nodes: `root = [1, 2, 3]` → forwards `[2, 1, 3]`, backwards `[3, 1, 2]`
* Single node: `root = [7]` → forwards `[7]`, backwards `[7]`
* Left chain: `root = [3, 2, null, 1]` → forwards `[1, 2, 3]`
* Right chain: `root = [1, null, 2, null, 3]` → forwards `[1, 2, 3]`
* Left child with a right grandchild: `root = [2, 1, null, null, 3]` → forwards `[1, 3, 2]`
* A million-node chain: no recursion limit is hit and the links are correct in both directions.

## Clarifying Questions

* Which node is the head? → The first one visited in-order: the leftmost node.
* May I make new nodes? → No: relink the existing ones; `left` and `right` change meaning.
* One node? → It is the head and both links stay `None`.
* A tree 10^6 deep? → A recursive walk overflows Python's stack; use an explicit stack.

## Follow-ups & Variations

* True `O(1)` space? → Morris traversal: thread each node's in-order predecessor to it, visit when the thread is seen again, and link visited nodes as you go. It is correct but easier to get wrong; the stack version is the one to write first.
* Circular DLL? → After the walk, join `head.left = prev` and `prev.right = head`.
* Convert a sorted list back to a balanced tree? → Pick the middle as the root and recurse on each half (the reverse operation).
* Singly linked result (`right` only)? → That is [114. Flatten Binary Tree to Linked List](../Trees/114.Flatten_Binary_Tree_to_Linked_List.md), in pre-order.

## Related

* [114. Flatten Binary Tree to Linked List](../Trees/114.Flatten_Binary_Tree_to_Linked_List.md): the pre-order, singly linked cousin
* [94. Binary Tree Inorder Traversal](../Trees/94.Binary_Tree_Inorder_Traversal.md): the traversal this relies on, recursive and iterative
* [173. Binary Search Tree Iterator](../Trees/173.Binary_Search_Tree_Iterator.md): the same explicit-stack in-order walk, one step at a time
* [GFG 1. Flatten Linked List](GFG01.Flatten_Linked_List.md): another in-place relinking
