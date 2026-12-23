---
difficulty: Hard
tags: [greedy, heap]
---

# GFG 12. Huffman Encoding

**Link:** [GeeksforGeeks: Huffman Encoding](https://www.geeksforgeeks.org/problems/huffman-encoding3345/1)
**Sheets:** Love Babbar 450

## Problem Statement

Every character `s[i]` appears `f[i]` times in a text. Give each character a code of 0s and 1s so that no code is the beginning of another one and the whole text becomes as short as possible. Huffman's method does this with a binary tree: the characters are the leaves, a step to the left is a `0` and a step to the right is a `1`. Return the codes in preorder of the tree, which means the leaves from left to right.

When two nodes are joined, the one with the smaller frequency goes to the left. If the frequencies are equal, the one that contains the earliest character of `s` goes to the left.

* **Example:** `s = "abcdef", f = [5, 9, 12, 13, 16, 45]` → `["0", "100", "101", "1100", "1101", "111"]` (for f, c, d, a, b and e)
* **Constraints:** `1 ≤ s.length = f.length ≤ 26`, all characters different. GFG expects `O(n log n)` time.
* **Signature:** `huffmanCodes(self, s, f)`.

## Recognition Signal

> [!TIP]
> "Join two things, pay their sum, repeat until one is left, as cheaply as possible" → always join the two smallest, with a min-heap. Shortest codes without a common beginning are the same problem.

## Approach Ladder

| Step | Idea | Time | Space |
|---|---|---|---|
| Brute force | Keep the nodes in a list, sort it before every step, and join the first two. Every join copies all the codes inside. | O(n³) worst | O(n²) worst |
| Optimal | Keep the nodes in a min-heap: pop two, push the joined node back. Then walk the tree once to read the codes, which have L characters together. | O(n log n + L) | O(n + L) |

## How It Works

Frequent characters should get short codes and rare ones long codes. Build the tree from the bottom, starting with the rarest. Every character begins as a tree of its own with its frequency as the weight. Take the two trees with the smallest weights and join them under a new node, whose weight is their sum. Put the new tree back with the others and repeat until only one tree is left. A min-heap always gives the two smallest. At the end, walk down from the root, write a `0` for every step to the left and a `1` for every step to the right. At a leaf, the steps so far are the code.

Why the two smallest? The deepest place in the tree costs the most steps, so the rarest characters belong there. If a more frequent character stood deeper than a rare one, swapping the two would make the text shorter or leave it the same. So the two rarest can always be neighbors at the bottom. From then on they behave like one character with their total frequency, and the same argument applies again.

No code is the beginning of another one, because characters stand only at the leaves. A path to one leaf never passes through another leaf, so a text can be decoded without any separators.

## Code Snippet (Brute Force)

```python
from typing import List


class Solution:
    def huffmanCodes(self, s: str, f: List[int]) -> List[str]:
        # a tree is (weight, first index in s, codes of its leaves from left to right)
        trees = [(weight, i, [""]) for i, weight in enumerate(f)]
        while len(trees) > 1:
            trees.sort()
            left, right = trees.pop(0), trees.pop(0)
            codes = ["0" + code for code in left[2]] + ["1" + code for code in right[2]]
            trees.append((left[0] + right[0], min(left[1], right[1]), codes))
        return [code or "0" for code in trees[0][2]]
```

## Code Snippet (Optimized)

```python
import heapq
from typing import List


class Solution:
    def huffmanCodes(self, s: str, f: List[int]) -> List[str]:
        # a node is (weight, first index in s, left child, right child)
        heap = [(weight, i, None, None) for i, weight in enumerate(f)]
        heapq.heapify(heap)
        while len(heap) > 1:
            left = heapq.heappop(heap)
            right = heapq.heappop(heap)
            heapq.heappush(heap, (left[0] + right[0], min(left[1], right[1]), left, right))

        codes = []

        def walk(node, code):
            _, _, left, right = node
            if left is None:
                codes.append(code or "0")
                return
            walk(left, code + "0")
            walk(right, code + "1")

        walk(heap[0], "")
        return codes
```

## Code, line by line

**Optimized solution**

| Line | Why it is written this way |
|---|---|
| `heap = [(weight, i, None, None) for i, weight in enumerate(f)]` | Every character starts as a tree with a single node. The weight comes first because the heap orders by it, and the index decides between equal weights. |
| `heapq.heapify(heap)` | Builds the heap in O(n), cheaper than n separate pushes. |
| `while len(heap) > 1:` | Each round joins two trees, so after n - 1 rounds one tree is left. With a single character there is nothing to join. |
| `left = heapq.heappop(heap)` | The smallest weight goes to the left, as the problem demands. |
| `right = heapq.heappop(heap)` | The second smallest goes to the right. |
| `heapq.heappush(heap, (left[0] + right[0], min(left[1], right[1]), left, right))` | The joined tree weighs as much as both parts. Its index is the earliest character inside, which the tie rule needs. The two parts become its children. |
| `codes = []` | The codes in the order in which the leaves are reached. |
| `_, _, left, right = node` | The weight and the index were only needed to build the tree. |
| `if left is None:` | Only a leaf has no children. A joined node always has two, so testing one of them is enough. |
| `codes.append(code or "0")` | The path to the leaf is the code. If there is only one character, the path is empty, and it gets "0". |
| `return` | A leaf has nothing below it. |
| `walk(left, code + "0")` | Left first, because the codes are wanted from left to right. The step adds a 0. |
| `walk(right, code + "1")` | Then the right side, with a 1 for the step. |
| `walk(heap[0], "")` | The only tree left in the heap is the whole tree. The path to its root is empty. |
| `return codes` | One code for each character, from the leftmost leaf to the rightmost. |

**Brute force**

| Line | Why it is written this way |
|---|---|
| `trees = [(weight, i, [""]) for i, weight in enumerate(f)]` | Instead of real nodes, a tree is the list of its codes. A single character has an empty code so far. |
| `trees.sort()` | Sorting everything again for each step is the slow part, O(n log n) every time. Only the two smallest are needed. |
| `codes = ["0" + code for code in left[2]] + ["1" + code for code in right[2]]` | Joining puts one more step above every leaf: a 0 in front of the codes on the left, a 1 on the right. |
| `return [code or "0" for code in trees[0][2]]` | A single character still has an empty code, so it gets "0". |

## Dry Run

`s = "abcdef"`, `f = [5, 9, 12, 13, 16, 45]`:

| step | the two smallest | joined | weights left in the heap |
|---|---|---|---|
| 1 | a 5, b 9 | ab 14 | 12, 13, 14, 16, 45 |
| 2 | c 12, d 13 | cd 25 | 14, 16, 25, 45 |
| 3 | ab 14, e 16 | abe 30 | 25, 30, 45 |
| 4 | cd 25, abe 30 | cdabe 55 | 45, 55 |
| 5 | f 45, cdabe 55 | the whole tree, 100 | 100 |

The tree, with `0` to the left and `1` to the right:

```text
            100
           /   \
      f 45      55
              /    \
            25      30
           /  \    /  \
         c    d  14    e
                /  \
               a    b
```

Reading the leaves from left to right: f `0`, c `100`, d `101`, a `1100`, b `1101`, e `111`. The whole text takes 45·1 + 12·3 + 13·3 + 5·4 + 9·4 + 16·3 = **224** bits. With 3 bits for every character it would take 300.

## Bugs to Watch

> [!WARNING]
> * Put the index into the tuple after the weight. Without it, two equal weights make Python compare the children, and `None < None` raises `TypeError`.
> * The joined node keeps the **smaller** index of its two parts. The tie rule of the judge asks for the earliest character in the whole subtree.
> * A single character has an empty path, but its code must have at least one bit: return `"0"`.
> * The answer is in the order of the leaves, not in the order of `s`.

## Test Cases

* Example: `s = "abcdef"`, `f = [5, 9, 12, 13, 16, 45]` → `["0", "100", "101", "1100", "1101", "111"]`
* One character: `s = "z"`, `f = [7]` → `["0"]`
* Two characters: `s = "ab"`, `f = [3, 1]` → `["0", "1"]` (b is on the left)
* All equal: `s = "abcd"`, `f = [1, 1, 1, 1]` → `["00", "01", "10", "11"]`
* Each as heavy as all before it: `s = "abcd"`, `f = [1, 1, 2, 4]` → `["000", "001", "01", "1"]`

## Clarifying Questions

* In which order are the codes returned? → From the leftmost leaf to the rightmost, not in the order of the characters.
* What happens with equal frequencies? → The subtree with the earliest character of `s` goes to the left. Other choices give a different tree, but the text has the same length.
* Can there be only one character? → Yes, `n ≥ 1`, and its code is `"0"`.

## Follow-ups & Variations

* Only the length of the coded text? → Add up the weights of all joined nodes: 14 + 25 + 30 + 55 + 100 = 224 above. No tree is needed.
* Which code belongs to which character? → The index in a leaf is its position in `s`, so store `codes[s[i]] = code` in a dictionary.
* How do you decode? → Start at the root and follow the bits. At a leaf, write its character and go back to the root.
* Frequencies already sorted? → O(n) without a heap: one queue for the characters and one for the joined nodes. New sums only grow, so both queues stay sorted and the smallest is always at one of the two fronts.
* Where is it used? → In ZIP, gzip, PNG and JPEG files, as the last step of the compression.

## Related

* [1046. Last Stone Weight](../Top_K_Elements/1046.Last_Stone_Weight.md): the same loop, pop two and push one
* [1167. Minimum Cost to Connect Sticks](https://leetcode.com/problems/minimum-cost-to-connect-sticks/): only the total cost, without the codes
* [GFG 9. Fractional Knapsack](GFG09.Fractional_Knapsack.md): another greedy that a swap argument proves right
* [208. Implement Trie (Prefix Tree)](../Trie/208.Implement_Trie_Prefix_Tree.md): a tree whose paths are words
