# Divide & Conquer, Meet in the Middle

Split into halves, solve each recursively, combine; meet in the middle enumerates each half of a search space and joins them. Cue: merge sort, building trees from traversals, fast power, n ≈ 40 subset problems.

## Recognise it

* Sort, count inversions, merge k lists, build a tree from traversals, compute `x^n` quickly: split in half, solve each half, combine.
* Subset problems with n ≈ 40 (2⁴⁰ is too many, 2²⁰ per half is fine): **meet in the middle**.

## Core idea

`T(n) = 2T(n/2) + O(n)` gives O(n log n). Meet in the middle enumerates all subset sums of each half, sorts both lists, and joins them with two pointers (or sorts one and binary-searches it for each sum of the other): O(2^(n/2) · n).

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. Merge sort that counts while merging (Sort an Array, Merge k Sorted Lists)

```python
def sort_and_count(xs):  # (sorted copy, pairs i < j with xs[i] > xs[j])
    if len(xs) <= 1:  # (1)
        return xs, 0
    mid = len(xs) // 2  # (2)
    left, a = sort_and_count(xs[:mid])  # (3)
    right, b = sort_and_count(xs[mid:])
    out, i, j, cross = [], 0, 0, 0  # (4)
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:  # (5)
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
            cross += len(left) - i  # (6)
    out += left[i:] + right[j:]  # (7)
    return out, a + b + cross  # (8)


assert sort_and_count([5, 2, 4, 1]) == ([1, 2, 4, 5], 5)
assert sort_and_count([2, 2, 1]) == ([1, 2, 2], 2)
assert sort_and_count([1, 2, 3]) == ([1, 2, 3], 0) and sort_and_count([]) == ([], 0)
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Zero or one element: already sorted, no pairs | Without a base case the recursion never ends. |
| 2 | Split in half | For length 2 or more both halves are non-empty, so each call gets a strictly smaller list. |
| 3 | Solve both halves | Trust the recursion: each half comes back sorted, with its own out-of-order pairs counted. Only pairs with one element in each half are left to count. |
| 4 | Output list, one pointer per half, pairs found across the halves | |
| 5 | Take from the left on ties | `<=` keeps equal values in their original order (a stable sort), and equal values are not out of order, so a tie must not be counted. |
| 6 | **The counting line**: `right[j]` goes ahead of every left element not yet taken | `left[i:]` is sorted and `left[i] > right[j]`, so all of `left[i:]` is larger than `right[j]` and sat before it: `len(left) - i` pairs in one addition. This is why the halves must be sorted before counting. |
| 7 | One half ran out: the rest of the other goes on as it is | It is already sorted, and only one of the two slices is non-empty. No pair is missed: a leftover right element is not smaller than any left element, and every right element already counted the left elements above it on line 6. |
| 8 | Inside left + inside right + across | Every out-of-order pair has both elements in the left half, both in the right, or one in each. |

### Trace: `[5, 2, 4, 1]`

| merge | `left`, `right` | steps | pairs added | `out` |
|---|---|---|---|---|
| `[5, 2]` | `[5]`, `[2]` | 5 <= 2 is false: take 2, `cross += 1 - 0`; rest `[5]` | 1 | `[2, 5]` |
| `[4, 1]` | `[4]`, `[1]` | 4 <= 1 is false: take 1, `cross += 1`; rest `[4]` | 1 | `[1, 4]` |
| whole list | `[2, 5]`, `[1, 4]` | take 1 (`cross += 2`); take 2; 5 <= 4 is false: take 4 (`cross += 1`); rest `[5]` | 3 | `[1, 2, 4, 5]` |

Total 1 + 1 + 3 = **5** pairs.

### B. Build a tree from a range (Construct Binary Tree from Preorder and Inorder)

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right


def build_tree(preorder, inorder):  # values are distinct
    pos = {v: i for i, v in enumerate(inorder)}  # (1)
    it = iter(preorder)  # (2)

    def build(lo, hi):  # the subtree whose inorder values are inorder[lo..hi]
        if lo > hi:  # (3)
            return None
        val = next(it)  # (4)
        mid = pos[val]  # (5)
        left = build(lo, mid - 1)  # (6)
        right = build(mid + 1, hi)  # (7)
        return TreeNode(val, left, right)

    return build(0, len(inorder) - 1)


def shape(t):  # nested tuples, to compare trees
    return None if t is None else (t.val, shape(t.left), shape(t.right))


tree = build_tree([3, 9, 20, 15, 7], [9, 3, 15, 20, 7])
assert shape(tree) == (3, (9, None, None), (20, (15, None, None), (7, None, None)))
assert build_tree([], []) is None
assert shape(build_tree([1, 2], [2, 1])) == (1, (2, None, None), None)
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Where each value sits in the inorder list | Finding the root by searching the list costs O(n) per node, O(n^2) overall; the dict makes it O(1). |
| 2 | Hand out the preorder values one at a time | Preorder is read left to right exactly once across all the calls. An iterator keeps that position without a counter shared between calls. |
| 3 | Empty range: no subtree | The base case takes nothing from the preorder list. |
| 4 | The next unused preorder value is this subtree's root | Preorder lists a root before everything below it. |
| 5 | The root's inorder position splits the range | `lo..mid - 1` is the left subtree, `mid + 1..hi` the right one. |
| 6 | Build the left subtree first | Preorder lists the whole left subtree before the right one. Building the right side first would hand the left subtree's values to it. |
| 7 | Then the right subtree | It uses what is left of the preorder list. |

### Trace: preorder `[3, 9, 20, 15, 7]`, inorder `[9, 3, 15, 20, 7]`

| call `build(lo, hi)` | next preorder | `mid` | what happens |
|---|---|---|---|
| (0, 4) | 3 | 1 | left is (0, 0), right is (2, 4) |
| (0, 0) | 9 | 0 | both children are empty ranges: leaf 9 |
| (2, 4) | 20 | 3 | left is (2, 2), right is (4, 4) |
| (2, 2) | 15 | 2 | leaf 15 |
| (4, 4) | 7 | 4 | leaf 7; back up: node 20, then root **3** |

### C. Meet in the middle (Closest Subsequence Sum)

```python
def min_abs_diff(nums, goal):  # closest subsequence sum to goal; the empty subsequence counts
    def subset_sums(part):
        sums = [0]  # (1)
        for x in part:
            sums += [s + x for s in sums]  # (2)
        return sorted(sums)

    half = len(nums) // 2  # (3)
    left, right = subset_sums(nums[:half]), subset_sums(nums[half:])  # (4)
    best, i, j = float("inf"), 0, len(right) - 1  # (5)
    while i < len(left) and j >= 0:  # (6)
        total = left[i] + right[j]
        best = min(best, abs(total - goal))  # (7)
        if total < goal:  # (8)
            i += 1
        elif total > goal:  # (9)
            j -= 1
        else:  # (10)
            return 0
    return best


assert min_abs_diff([7, -9, 15, -2], -5) == 1
assert min_abs_diff([5, -7, 3, 5], 6) == 0
assert min_abs_diff([1, 2, 3], -7) == 7
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Start with the empty subset's sum | The empty subset must be on both sides, or answers that use only one half are never formed. |
| 2 | Every existing subset, with and without `x` | The list doubles per element: 2^m sums for m elements. The comprehension is built before `+=` extends the list, so it reads the old one. |
| 3 | Split the numbers in half | 2^40 subsets is too many; two lists of 2^20 are small. |
| 4 | All sums of each half, sorted | Sorted order is what lets one pass over both lists join them. |
| 5 | `i` at the smallest left sum, `j` at the largest right sum | The two pointers walk towards each other; together they visit the best partner of every left sum. |
| 6 | Stop when either pointer runs off its list | |
| 7 | Compare this combined sum to the goal | One side's subset plus the other side's subset is a subsequence of the whole array. |
| 8 | Too small: only a bigger left sum can help | A smaller right sum would be even further below. |
| 9 | Too big: only a smaller right sum can help | The right sum just used is too big for this left sum and for every larger one. |
| 10 | Exactly on the goal | Nothing beats 0. This branch is also required: with neither pointer moving the loop would never end. |

### Trace: `nums = [7, -9, 15, -2]`, `goal = -5`, `left = [-9, -2, 0, 7]`, `right = [-2, 0, 13, 15]`

| `i` | `j` | `left[i] + right[j]` | gap to goal | `best` | move |
|---|---|---|---|---|---|
| 0 | 3 | -9 + 15 = 6 | 11 | 11 | too big: `j = 2` |
| 0 | 2 | -9 + 13 = 4 | 9 | 9 | too big: `j = 1` |
| 0 | 1 | -9 + 0 = -9 | 4 | 4 | too small: `i = 1` |
| 1 | 1 | -2 + 0 = -2 | 3 | 3 | too big: `j = 0` |
| 1 | 0 | -2 + -2 = -4 | 1 | **1** | too big: `j = -1`, stop |

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| What is split | A: line 2 | the middle of a list (Sort an Array); a linked list cut by size 1, 2, 4, ... bottom-up in place of recursion (Sort List); k lists merged in pairs, round after round (Merge k Sorted Lists) |
| The combine step | A: lines 4-7 | merge two sorted halves; for linked lists `tail.next = a or b` and the same `<=` for stability |
| What to count while merging | A: line 6 | out-of-order pairs; Reverse Pairs needs a separate pass that counts `left[i] > 2 * right[j]` before merging, since the merge orders by value, not by double |
| The range to build | B: lines 3-7 | `lo..hi` of the inorder list; `mid = (lo + hi) // 2` is the root and `nums[mid]` its value (Convert Sorted Array to BST); a square block split into four quadrants, collapsed to a leaf when all four are equal leaves (Construct Quad Tree) |
| What each half lists | C: lines 1-2 | all subset sums (Closest Subsequence Sum); sums grouped by subset size with `combinations`, joined by `bisect_left` in the matching group (Partition Array Into Two Arrays to Minimize Sum Difference) |
| Halving a number | | Pow(x, n): loop over the bits of `abs(n)`: `if N % 2: result *= x`, then `x *= x` and `N //= 2`; invert the result for a negative `n` |

## Pitfalls

* Slicing copies (`xs[:mid]`) cost O(n) each level; fine for O(n log n), but pass indices in hot paths.
* `fast_pow` with negative exponents and `n = -2³¹` (overflow in Java when negating).
* Meet in the middle: include the empty subset on both sides.

<!-- generated:ladder -->

### Problems, easiest first (9: 1 easy, 5 medium, 3 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 108 | [Convert Sorted Array to Binary Search Tree](108.Convert_Sorted_Array_to_Binary_Search_Tree.md) | Easy | divide-and-conquer, bst | TI150 G169 | Review |
| 50 | [Pow(x, n)](50.Powx_n.md) | Medium | divide-and-conquer, math | N150 TI150 A2Z G169 | Re-check |
| 105 | [Construct Binary Tree from Preorder and Inorder Traversal](105.Construct_Binary_Tree_from_Preorder_and_Inorder_Traversal.md) | Medium | divide-and-conquer, tree-dfs, hashing | N150 TI150 A2Z G169 | Re-check |
| 148 | [Sort List](148.Sort_List.md) | Medium | merge-sort, linked-list, divide-and-conquer | TI150 A2Z G169 | Review |
| 427 | [Construct Quad Tree](427.Construct_Quad_Tree.md) | Medium | divide-and-conquer, matrix | TI150 | Review |
| 912 | [Sort an Array](912.Sort_an_Array.md) | Medium | merge-sort, divide-and-conquer, sorting | A2Z | Review |
| 23 | [Merge k Sorted Lists](23.Merge_k_Sorted_Lists.md) | Hard | divide-and-conquer, linked-list, heap | N150 TI150 A2Z G169 | Re-check |
| 1755 | [Closest Subsequence Sum](1755.Closest_Subsequence_Sum.md) | Hard | meet-in-the-middle, two-pointers, sorting |  | Review |
| 2035 | [Partition Array Into Two Arrays to Minimize Sum Difference](2035.Partition_Array_Into_Two_Arrays_to_Minimize_Sum_Difference.md) | Hard | meet-in-the-middle, binary-search |  | Review |

### Same pattern, filed elsewhere (5)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 190 | [Reverse Bits](../Bit_Manipulation/190.Reverse_Bits.md) | Easy | Bit Manipulation | Re-check |
| 106 | [Construct Binary Tree from Inorder and Postorder Traversal](../Trees/106.Construct_Binary_Tree_from_Inorder_and_Postorder_Traversal.md) | Medium | Trees | Review |
| 315 | [Count of Smaller Numbers After Self](../Range_Queries/315.Count_of_Smaller_Numbers_After_Self.md) | Hard | Range Queries | Review |
| 327 | [Count of Range Sum](../Range_Queries/327.Count_of_Range_Sum.md) | Hard | Range Queries | Review |
| 493 | [Reverse Pairs](../Range_Queries/493.Reverse_Pairs.md) | Hard | Range Queries | Review |

<!-- /generated:ladder -->
