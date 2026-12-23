---
difficulty: Medium
tags: [two-pointers, matrix]
---

# GFG 10. Celebrity Problem

**Link:** [GeeksforGeeks: Celebrity Problem](https://www.geeksforgeeks.org/problems/the-celebrity-problem/1)
**Sheets:** Striver A2Z, Apna College 375, Arsh Goyal, Love Babbar 450

## Problem Statement

At a party of `n` people, `mat[i][j] = 1` means person `i` knows person `j`. A celebrity is known by everyone else and knows nobody else. Return the celebrity's index, or `-1` if there is none. Every person is marked as knowing themselves (`mat[i][i] = 1`), which does not count.

* **Example:** `mat = [[1, 1, 0], [0, 1, 0], [0, 1, 1]]` → `1` (persons `0` and `2` know person `1`, who knows nobody)
* **Constraints:** `1 ≤ n ≤ 10^3`, `mat[i][i] = 1`. GFG expects `O(n)` time and `O(1)` space.
* **Signature:** `celebrity(self, mat)`, GFG's current Python name.

## Recognition Signal

> [!TIP]
> "One special element that everyone points to and that points to nobody" → each question "does `a` know `b`?" eliminates one of the two, so `n − 1` questions leave one candidate.

## Approach Ladder

| Step | Idea | Time | Space |
|---|---|---|---|
| Brute force | For each person, check that their row has no other `1` and their column is all `1`. | O(n²) | O(1) |
| Optimal | Two pointers `a = 0`, `b = n − 1`: if `a` knows `b`, `a` is out, else `b` is out. One candidate survives; verify its row and column once. | O(n) | O(1) |

## Why It Works

If `a` knows `b`, then `a` is not the celebrity, since celebrities know nobody. If `a` does not know `b`, then `b` is not the celebrity, since everyone must know the celebrity. Either way one person is discarded for good, so after `n − 1` questions one candidate is left. The questions never confirm anyone, they only rule people out, so the survivor still has to be checked: its row must be all zeros (apart from the diagonal) and its column all ones.

## Code Snippet (Brute Force)

```python
from typing import List


class Solution:
    def celebrity(self, mat: List[List[int]]) -> int:
        n = len(mat)
        for c in range(n):
            if all(not mat[c][i] and mat[i][c] for i in range(n) if i != c):
                return c
        return -1
```

## Code Snippet (Optimized)

```python
from typing import List


class Solution:
    def celebrity(self, mat: List[List[int]]) -> int:
        n = len(mat)
        a, b = 0, n - 1
        while a < b:
            if mat[a][b]:  # a knows b, so a cannot be the celebrity
                a += 1
            else:  # a does not know b, so b cannot be (everyone knows the celebrity)
                b -= 1
        for i in range(n):  # one candidate left: confirm its row and column
            if i != a and (mat[a][i] or not mat[i][a]):
                return -1
        return a
```

## Code, line by line

**In words:** One question rules out one person. If `a` knows `b`, then `a` is not the celebrity, because a celebrity knows nobody. If `a` does not know `b`, then `b` is not the celebrity, because everybody knows the celebrity. So begin with the first and the last person and drop one of them after each question. After `n - 1` questions, one person is left. This one is only a candidate, so check at the end that they know nobody and that everybody knows them.

Uses the [Two Pointers template](../Two_Pointers/README.md#template) (block A). Every line is explained here.

**Optimized solution**

| Line | Why it is written this way |
|---|---|
| `n = len(mat)` | The number of people. |
| `a, b = 0, n - 1` | Everyone from `a` to `b` could still be the celebrity. |
| `while a < b:` | Continue until one person is left. |
| `if mat[a][b]:` | The pair test is a question, not a sum: does `a` know `b`? If yes, `a` cannot be the celebrity, because a celebrity knows nobody. |
| `a += 1` | Drop `a` and go on with the next person. |
| `b -= 1` | If `a` does not know `b`, then `b` cannot be the celebrity, since everyone must know the celebrity. Exactly one pointer moves each round, so after `n - 1` questions one person remains. |
| `for i in range(n):` | Check the last candidate once against everybody. |
| `if i != a and (mat[a][i] or not mat[i][a]):` | Skip `a` itself (the diagonal may hold a 1). The survivor fails if it knows anyone, or if anyone does not know it. |
| `return -1` | A real celebrity would have survived every round, so if the survivor fails, there is no celebrity at all. |
| `return a` | The candidate has passed every check. |

**Brute force**

| Line | Why it is written this way |
|---|---|
| `for c in range(n):` | Test each person as the possible celebrity. |
| `not mat[c][i] and mat[i][c]` | `c` must not know `i`, and `i` must know `c`. `if i != c` skips the diagonal, where a person may be marked as knowing themselves. |
| `return -1` | Reached only after every person failed the test, so there is no celebrity. |

## Dry Run

`mat = [[1, 1, 0], [0, 1, 0], [0, 1, 1]]`:

| step | `a`, `b` | question | result |
|---|---|---|---|
| 1 | 0, 2 | `mat[0][2] = 0`: 0 does not know 2 | 2 is out, `b = 1` |
| 2 | 0, 1 | `mat[0][1] = 1`: 0 knows 1 | 0 is out, `a = 1` |
| check | 1 | row 1 outside the diagonal: `mat[1][0] = 0`, `mat[1][2] = 0`; column 1: `mat[0][1] = 1`, `mat[2][1] = 1` | celebrity `1` |

For `[[1, 1], [1, 1]]` the elimination leaves person `1`, but `mat[1][0] = 1` fails the check, so the answer is `-1`.

## Bugs to Watch

> [!WARNING]
> * The two-pointer loop only produces a candidate; skipping the verification pass returns a wrong index for `[[1, 1], [1, 1]]`.
> * Verify both halves: the row (`mat[a][i]` must be `0`) and the column (`mat[i][a]` must be `1`). Checking only one half accepts a person nobody knows, or someone who knows people.
> * Skip `i == a` in the check, because `mat[a][a] = 1` would otherwise fail the row test.
> * When `a` knows `b`, discard `a`, not `b`; mixing it up leaves the wrong candidate.
> * Return `-1`, not `None` or `0`, when there is no celebrity.

## Test Cases

* Example: `mat = [[1, 1, 0], [0, 1, 0], [0, 1, 1]]` → `1`
* Nobody qualifies: `mat = [[1, 1], [1, 1]]` → `-1`
* One person: `mat = [[1]]` → `0`
* Celebrity is first: `mat = [[1, 0, 0], [1, 1, 0], [1, 0, 1]]` → `0`
* Celebrity is last: `mat = [[1, 0, 1], [1, 1, 1], [0, 0, 1]]` → `2`
* Nobody knows anybody: `mat = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]` → `-1`
* Known by all but knows someone: `mat = [[1, 1, 0], [1, 1, 0], [1, 1, 1]]` → `-1`

## Clarifying Questions

* Can there be two celebrities? → No: each would have to know the other, which a celebrity does not.
* One person? → That person is the celebrity (`[[1]]` → `0`).
* Does the diagonal matter? → No: skip `i == candidate` when checking the row and the column.
* Is the matrix symmetric? → No: knowing is one-way.

## Follow-ups & Variations

* Only a `knows(a, b)` call is available, not the matrix? → Same algorithm; it makes at most `3(n − 1)` calls. This is LeetCode 277, Find the Celebrity.
* Stack version? → Push everyone, pop two, push back the one who might still be the celebrity; verify the last one.
* Trust edges instead of a matrix? → Count in-degree and out-degree: the celebrity has in-degree `n − 1` and out-degree `0`, as in [997. Find the Town Judge](../Arrays_and_Hashing/997.Find_the_Town_Judge.md).

## Related

* [997. Find the Town Judge](../Arrays_and_Hashing/997.Find_the_Town_Judge.md): the same "known by everyone, knows nobody" test, with edges and degree counts
* [11. Container With Most Water](../Two_Pointers/11.Container_With_Most_Water.md): two pointers where each comparison discards one end
* [GFG 11. Count Subarrays with XOR](GFG11.Count_Subarrays_with_XOR.md): another one-pass counting idea
