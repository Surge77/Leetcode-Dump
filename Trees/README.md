# Trees & BST

Recursion on left and right subtrees (DFS) or level by level (BFS); BST order gives sorted traversal and O(h) search. Cue: depth, paths, ancestors, level views, validating or building trees.

## Recognise it

* Anything on a binary tree: depth, diameter, paths, balanced, symmetric, lowest common ancestor.
* "Level by level", "right side view", "zigzag": BFS.
* BST: "k-th smallest", "validate", "inorder successor", range sums. Inorder traversal is sorted.
* Many ancestor queries on a big tree: binary lifting.

## Core idea

Most tree problems are one recursive function: compute something for the left and right subtrees, combine them, and return it to the parent. Decide what each call returns versus what you record globally (e.g. return the height, record the best diameter). Blocks B and D are the recursive walks rewritten with an explicit stack, which most notes here use because Python stops recursing at depth 1000.

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. Return a value up the tree (Diameter of Binary Tree)

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right


def diameter(root):  # edges on the longest path between any two nodes
    best = 0  # (1)

    def height(node):  # nodes on the longest path from `node` down to a leaf
        nonlocal best  # (2)
        if not node:  # (3)
            return 0
        left, right = height(node.left), height(node.right)  # (4)
        best = max(best, left + right)  # (5)
        return 1 + max(left, right)  # (6)

    height(root)  # (7)
    return best


t = TreeNode(1, TreeNode(2, TreeNode(4), TreeNode(5)), TreeNode(3))
assert diameter(t) == 3 and diameter(TreeNode(1)) == 0 and diameter(None) == 0
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | The answer, kept outside the recursion | What a call returns (a height) is not what the problem asks for (the best path that bends at some node), so the answer is recorded on the side. |
| 2 | Let the inner function rebind `best` | Without `nonlocal`, line 5 would create a local `best` and the outer one would stay 0. |
| 3 | An empty subtree has height 0 | One base case lets every node treat both children alike: no `if node.left` tests anywhere. |
| 4 | Ask both children first | Post-order: a node can only be computed once its subtrees are. |
| 5 | Record the path that bends at this node | It goes down the left side and down the right side, so its length in edges is `left + right`. |
| 6 | Return the height to the parent | A parent can extend only one side, so it receives the taller one plus this node. Returned and recorded values differ: that is the whole idea. |
| 7 | Run it for its side effect | Only `best` is wanted; the returned height of the root is thrown away. |

### Trace: the tree `1 / (2 / (4, 5), 3)`

| node | left | right | `best` after | returns |
|---|---|---|---|---|
| 4 | 0 | 0 | 0 | 1 |
| 5 | 0 | 0 | 0 | 1 |
| 2 | 1 | 1 | 2 | 2 |
| 3 | 0 | 0 | 2 | 1 |
| 1 | 2 | 1 | 3 | 3 |

The longest path is 4, 2, 1, 3: **3** edges. Balanced Binary Tree, Binary Tree Maximum Path Sum and Maximum Sum BST have the same shape; the notes here run it without recursion (an `order` list built from the root, then `for node in reversed(order)` with `height = {None: 0}`) so deep trees cannot overflow the stack.

### B. Carry state down with an explicit stack (Path Sum)

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right


def has_path_sum(root, target):  # does a root-to-leaf path add up to target?
    stack = [(root, target)] if root else []  # (1)
    while stack:  # (2)
        node, rest = stack.pop()  # (3)
        rest -= node.val  # (4)
        if not node.left and not node.right and rest == 0:  # (5)
            return True
        for child in (node.left, node.right):  # (6)
            if child:  # (7)
                stack.append((child, rest))  # (8)
    return False  # (9)


t = TreeNode(5, TreeNode(4), TreeNode(8, TreeNode(13), TreeNode(4)))
assert has_path_sum(t, 17) and has_path_sum(t, 9) and not has_path_sum(t, 5) and not has_path_sum(None, 0)
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | A stack of `(node, state)` pairs | The state a node needs from its ancestors travels with it, like a parameter of a recursive call. `if root else []` handles the empty tree. |
| 2 | Loop until nothing is waiting | This replaces the recursion, and the depth is no longer limited by Python's recursion limit. |
| 3 | Take the newest node with its state | `pop()` is last in, first out, so the walk goes depth first. |
| 4 | Fold this node into the state | The state is a function of the path from the root: here the sum still needed. |
| 5 | Leaf test, then the check | A leaf has **no** children; a node with one child is not a leaf. This is the usual wrong answer. |
| 6 | Visit both children | The order only decides which side is walked first. |
| 7 | Skip a missing child | Pushing `None` would crash at `node.val` on line 4. |
| 8 | The child gets this node's state | Both children start from the same `rest`; they never see each other's. |
| 9 | No leaf matched | Reached only after every root-to-leaf path was checked. |

### Trace: `target = 17` on the tree `5 / (4, 8 / (13, 4))`

| pop | `rest` after line 4 | leaf? | pushed |
|---|---|---|---|
| 5 | 12 | no | (4, 12), (8, 12) |
| 8 | 4 | no | (13, 4), (4, 4) |
| 4 (under 8) | 0 | yes, and `rest == 0` | return **True** |

### C. Level by level with a queue (Binary Tree Level Order Traversal)

```python
from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right


def level_order(root):
    out, q = [], deque([root] if root else [])  # (1)
    while q:  # (2)
        level = []  # (3)
        for _ in range(len(q)):  # (4)
            node = q.popleft()  # (5)
            level.append(node.val)  # (6)
            for child in (node.left, node.right):  # (7)
                if child:
                    q.append(child)  # (8)
        out.append(level)  # (9)
    return out


t = TreeNode(1, TreeNode(2, TreeNode(4), TreeNode(5)), TreeNode(3))
assert level_order(t) == [[1], [2, 3], [4, 5]] and level_order(None) == []
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | A queue holding the current level; the answer list | `deque` makes `popleft` O(1); `list.pop(0)` is O(n). An empty tree gives an empty queue. |
| 2 | One pass of the loop per level | When the queue is empty there are no deeper levels. |
| 3 | A fresh record for this level | This is what separates levels in the output. |
| 4 | Take exactly the nodes that are in the queue now | `len(q)` is read once, before line 8 adds the next level, so the loop sees this level and nothing else. |
| 5 | Oldest node first | First in, first out is what keeps the levels in order. |
| 6 | The per-node action | The one line that changes between problems. |
| 7 | Both children, left first | Left to right order within the next level. |
| 8 | Children join the back | They are processed only after every node of this level. |
| 9 | Close the level | `len(out)` is the number of levels, which is the depth. |

### Trace: the tree `1 / (2 / (4, 5), 3)`

| level | queue at the start | recorded | queue after |
|---|---|---|---|
| 1 | [1] | [1] | [2, 3] |
| 2 | [2, 3] | [2, 3] | [4, 5] |
| 3 | [4, 5] | [4, 5] | [] |

### D. A BST in sorted order with an explicit stack (Kth Smallest Element in a BST)

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right


def kth_smallest(root, k):  # k counts from 1
    stack, node = [], root  # (1)
    while stack or node:  # (2)
        while node:  # (3)
            stack.append(node)
            node = node.left
        node = stack.pop()  # (4)
        k -= 1  # (5)
        if k == 0:  # (6)
            return node.val
        node = node.right  # (7)


t = TreeNode(5, TreeNode(3, TreeNode(2), TreeNode(4)), TreeNode(6))
assert [kth_smallest(t, k) for k in range(1, 6)] == [2, 3, 4, 5, 6]
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `stack` holds ancestors still to be visited; `node` is where we are | The stack replaces the recursion. `node` is the next subtree to explore, or `None`. |
| 2 | Continue while either has work | `node` is `None` after walking off a leaf, but the stack may still hold ancestors. |
| 3 | Go left as far as possible, stacking every node passed | The smallest values are at the far left, and every ancestor comes after its left subtree. |
| 4 | Pop: the next node in sorted order | Everything smaller (its left subtree and the earlier ancestors) has already been visited. |
| 5 | Count this node | Lines 3-4 hand out nodes smallest first, so the k-th one counted is the k-th smallest. |
| 6 | The action at a visit | Stop early: O(h + k) instead of walking the whole tree. |
| 7 | Move to the right subtree | Its values are larger than this node and smaller than the ancestors still on the stack; line 3 then runs again on it. |

### Trace: `k = 3` on the BST `5 / (3 / (2, 4), 6)`

| pop | stack before the pop | `k` after | next |
|---|---|---|---|
| 2 | [5, 3, 2] | 2 | right child of 2 is empty |
| 3 | [5, 3] | 1 | go right to 4 |
| 4 | [5, 4] | 0 | return **4** |

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| Value passed up | A: lines 4-6 | a height; a height plus a recorded best (Diameter, Max Path Sum with `max(0, gain)`); a tuple `(min, max, sum)` (Maximum Sum BST) |
| State passed down | B: lines 1, 4, 8 | sum still needed (Path Sum); number so far `number * 10 + val` (Sum Root to Leaf); maximum so far (Count Good Nodes); `(lo, hi)` bounds (Validate BST, Construct BST from Preorder) |
| Action at a node | B: line 5, C: line 6, D: line 6 | leaf check; the node's value, a running sum, the last node of the level (Right Side View) |
| Undo on the way out | B: line 3 | push `(node, state, True)` before the children and undo on that entry (Path Sum II, III) |
| What to record per level | C: lines 3, 6, 9 | the values; their sum or average; the number of levels (Maximum Depth); a flipped direction (Zigzag) |
| Sorted order or a path down a BST | D | in-order for k-th smallest, minimum gap, iterator; for search, insert, LCA of a BST and successor, no stack: `node = node.left if val < node.val else node.right` |
| Parents | B: line 8 | store `parent[child] = node` while walking, then BFS as in Graphs (LCA, Distance K, Amount of Time) |

## Pitfalls

* Validating a BST needs bounds passed down, not just a parent–child comparison.
* Deep skewed trees overflow Python's recursion limit: switch to an explicit stack.
* Path problems: say whether a path must pass through the root or may start anywhere.

<!-- generated:ladder -->

### Problems, easiest first (52: 17 easy, 28 medium, 7 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 94 | [Binary Tree Inorder Traversal](94.Binary_Tree_Inorder_Traversal.md) | Easy | tree-dfs, stack | A2Z | Review |
| 100 | [Same Tree](100.Same_Tree.md) | Easy | tree-dfs | N150 TI150 A2Z G169 | Re-check |
| 101 | [Symmetric Tree](101.Symmetric_Tree.md) | Easy | tree-dfs | TI150 A2Z G169 | Review |
| 104 | [Maximum Depth of Binary Tree](104.Maximum_Depth_of_Binary_Tree.md) | Easy | tree-dfs, tree-bfs | N150 TI150 A2Z G169 LC75 | Re-check |
| 110 | [Balanced Binary Tree](110.Balanced_Binary_Tree.md) | Easy | tree-dfs, dp-tree | N150 A2Z G169 | Review |
| 112 | [Path Sum](112.Path_Sum.md) | Easy | tree-dfs | TI150 | Review |
| 144 | [Binary Tree Preorder Traversal](144.Binary_Tree_Preorder_Traversal.md) | Easy | tree-dfs, stack | A2Z | Review |
| 145 | [Binary Tree Postorder Traversal](145.Binary_Tree_Postorder_Traversal.md) | Easy | tree-dfs, stack | A2Z | Review |
| 226 | [Invert Binary Tree](226.Invert_Binary_Tree.md) | Easy | tree-dfs | N150 TI150 G169 | Re-check |
| 257 | [Binary Tree Paths](257.Binary_Tree_Paths.md) | Easy | tree-dfs, backtracking | A2Z | Review |
| 530 | [Minimum Absolute Difference in BST](530.Minimum_Absolute_Difference_in_BST.md) | Easy | bst, tree-dfs | TI150 | Review |
| 543 | [Diameter of Binary Tree](543.Diameter_of_Binary_Tree.md) | Easy | tree-dfs, dp-tree | N150 A2Z G169 | Review |
| 572 | [Subtree of Another Tree](572.Subtree_of_Another_Tree.md) | Easy | tree-dfs | N150 G169 | Re-check |
| 637 | [Average of Levels in Binary Tree](637.Average_of_Levels_in_Binary_Tree.md) | Easy | tree-bfs | TI150 | Review |
| 653 | [Two Sum IV - Input is a BST](653.Two_Sum_IV_-_Input_is_a_BST.md) | Easy | bst, hashing | A2Z | Review |
| 700 | [Search in a Binary Search Tree](700.Search_in_a_Binary_Search_Tree.md) | Easy | bst | A2Z LC75 | Review |
| 872 | [Leaf-Similar Trees](872.Leaf-Similar_Trees.md) | Easy | tree-dfs | LC75 | Review |
| 98 | [Validate Binary Search Tree](98.Validate_Binary_Search_Tree.md) | Medium | bst, tree-bfs | N150 TI150 A2Z G169 | Re-check |
| 99 | [Recover Binary Search Tree](99.Recover_Binary_Search_Tree.md) | Medium | bst, tree-dfs | A2Z | Review |
| 102 | [Binary Tree Level Order Traversal](102.Binary_Tree_Level_Order_Traversal.md) | Medium | tree-bfs | N150 TI150 A2Z G169 | Review |
| 103 | [Binary Tree Zigzag Level Order Traversal](103.Binary_Tree_Zigzag_Level_Order_Traversal.md) | Medium | tree-bfs | TI150 A2Z G169 | Review |
| 106 | [Construct Binary Tree from Inorder and Postorder Traversal](106.Construct_Binary_Tree_from_Inorder_and_Postorder_Traversal.md) | Medium | tree-dfs, divide-and-conquer, stack | TI150 A2Z | Review |
| 113 | [Path Sum II](113.Path_Sum_II.md) | Medium | tree-dfs, backtracking | G169 | Review |
| 114 | [Flatten Binary Tree to Linked List](114.Flatten_Binary_Tree_to_Linked_List.md) | Medium | tree-dfs, linked-list | TI150 A2Z | Review |
| 116 | [Populating Next Right Pointers in Each Node](116.Populating_Next_Right_Pointers_in_Each_Node.md) | Medium | tree-bfs, linked-list |  | Review |
| 117 | [Populating Next Right Pointers in Each Node II](117.Populating_Next_Right_Pointers_in_Each_Node_II.md) | Medium | tree-bfs, linked-list | TI150 | Review |
| 129 | [Sum Root to Leaf Numbers](129.Sum_Root_to_Leaf_Numbers.md) | Medium | tree-dfs | TI150 | Review |
| 173 | [Binary Search Tree Iterator](173.Binary_Search_Tree_Iterator.md) | Medium | bst, stack, design | TI150 | Review |
| 199 | [Binary Tree Right Side View](199.Binary_Tree_Right_Side_View.md) | Medium | tree-bfs | N150 TI150 A2Z G169 LC75 | Re-check |
| 222 | [Count Complete Tree Nodes](222.Count_Complete_Tree_Nodes.md) | Medium | tree-dfs, binary-search | TI150 A2Z | Review |
| 230 | [Kth Smallest Element in a BST](230.Kth_Smallest_Element_in_a_BST.md) | Medium | bst, tree-dfs | N150 TI150 A2Z G169 | Re-check |
| 235 | [Lowest Common Ancestor of a Binary Search Tree](235.Lowest_Common_Ancestor_of_a_Binary_Search_Tree.md) | Medium | bst | N150 A2Z G169 | Re-check |
| 236 | [Lowest Common Ancestor of a Binary Tree](236.Lowest_Common_Ancestor_of_a_Binary_Tree.md) | Medium | tree-dfs, hashing | TI150 A2Z G169 LC75 | Review |
| 285 | [Inorder Successor in BST](285.Inorder_Successor_in_BST.md) | Medium | bst | G169 | Review |
| 437 | [Path Sum III](437.Path_Sum_III.md) | Medium | tree-dfs, prefix-sum, hashing | G169 LC75 | Review |
| 450 | [Delete Node in a BST](450.Delete_Node_in_a_BST.md) | Medium | bst | A2Z LC75 | Review |
| 662 | [Maximum Width of Binary Tree](662.Maximum_Width_of_Binary_Tree.md) | Medium | tree-bfs | A2Z G169 | Review |
| 701 | [Insert into a Binary Search Tree](701.Insert_into_a_Binary_Search_Tree.md) | Medium | bst | A2Z | Review |
| 863 | [All Nodes Distance K in Binary Tree](863.All_Nodes_Distance_K_in_Binary_Tree.md) | Medium | tree-bfs, graph-bfs, hashing | A2Z G169 | Review |
| 1008 | [Construct Binary Search Tree from Preorder Traversal](1008.Construct_Binary_Search_Tree_from_Preorder_Traversal.md) | Medium | bst, recursion | A2Z | Review |
| 1161 | [Maximum Level Sum of a Binary Tree](1161.Maximum_Level_Sum_of_a_Binary_Tree.md) | Medium | tree-bfs | LC75 | Review |
| 1372 | [Longest ZigZag Path in a Binary Tree](1372.Longest_ZigZag_Path_in_a_Binary_Tree.md) | Medium | tree-dfs, dp-tree | LC75 | Review |
| 1448 | [Count Good Nodes in Binary Tree](1448.Count_Good_Nodes_in_Binary_Tree.md) | Medium | tree-dfs | N150 LC75 | Review |
| 2385 | [Amount of Time for Binary Tree to Be Infected](2385.Amount_of_Time_for_Binary_Tree_to_Be_Infected.md) | Medium | tree-bfs, graph-bfs |  | Review |
| 2471 | [Minimum Number of Operations to Sort a Binary Tree by Level](2471.Minimum_Number_of_Operations_to_Sort_a_Binary_Tree_by_Level.md) | Medium | tree-bfs, sorting |  | Review |
| 124 | [Binary Tree Maximum Path Sum](124.Binary_Tree_Maximum_Path_Sum.md) | Hard | dp-tree, tree-dfs | N150 TI150 A2Z G169 | Review |
| 297 | [Serialize and Deserialize Binary Tree](297.Serialize_and_Deserialize_Binary_Tree.md) | Hard | tree-bfs, design, strings | N150 A2Z G169 | Review |
| 987 | [Vertical Order Traversal of a Binary Tree](987.Vertical_Order_Traversal_of_a_Binary_Tree.md) | Hard | tree-dfs, sorting | A2Z | Review |
| 1373 | [Maximum Sum BST in Binary Tree](1373.Maximum_Sum_BST_in_Binary_Tree.md) | Hard | tree-dfs, bst, dp-tree |  | Review |
| 1483 | [Kth Ancestor of a Tree Node](1483.Kth_Ancestor_of_a_Tree_Node.md) | Hard | binary-lifting |  | Review |
| 2836 | [Maximize Value of Function in a Ball Passing Game](2836.Maximize_Value_of_Function_in_a_Ball_Passing_Game.md) | Hard | binary-lifting |  | Review |
| 2846 | [Minimum Edge Weight Equilibrium Queries in a Tree](2846.Minimum_Edge_Weight_Equilibrium_Queries_in_a_Tree.md) | Hard | binary-lifting, prefix-sum |  | Review |

### Same pattern, filed elsewhere (6)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 108 | [Convert Sorted Array to Binary Search Tree](../Divide_and_Conquer/108.Convert_Sorted_Array_to_Binary_Search_Tree.md) | Easy | Divide and Conquer | Review |
| 105 | [Construct Binary Tree from Preorder and Inorder Traversal](../Divide_and_Conquer/105.Construct_Binary_Tree_from_Preorder_and_Inorder_Traversal.md) | Medium | Divide and Conquer | Re-check |
| 337 | [House Robber III](../DP_Advanced/337.House_Robber_III.md) | Medium | DP Advanced | Review |
| 834 | [Sum of Distances in Tree](../DP_Advanced/834.Sum_of_Distances_in_Tree.md) | Hard | DP Advanced | Review |
| 968 | [Binary Tree Cameras](../DP_Advanced/968.Binary_Tree_Cameras.md) | Hard | DP Advanced | Review |
| 1569 | [Number of Ways to Reorder Array to Get Same BST](../Math/1569.Number_of_Ways_to_Reorder_Array_to_Get_Same_BST.md) | Hard | Math | Review |

<!-- /generated:ladder -->
