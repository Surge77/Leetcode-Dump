---
difficulty: Medium
tags: [linked-list, divide-and-conquer]
---

# GFG 1. Flatten Linked List

**Link:** [GeeksforGeeks: Flatten Linked List](https://www.geeksforgeeks.org/problems/flattening-a-linked-list/1)
**Sheets:** Striver A2Z, Apna College 375, Arsh Goyal, Love Babbar 450

## Problem Statement

A list of lists: `n` head nodes are chained through `next`, and under each head hangs a chain joined through `bottom`. Every chain is sorted in non-decreasing order, and so are the heads. Merge all the nodes into one sorted chain that is joined only through `bottom`, and return its head (`None` when `n = 0`). The judge prints the result by following `bottom`.

* **Example:** heads `5, 10, 19, 28` with bottom chains `5 → 7 → 8 → 30`, `10`, `19 → 22 → 50`, `28` → `5 → 7 → 8 → 10 → 19 → 22 → 28 → 30 → 50`
* **Constraints:** `0 ≤ n ≤ 10^4`, each chain has `1` to `50` nodes, `1 ≤ data ≤ 5 · 10^5`, so up to `5 · 10^5` nodes. GFG expects `O(n · m · log n)` time.
* **Signature:** `flatten(self, head)`, GFG's current Python name. Nodes have `data`, `next` and `bottom`; the judge supplies the `Node` class and the note's code only relinks existing nodes.

## Recognition Signal

> [!TIP]
> "Several sorted sequences, one sorted result" → merge. With many sequences, merge them in pairs (as merge sort does) instead of folding them in one at a time.

## Approach Ladder

| Step | Idea | Time | Space |
|---|---|---|---|
| Brute force | Collect every node, sort by `data`, relink through `bottom`. | O(N log N) | O(N) |
| Better | Merge the chains into a running result one at a time. It uses the sorted order but rescans the result each time. | O(N · n) | O(1) |
| Optimal | Merge neighboring chains in rounds: `n` chains, then `n / 2`, then `n / 4`, until one is left. | O(N log n) | O(n) |

`N` is the total number of nodes.

## How It Works

**Merge one by one** uses that every chain is already sorted. Begin with an empty result, and merge the next chain into it, like in merge sort. The result grows, and each merge goes through it again. With `n` chains the first nodes are visited up to `n` times, so the time is O(N × n) for `N` nodes in total. For 10,000 chains this is too slow. The optimized solution uses the same merge, but it joins chains of similar length.

**Optimized solution.** Every node in the upper row is the beginning of a sorted chain. First separate these chains by cutting the links between them. Then combine them in pairs, as in merge sort: two sorted chains become one by always taking the smaller first node. After each round, only half as many chains are left, until there is only one. Every node is handled once per round. With `n` chains and `N` nodes in total, the time is O(N log n), and only links are changed.

## Code Snippet (Brute Force)

```python
class Solution:
    def flatten(self, head):
        nodes = []
        while head:  # each head, then the chain under it
            nxt = head.next
            head.next = None
            cur = head
            while cur:
                nodes.append(cur)
                cur = cur.bottom
            head = nxt
        nodes.sort(key=lambda node: node.data)
        for a, b in zip(nodes, nodes[1:]):
            a.bottom = b
        if nodes:
            nodes[-1].bottom = None  # the largest node still points at an old neighbor
        return nodes[0] if nodes else None
```

## Code Snippet (Merge One by One)

```python
class Solution:
    def flatten(self, head):
        result = None
        while head:
            rest = head.next
            head.next = None
            result = self.merge(result, head)
            head = rest
        return result

    def merge(self, a, b):  # two sorted chains, linked by bottom; b is not empty
        if not a or b.data < a.data:
            a, b = b, a
        first = last = a
        a = a.bottom
        while a and b:
            if b.data < a.data:
                a, b = b, a
            last.bottom = a
            last = a
            a = a.bottom
        last.bottom = a or b
        return first
```

## Code Snippet (Optimized)

```python
class Solution:
    def flatten(self, head):
        chains = []
        while head:  # cut the `next` links: one entry per chain
            chains.append(head)
            nxt = head.next
            head.next = None
            head = nxt
        while len(chains) > 1:  # merge neighbors: n chains, then n / 2, then n / 4 ...
            merged = [self.merge(chains[i], chains[i + 1]) for i in range(0, len(chains) - 1, 2)]
            if len(chains) % 2:
                merged.append(chains[-1])
            chains = merged
        return chains[0] if chains else None

    def merge(self, a, b):
        if a.data > b.data:
            a, b = b, a
        head = tail = a  # `a` is now the chain with the smaller first node
        a = a.bottom
        while a and b:
            if a.data <= b.data:
                tail.bottom = a
                a = a.bottom
            else:
                tail.bottom = b
                b = b.bottom
            tail = tail.bottom
        tail.bottom = a or b  # hang whatever is left
        return head
```

## Code, line by line

**Brute force**

| Line | Why it is written this way |
|---|---|
| `head.next = None` | Detach each head from the row so only `bottom` links matter. `nxt` was saved before, so the walk can continue to the next head. |
| `nodes.sort(key=lambda node: node.data)` | Sort the node objects, not just the values, so the same nodes are relinked and nothing is copied. |
| `nodes[-1].bottom = None` | The largest node still points at whatever followed it in the old chain. Without this the result would not end where it should. |

**Merge One by One**

| Line | Why it is written this way |
|---|---|
| `result = None` | No chain has been merged yet. |
| `while head:` | One round for each chain. |
| `rest = head.next` | Remember the next chain before the link is cut. |
| `head.next = None` | The result must use only the bottom links. |
| `result = self.merge(result, head)` | The result stays sorted after every merge. |
| `head = rest` | Go on with the next chain. |
| `return result` | All chains in one. |
| `if not a or b.data < a.data:` | Let a be the chain with the smaller first node. |
| `a, b = b, a` | Only the names change, not the nodes. |
| `first = last = a` | The smallest node begins the result. |
| `a = a.bottom` | This node is used. |
| `while a and b:` | Both chains still have nodes. |
| `if b.data < a.data:` | The smaller node is always called a. |
| `last.bottom = a` | Hang the smaller node on the result. |
| `last = a` | It is the new end of the result. |
| `last.bottom = a or b` | The rest of one chain is already sorted. |
| `return first` | The beginning of the merged chain. |

**Optimized solution**

| Line | Why it is written this way |
|---|---|
| `chains = []` | The first node of each chain. |
| `while head:` | Go along the upper row. |
| `chains.append(head)` | This node begins a chain. |
| `nxt = head.next` | Save the next chain before cutting. |
| `head.next = None` | Cut the `next` link so every head becomes a standalone sorted chain. The next head was saved in `nxt` first, because after the cut it can no longer be reached. The result then carries no stale `next` pointers. |
| `head = nxt` | Go on with the saved chain. |
| `while len(chains) > 1:` | Each round merges neighboring chains, halving their number. It stops at one chain. `> 1` and not `> 0`, because the last chain has nothing left to merge with. |
| `for i in range(0, len(chains) - 1, 2)` | Pairs `(0, 1)`, `(2, 3)` and so on. The stop value `len(chains) - 1` guarantees `chains[i + 1]` exists, so with an odd count the last chain is not paired. |
| `if len(chains) % 2:` | With an odd count the last chain had no partner. It is carried into the next round unchanged, otherwise it would be dropped and its nodes lost. |
| `merged.append(chains[-1])` | Take the last chain into the next round. |
| `chains = merged` | Go on with the combined chains. |
| `return chains[0] if chains else None` | The only chain left, or nothing for an empty list. |
| `if a.data > b.data:` | Swap so that `a` is the chain with the smaller first node. That node is the head of the result, so no dummy node is needed. |
| `a, b = b, a` | Swap the two chains. |
| `head = tail = a` | `head` stays fixed to be returned, `tail` moves along the merged result. Both start at the smaller first node. |
| `a = a.bottom` | Go on in the first chain. Before the loop, this skips the node that is already the head of the result. |
| `while a and b:` | Continue while both chains have nodes left. |
| `if a.data <= b.data:` | The node of the first chain comes next. |
| `tail.bottom = a` | Attach the node of the first chain. |
| `tail.bottom = b` | Attach the node of the second chain. |
| `b = b.bottom` | Go on in the second chain. |
| `tail = tail.bottom` | The new node is now the end of the result. |
| `tail.bottom = a or b` | When one chain is finished, attach the rest of the other. It is already sorted, so no loop is needed. One of the two is `None`, so `or` takes the one that is left. |
| `return head` | The first node of the combined chain. |

## Dry Run

Chains `[5, 7, 8, 30]`, `[10]`, `[19, 22, 50]`, `[28]`:

| round | chains |
|---|---|
| start | `[5, 7, 8, 30]` `[10]` `[19, 22, 50]` `[28]` |
| 1 | `[5, 7, 8, 10, 30]` `[19, 22, 28, 50]` |
| 2 | `[5, 7, 8, 10, 19, 22, 28, 30, 50]` |

## Bugs to Watch

> [!WARNING]
> * `head, head.next = head.next, None` rebinds `head` first, so the second assignment clears the wrong node's `next`. Save `nxt = head.next` before cutting.
> * In `merge`, `tail.bottom = a or b` hangs the whole leftover chain at once; stopping at one node drops the rest.
> * With an odd number of chains, the last one must be carried into the next round, or it vanishes.
> * In the brute force, the largest node keeps its old `bottom` unless it is reset, which leaves a stray tail (or a cycle).

## Test Cases

* Example: `head = [[5, 7, 8, 30], [10], [19, 22, 50], [28]]` → `[5, 7, 8, 10, 19, 22, 28, 30, 50]`
* Longer chains: `head = [[5, 7, 8], [10, 20], [19, 22], [28, 40, 45]]` → `[5, 7, 8, 10, 19, 20, 22, 28, 40, 45]`
* No chains: `head = []` → `[]` (the result is `None`)
* One chain: `head = [[1, 2, 3]]` → `[1, 2, 3]`
* Five single nodes, so an odd chain is carried into the next round: `head = [[1], [2], [3], [4], [5]]` → `[1, 2, 3, 4, 5]`
* Equal values: `head = [[4, 4], [4], [4, 4]]` → `[4, 4, 4, 4, 4]`
* A long chain under an early head: `head = [[1, 100], [2, 3], [4, 5]]` → `[1, 2, 3, 4, 5, 100]`

## Clarifying Questions

* Do `next` pointers matter in the answer? → The judge follows `bottom` only; the code still clears `next` so the result is one clean chain.
* Empty input? → `n = 0` is allowed: return `None`.
* Equal values in different chains? → Allowed; any order between equal nodes is fine.
* May I allocate new nodes? → Nothing forbids it, but relinking is the point and needs no new nodes.

## Follow-ups & Variations

* Heap instead of pairs? → Push every head, pop the smallest, push its `bottom`: O(N log n) time and O(n) space, and the same idea as [23. Merge k Sorted Lists](../Divide_and_Conquer/23.Merge_k_Sorted_Lists.md).
* Flatten recursively (merge `head` with the flattened rest)? → Short, but it recurses `n` deep, which is too much for Python's default limit at `n = 10^4`, and it is the quadratic fold.
* Return the result through `next` instead? → Swap the pointer name in `merge`, and also relink the paths that never reach `merge`: a list with a single chain, and the odd chain carried to the next round, still hang off `bottom`, so walk the final chain once and copy each `bottom` into `next`.

## Related

* [21. Merge Two Sorted Lists](../Two_Pointers/21.Merge_Two_Sorted_Lists.md): the merge step used here
* [23. Merge k Sorted Lists](../Divide_and_Conquer/23.Merge_k_Sorted_Lists.md): the same job with `next` links instead of `bottom`
* [GFG 2. Binary Tree to DLL](GFG02.Binary_Tree_to_DLL.md): another in-place relinking of existing nodes
