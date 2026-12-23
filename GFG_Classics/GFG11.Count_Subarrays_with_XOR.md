---
difficulty: Medium
tags: [prefix-sum, hashing, bit-manipulation]
---

# GFG 11. Count Subarrays with XOR

**Link:** [GeeksforGeeks: Count Subarrays with XOR](https://www.geeksforgeeks.org/problems/count-subarray-with-given-xor/1)
**Sheets:** Striver A2Z

## Problem Statement

Given an integer array `arr` and a number `k`, count the contiguous subarrays whose elements XOR to `k`. GFG guarantees the count fits in a 32-bit integer.

* **Example:** `arr = [4, 2, 2, 6, 4], k = 6` → `4` (the subarrays `[4, 2]`, `[2, 2, 6]`, `[6]` and the whole array)
* **Constraints:** `1 ≤ n ≤ 10^5`, `0 ≤ arr[i], k ≤ 10^5`. GFG expects `O(n)` time and `O(n)` space.
* **Signature:** `subarrayXor(self, arr, k)`. GFG's Python template names the second parameter `m`; the note uses `k` as in the statement.

## Recognition Signal

> [!TIP]
> "Count subarrays whose XOR (or sum) is exactly `k`" → prefix values plus a count map: a subarray is a pair of prefixes, and the pair has the right XOR when one prefix equals the other XOR `k`.

## Approach Ladder

| Step | Idea | Time | Space |
|---|---|---|---|
| Brute force | For every start, extend the end and keep a running XOR; count the ones equal to `k`. | O(n²) | O(1) |
| Optimal | Running prefix XOR `p`; the number of earlier prefixes equal to `p ^ k` is the number of subarrays ending here. | O(n) | O(n) |

## Why It Works

XOR cancels itself (`x ^ x = 0`), so `prefix[j] ^ prefix[i]` is the XOR of `arr[i..j-1]`. That equals `k` exactly when `prefix[i] = prefix[j] ^ k`. At each position, the number of earlier prefixes with that value is the number of subarrays that end at the current element; summing over all positions counts every subarray exactly once. The empty prefix (value `0`) starts in the map, so subarrays that begin at index `0` are included.

## Code Snippet (Brute Force)

```python
from typing import List


class Solution:
    def subarrayXor(self, arr: List[int], k: int) -> int:
        count = 0
        for i in range(len(arr)):
            acc = 0
            for j in range(i, len(arr)):
                acc ^= arr[j]
                if acc == k:
                    count += 1
        return count
```

## Code Snippet (Optimized)

```python
from typing import List


class Solution:
    def subarrayXor(self, arr: List[int], k: int) -> int:
        seen = {0: 1}  # prefix value -> how many times it occurred; 0 is the empty prefix
        prefix = count = 0
        for x in arr:
            prefix ^= x
            count += seen.get(prefix ^ k, 0)  # earlier prefixes that pair with this one
            seen[prefix] = seen.get(prefix, 0) + 1
        return count
```

## Code, line by line

**In words:** Keep the XOR of all elements from the beginning up to the current one. The XOR of a subarray is the XOR of two such values: the one at its end and the one just before its beginning. So for every position, ask how many earlier values are equal to `prefix ^ k`. Each of them begins a subarray with XOR `k` that ends here. A dictionary counts how often each value has occurred, so the time is O(n).

Uses the [Prefix Sum & Difference Arrays template](../Prefix_Sum/README.md#template) (block B). Every line is explained here.

**Optimized solution**

| Line | Why it is written this way |
|---|---|
| `seen = {0: 1}` | How often each XOR value has occurred. The empty beginning has the value 0 and counts once; without it, subarrays that begin at index 0 would be missed. |
| `prefix = count = 0` | The XOR so far, and the number of subarrays found. |
| `for x in arr:` | Every element is the possible end of a subarray. |
| `prefix ^= x` | `^` replaces `+` as the running combine. `prefix` is the XOR of everything seen so far. |
| `count += seen.get(prefix ^ k, 0)` | The key line, with `^` in place of subtraction. A subarray ending here has XOR `k` when `prefix ^ earlier == k`. XOR undoes itself, so that means `earlier == prefix ^ k`. `.get(..., 0)` because a missing key means zero earlier prefixes. |
| `seen[prefix] = seen.get(prefix, 0) + 1` | Stored after counting. Storing first would let this prefix pair with itself, which counts an empty subarray when `k = 0`. |
| `return count` | The number of subarrays with XOR `k`. |

**Brute force**

| Line | Why it is written this way |
|---|---|
| `acc = 0` | A fresh XOR for every start index `i`. |
| `for j in range(i, len(arr)):` | `j` starts at `i`, not `i + 1`, because the single element `arr[i]` is a subarray. |
| `acc ^= arr[j]` | Extend the subarray by one element. A running XOR makes each extension O(1) instead of recomputing from `i`. |

## Dry Run

`arr = [4, 2, 2, 6, 4]`, `k = 6`; `seen` starts as `{0: 1}`:

| x | prefix `p` | look up `p ^ 6` | `count` | `seen` after |
|---|---|---|---|---|
| 4 | 4 | 2: none | 0 | `{0: 1, 4: 1}` |
| 2 | 6 | 0: 1 (`[4, 2]`) | 1 | `{0: 1, 4: 1, 6: 1}` |
| 2 | 4 | 2: none | 1 | `{0: 1, 4: 2, 6: 1}` |
| 6 | 2 | 4: 2 (`[2, 2, 6]`, `[6]`) | 3 | `{0: 1, 4: 2, 6: 1, 2: 1}` |
| 4 | 6 | 0: 1 (the whole array) | 4 | `{0: 1, 4: 2, 6: 2, 2: 1}` |

## Bugs to Watch

> [!WARNING]
> * Seed the map with `{0: 1}`; without it, every subarray that starts at index `0` is missed.
> * Look up `p ^ k` before inserting the current prefix. Inserting first makes `k = 0` count each position against itself.
> * Use `^`, not `-`: the sum version needs `p - k`; XOR needs `p ^ k`.
> * Read with `seen.get(p ^ k, 0)` (or a `Counter`); indexing a missing key raises `KeyError`, and a `defaultdict` read quietly adds an entry per lookup.

## Test Cases

* Example: `arr = [4, 2, 2, 6, 4]`, `k = 6` → `4`
* Second example: `arr = [5, 6, 7, 8, 9]`, `k = 5` → `2`
* `k = 0`: `arr = [1, 1, 1, 1]`, `k = 0` → `4`
* Unreachable `k`: `arr = [1, 2, 3]`, `k = 7` → `0`
* Single element equal to `k`: `arr = [5]`, `k = 5` → `1`
* Zeros: `arr = [0, 0, 0]`, `k = 0` → `6`
* The whole array only: `arr = [1, 2, 3]`, `k = 0` → `1`

## Clarifying Questions

* Is a sliding window possible? → No: XOR is not monotone as a window grows, so shrinking cannot be decided locally.
* `k = 0`? → Allowed: it counts subarrays whose XOR is `0`; the empty subarray is not counted.
* Overlapping subarrays? → All of them count, as in the example.
* Result size? → Up to about `n²/2` in general; GFG promises it fits 32 bits, and Python has no overflow anyway.

## Follow-ups & Variations

* Sum instead of XOR? → The same pattern with `p - k`: [560. Subarray Sum Equals K](../Prefix_Sum/560.Subarray_Sum_Equals_K.md).
* Longest subarray with XOR `k`? → Store the first index of each prefix instead of a count.
* Count pairs `i < j` with `a[i] ^ a[j] = k`? → Same lookup of `x ^ k` in a counter, over elements instead of prefixes.
* Largest XOR of any two numbers? → A bitwise trie: [421. Maximum XOR of Two Numbers in an Array](../Trie/421.Maximum_XOR_of_Two_Numbers_in_an_Array.md).

## Related

* [560. Subarray Sum Equals K](../Prefix_Sum/560.Subarray_Sum_Equals_K.md): the same prefix-and-count pattern with sums
* [974. Subarray Sums Divisible by K](../Prefix_Sum/974.Subarray_Sums_Divisible_by_K.md): the same pattern with remainders
* [421. Maximum XOR of Two Numbers in an Array](../Trie/421.Maximum_XOR_of_Two_Numbers_in_an_Array.md): XOR with a trie
* [136. Single Number](../Bit_Manipulation/136.Single_Number.md): XOR cancelling pairs
