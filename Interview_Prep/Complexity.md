# Time Complexity, Lower Bounds and NP

How to work out the time of a piece of code, why some problems cannot be solved faster, and what "NP-hard" in a note means. The Python blocks run as-is (`python -m unittest tools/tests/test_interview_prep.py` executes them).

## Big-O, Big-Omega and Big-Theta

They describe how the number of steps grows when the input grows. Constant factors and smaller terms are left out: `3n² + 10n + 5` grows like `n²`.

| Name | Says | Example: `3n² + 10n` |
|---|---|---|
| Big-O | grows **at most** this fast (an upper bound) | O(n²). O(n³) is true as well, but says less. |
| Big-Omega (Ω) | grows **at least** this fast (a lower bound) | Ω(n²). Ω(n) is true as well. |
| Big-Theta (Θ) | both at once: grows **exactly** this fast | Θ(n²) and nothing else |

In interviews people say "Big-O" and mean the tightest bound, which is really Θ.

**Big-O is not the same as "worst case".** Worst, average and best case say which input you look at. O, Ω and Θ say how you describe the steps for that input. Quicksort with a random pivot is Θ(n²) in the worst case and Θ(n log n) on average.

**Amortized** is the average over a row of calls, not over random inputs. `list.append` sometimes copies the whole list, but only after many cheap calls, so n calls together take O(n) and one call is O(1) amortized.

## Reading loops

| Shape | Time | Why |
|---|---|---|
| One loop over the input | O(n) | n rounds with constant work |
| A loop in a loop, `j` from `i` to the end | O(n²) | n + (n-1) + ... + 1 = n(n+1)/2 |
| The range is halved every round | O(log n) | n can be halved about log n times: [704](../Binary_Search/704.Binary_Search.md) |
| Two pointers that only move forward | O(n), even with a `while` inside a `for` | each pointer moves at most n times in total: [3](../Sliding_Window/3.Longest_Substring_Without_Repeating_Characters.md) |
| The inner loop takes steps of `i` | O(n log n) | n/1 + n/2 + n/3 + ... is about n ln n |
| All subsets, all orders | O(2ⁿ), O(n!) | times the work for each one: [78](../Backtracking/78.Subsets.md), [46](../Backtracking/46.Permutations.md) |

Look for hidden loops too: `x in list`, slicing, `list.pop(0)` and `s + t` on strings are all O(n).

## From the input size to the time you need

The constraints tell you how fast the solution has to be, before you have any idea how to solve the problem. Python does about 10 million simple steps per second, and Java or C++ about 100 million. Put the largest `n` into a time and see if the number of steps is still small enough.

| Largest n | Time that fits | Steps at that size | What usually has this time |
|---|---|---|---|
| 10 | O(n!) | 3.6 million orders | trying all orders: [46](../Backtracking/46.Permutations.md) |
| 20 | O(2ⁿ) | 1 million subsets | trying all subsets, bitmask DP: [78](../Backtracking/78.Subsets.md), [1125](../DP_Advanced/1125.Smallest_Sufficient_Team.md) |
| 300 | O(n³) | 27 million, and interval DP needs only a sixth of it | interval DP, Floyd-Warshall: [312](../DP_Advanced/312.Burst_Balloons.md) |
| 2,000 to 5,000 | O(n²) | 4 to 25 million | all pairs, a table over two strings: [1143](../DP_Grid_and_Strings/1143.Longest_Common_Subsequence.md) |
| 10⁵ | O(n log n) | 1.7 million | sorting, a heap, binary search for each element: [56](../Intervals/56.Merge_Intervals.md) |
| 10⁶ | O(n) | 1 million | one pass, two pointers, a hash map, prefix sums: [1](../Arrays_and_Hashing/1.Two_Sum.md) |
| 10⁹ and more | O(log n) or O(√n) | 30, or about 32,000 | halving, math: [50](../Divide_and_Conquer/50.Powx_n.md) |

Use it in both directions. `n ≤ 10⁵` says that two nested loops with n rounds each are too slow, because 10¹⁰ steps take minutes. `n ≤ 20` says that you may try everything, and that there is probably no fast solution.

Then multiply by the work for each step:

- Copying each subset or each order costs another factor n, so 20 elements need about 20 million steps.
- A table over `m = 1,000` and `n = 1,000` has 1 million cells, times the work in one cell.
- Binary search on the answer tries about 30 values, and each try scans the whole input: [875](../Binary_Search/875.Koko_Eating_Bananas.md) is O(n log M) for n piles and a largest pile of M.

## Recursion: the master method

Draw the calls as a tree and add up the work level by level. For a function that calls itself `a` times on inputs of size `n / b` and does `n^d` work outside the calls, the master method gives the answer directly:

`T(n) = a · T(n / b) + n^d`

One level further down there are `a` times as many calls, and each does `b^d` times less work. So compare `a` with `b^d`:

| Compare | Where most of the work is | Time |
|---|---|---|
| `a < b^d` | each level does less than the one above, so at the root | O(n^d) |
| `a = b^d` | every level does the same, and there are log n levels | O(n^d · log n) |
| `a > b^d` | each level does more than the one above, so at the leaves | O(n^(log_b a)) |

| Algorithm | a | b | d | Time |
|---|---|---|---|---|
| Binary search | 1 | 2 | 0 | equal: O(log n) |
| [Merge sort](../Divide_and_Conquer/912.Sort_an_Array.md) | 2 | 2 | 1 | equal: O(n log n) |
| Visiting a balanced tree | 2 | 2 | 0 | leaves: O(n) |
| [Quickselect](../Top_K_Elements/215.Kth_Largest_Element_in_an_Array.md) with good pivots | 1 | 2 | 1 | root: O(n) |
| Karatsuba (multiplying long numbers) | 3 | 2 | 1 | leaves: O(n^1.585) instead of O(n²) |
| Strassen (multiplying matrices) | 7 | 2 | 2 | leaves: O(n^2.807) instead of O(n³) |

```python
def work(a, b, d, n):
    """Steps of T(n) = a * T(n / b) + n^d, counted."""
    return 1 if n < b else n**d + a * work(a, b, d, n // b)


def growth(a, b, d, n=2**12):
    """How many times more work an input of twice the size needs."""
    return work(a, b, d, 2 * n) / work(a, b, d, n)


assert round(growth(2, 2, 0), 1) == 2.0  # visiting a tree: twice the input, twice the work
assert round(growth(1, 2, 1), 1) == 2.0  # quickselect: O(n) as well
assert 2.1 < growth(2, 2, 1) < 2.2       # merge sort: a bit more than twice
assert round(growth(3, 2, 1), 1) == 3.0  # Karatsuba: 3 times, where n^2 would need 4
```

**When it does not apply:** when the inputs do not shrink by a factor. Then use the tree, as number of calls times work per call:

* `T(n) = T(n - 1) + n` (quicksort with the worst pivots): n levels with up to n work, O(n²).
* `T(n) = T(n - 1) + T(n - 2) + 1` ([Fibonacci](../Math/509.Fibonacci_Number.md) without a memo): two calls per level and n levels, O(2ⁿ).
* With a memo, count the different states and multiply by the work for each one.

## Why sorting by comparing cannot beat n log n

Merge sort, heap sort and quicksort learn about the input only by comparing two elements. Every such algorithm needs about `n log n` comparisons in the worst case, and nobody can invent a better one:

1. `n` different elements can arrive in `n!` orders. The algorithm must do something different for each of them.
2. A comparison has two results. After `c` comparisons, at most `2^c` cases can be told apart.
3. So `2^c ≥ n!`, which means `c ≥ log₂(n!)`.
4. `n!` contains n/2 factors that are at least n/2, so `log₂(n!) ≥ (n/2) · log₂(n/2)`. That is Ω(n log n).

```python
from functools import cmp_to_key
from itertools import permutations
from math import ceil, factorial, log2


def most_comparisons(n):
    """The largest number of comparisons sorted() makes on any order of n elements."""
    worst = 0
    for order in permutations(range(n)):
        calls = []
        sorted(order, key=cmp_to_key(lambda x, y: calls.append(1) or x - y))
        worst = max(worst, len(calls))
    return worst


for n in (3, 4, 5, 6):  # no algorithm can do it with fewer than 3, 5, 7 and 10
    assert most_comparisons(n) >= ceil(log2(factorial(n)))
```

**The way around it is not to compare.** Counting sort uses the value itself as an index into an array, so the argument above does not cover it. It is O(n + range), which is only good when the range of the values is small. Buckets work in the same way for any small number that decides the order, such as how often a value appears (at most n): [75. Sort Colors](../Two_Pointers/75.Sort_Colors.md), [347. Top K Frequent Elements](../Top_K_Elements/347.Top_K_Frequent_Elements.md), [451. Sort Characters By Frequency](../Strings/451.Sort_Characters_By_Frequency.md).

The bound helps in other places too. A heap that only compares cannot have both `push` and `pop` in O(1), because n pushes and n pops sort the input.

## P, NP and NP-hard

These words are about whole problems, not about one algorithm. "Fast" means polynomial time: O(n), O(n²), O(n³), but not O(2ⁿ).

| Class | Meaning | Example |
|---|---|---|
| **P** | a fast algorithm **finds** the answer | sorting, shortest path |
| **NP** | if someone shows you a solution, you can **check** it fast | Sudoku: hard to solve, easy to check |
| **NP-hard** | at least as hard as every problem in NP | shortest round trip through all cities |
| **NP-complete** | NP-hard, and in NP itself | can this graph be colored with 3 colors? |

NP does **not** mean "not polynomial"; it stands for *nondeterministic polynomial*. Every problem in P is also in NP. Whether P = NP is the famous open question. Nobody has found a fast algorithm for any NP-complete problem, and one for a single problem would solve all of them.

**How do you show that a problem is NP-hard?** Take a problem that is known to be NP-hard and turn it into yours, with a fast conversion. A fast algorithm for yours would then solve the known one as well. The direction matters: from the known one to yours.

A small change in the question can move it from easy to hard:

| Easy (in P) | Hard (NP-hard) |
|---|---|
| Color a graph with 2 colors: [785](../Graphs/785.Is_Graph_Bipartite.md) | with 3 colors: [M-Coloring](../GFG_Classics/GFG06.M-Coloring_Problem.md) |
| Shortest path: [743](../Graph_Shortest_Path/743.Network_Delay_Time.md) | longest path that repeats no node |
| Use every **edge** once: [332](../Graph_Advanced/332.Reconstruct_Itinerary.md) | visit every **node** once |
| Connect all points at the lowest cost: [1584](../Graph_Advanced/1584.Min_Cost_to_Connect_All_Points.md) | cheapest round trip through all points |
| Knapsack with parts of items: [Fractional Knapsack](../GFG_Classics/GFG09.Fractional_Knapsack.md) | with whole items only: [0/1 Knapsack](../DP_Classics/DP19.Zero_One_Knapsack.md) |

**What to do when a problem is NP-hard:** say so, and then use what is special about your input.

* **Small n** (up to about 20): backtracking, or DP over all subsets with a bitmask, as in [1125](../DP_Advanced/1125.Smallest_Sufficient_Team.md) and [847](../DP_Advanced/847.Shortest_Path_Visiting_All_Nodes.md).
* **Small numbers:** DP over the sum or the weight, as in [416](../DP_Knapsack/416.Partition_Equal_Subset_Sum.md).
* **A special shape:** on trees and on graphs without cycles many hard problems become easy, for example the longest path.
* **Good enough is enough:** a greedy method or a heuristic, without the promise of the best answer.

## Interview Questions

### Q: Is Big-O the worst case?

No. Big-O is an upper bound for a function, and you can use it for the best, the average or the worst case. Say both: "O(n log n) on average, O(n²) in the worst case".

### Q: Can you sort faster than O(n log n)?

Not by comparing elements: there are n! orders, and c comparisons can only tell 2^c of them apart. If the values are integers from a small range, counting sort takes O(n + range).

### Q: What is the difference between NP-hard and NP-complete?

NP-complete problems are NP-hard and also in NP, so a solution can be checked fast. An NP-hard problem does not have to be in NP. "Is there a round trip shorter than 100 km?" is NP-complete, because you can add up the trip you are shown. "Find the shortest round trip" is NP-hard: being shown a trip does not prove that no shorter one exists.

### Q: 0/1 knapsack has an O(n · W) solution. Why is it NP-hard?

Because W is a number in the input and not the size of the input. Writing W down takes only about log W digits, so one more digit makes the input slightly longer and the DP 10 times slower. This is called *pseudo-polynomial*: fast as long as the numbers are small.

## Related

* [Quicksort and merge sort](../Divide_and_Conquer/912.Sort_an_Array.md)
* [Divide and Conquer](../Divide_and_Conquer/README.md) for the pattern behind the master method
* [Language Internals](Language_Internals.md) for the cost of Python's own operations, and
  [the Collections Framework](Java/04_Collections_Framework.md) for Java's
