# Heap / Top-K

A heap of size k keeps the best k items in O(n log k); quickselect or bucket sort can beat sorting. Cue: "k largest/smallest/most frequent", merging k sorted lists, a running median (two heaps).

## Recognize it

* "k largest / smallest / most frequent / closest".
* Merge k sorted lists or streams.
* A running median, or "schedule the next most urgent thing" repeatedly.

## Core idea

A heap gives the min (or max) in O(1) and updates in O(log n). Keep a **min-heap of size k** for the k largest: anything smaller than the top can't be in the answer. Total O(n log k). Bucket sort by frequency or quickselect can reach O(n).

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way. Blocks A to C use a heap, block D builds one. Python's `heapq` is a min-heap: the smallest item is always `heap[0]`.

### A. A heap of size k: keep the k best (Kth Largest Element in an Array, K Closest Points to Origin)

```python
import heapq


def kth_largest(nums, k):
    heap = []  # (1)
    for x in nums:
        heapq.heappush(heap, x)  # (2)
        if len(heap) > k:  # (3)
            heapq.heappop(heap)  # (4)
    return heap[0]  # (5)


def k_closest(points, k):  # the k points nearest the origin, nearest first
    heap = []  # (6)
    for x, y in points:
        heapq.heappush(heap, (-(x * x + y * y), x, y))  # (7)
        if len(heap) > k:
            heapq.heappop(heap)
    return [[x, y] for _, x, y in sorted(heap, reverse=True)]


assert kth_largest([3, 1, 5, 12, 2, 11], 3) == 5 and kth_largest([3, 2, 1, 5, 6, 4], 2) == 5
assert k_closest([[3, 3], [5, -1], [-2, 4]], 2) == [[3, 3], [-2, 4]]
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | An empty min-heap that will hold the k largest numbers seen so far | Its root is the **smallest of the k best**: the one to throw out when a better number arrives. A max-heap would put the best number at the root, which is the one we never need. |
| 2 | Push every number | The heap may briefly hold k + 1 items. Push first, then trim: if `x` is itself the smallest it goes in and straight out again, with no separate comparison to write. (`heappushpop` does both in one call.) |
| 3 | Too many items? | The size is capped at k, so every push and pop costs O(log k), O(n log k) in all. Letting the heap grow to n is a slower way of sorting. |
| 4 | Remove the smallest | Of k + 1 numbers, the smallest cannot be among the k largest. |
| 5 | The root is the answer | It is the smallest of the k largest: the k-th largest. `heap[-1]` is not the largest, a heap array is only partly ordered. |
| 6 | For the k **smallest**, keep a max-heap | The root must be the worst item kept (the farthest point), so that it is the one evicted. |
| 7 | Push `(-distance, x, y)` | `heapq` has no max-heap, so the key is negated: the largest distance becomes the smallest key and sits at the root. Pushing the plain distance would evict the nearest point. The tuple is compared left to right: ties on distance fall to `x, y`, which are ints. A payload that cannot be compared (an object, a dict) needs an index in between, or the first tie raises `TypeError`. |

### Trace of `kth_largest`: `nums = [3, 1, 5, 12, 2, 11]`, `k = 3`

| `x` | after the push | after the trim | the heap holds |
|---|---|---|---|
| 3 | 1 item | | {3} |
| 1 | 2 items | | {1, 3} |
| 5 | 3 items | | {1, 3, 5} |
| 12 | 4 items | pop 1 | {3, 5, 12} |
| 2 | 4 items | pop 2 | {3, 5, 12} |
| 11 | 4 items | pop 3 | {5, 11, 12} |

The root is **5**, the third largest.

### B. A heap as a frontier: pop the best, push its successor (Find K Pairs with Smallest Sums)

```python
import heapq


def k_smallest_pairs(nums1, nums2, k):  # both lists sorted
    heap = [(nums1[i] + nums2[0], i, 0) for i in range(min(k, len(nums1)))]  # (1)
    heapq.heapify(heap)  # (2)
    result = []
    while heap and len(result) < k:  # (3)
        _, i, j = heapq.heappop(heap)  # (4)
        result.append([nums1[i], nums2[j]])  # (5)
        if j + 1 < len(nums2):  # (6)
            heapq.heappush(heap, (nums1[i] + nums2[j + 1], i, j + 1))  # (7)
    return result


assert k_smallest_pairs([1, 7, 11], [2, 4, 6], 3) == [[1, 2], [1, 4], [1, 6]]
assert k_smallest_pairs([1, 1, 2], [1, 2, 3], 2) == [[1, 1], [1, 1]]
assert k_smallest_pairs([1, 2], [3], 5) == [[1, 3], [2, 3]]
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | One entry per row of the grid `nums1[i] + nums2[j]`: `(sum, i, 0)` | Each row is sorted, so its first cell is its smallest. The heap holds the front cell of every row: the candidates for the next smallest pair. The whole grid is never built. Rows after the k-th are left out, because k pairs from earlier rows are already no larger. |
| 2 | Heapify | O(m) for m entries, against O(m log m) for m pushes. |
| 3 | Stop at k pairs, or when the heap is empty | With fewer than k pairs in total the loop must end on its own; popping an empty heap raises. |
| 4 | Pop the smallest sum and keep its position | The sum alone does not say where to go next, so `i` and `j` travel with it. The sum comes first so the heap orders by it. Ties fall to `i, j`, which are ints, so two entries can always be compared. |
| 5 | Output the pair | |
| 6 | Is there a next cell in this row? | The row is exhausted at `j + 1 == len(nums2)`. Indexing past it raises `IndexError`. |
| 7 | Push the next cell of the same row | Only the successor goes in: it is at least as large as the cell just popped, and the other candidates are already there. One in for one out, so the heap never grows beyond one entry per row. |

### Trace: `nums1 = [1, 7, 11]`, `nums2 = [2, 4, 6]`, `k = 3`

| pop `(sum, i, j)` | pair recorded | pushed | heap after (sums) |
|---|---|---|---|
| (start) | | | 3, 9, 13 |
| (3, 0, 0) | [1, 2] | (5, 0, 1) | 5, 9, 13 |
| (5, 0, 1) | [1, 4] | (7, 0, 2) | 7, 9, 13 |
| (7, 0, 2) | [1, 6] | nothing: row 0 is used up | 9, 13 |

Three pairs are recorded, so the loop stops: **[[1, 2], [1, 4], [1, 6]]**.

### C. Two heaps: a running median (Find Median from Data Stream)

```python
import heapq


class MedianFinder:
    def __init__(self):
        self.low = []  # (1)
        self.high = []  # (2)

    def add(self, num):
        heapq.heappush(self.high, -heapq.heappushpop(self.low, -num))  # (3)
        if len(self.high) > len(self.low):  # (4)
            heapq.heappush(self.low, -heapq.heappop(self.high))  # (5)

    def median(self):
        if len(self.low) > len(self.high):  # (6)
            return float(-self.low[0])
        return (-self.low[0] + self.high[0]) / 2  # (7)


finder = MedianFinder()
for x in [5, 2, 8, 1]:
    finder.add(x)
assert finder.median() == 3.5  # 1, 2, 5, 8
finder.add(3)
assert finder.median() == 3.0
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `low` is the smaller half, stored negated | Negating turns the min-heap into a max-heap: `-low[0]` is the **largest** of the small half. |
| 2 | `high` is the larger half | `high[0]` is the **smallest** of the large half. The median is always one of the two roots, or their average. |
| 3 | Send the new number through `low`, and what comes out goes to `high` | `heappushpop` pushes and then removes the largest of `low`. That value is at least as big as everything left in `low`, so every value in `low` stays at most every value in `high`, whichever half `num` belongs to. Pushing straight into one heap would first need a comparison with the roots, and a wrong guess breaks the order between the halves. |
| 4 | Is `high` bigger than `low`? | The rule is `len(low) == len(high)` or one more. Line 3 always adds one to `high`, so it can be one too many. |
| 5 | Move the smallest of `high` into `low` | It restores the sizes, and the order between the halves holds because that value is the smallest of the large half. |
| 6 | Odd count: `low` has the extra element | The median is the largest of the small half. `float` keeps the return type the same as line 7. |
| 7 | Even count: the average of the two roots | `-self.low[0]` undoes the negation. |

### Trace: add 5, 2, 8, 1

| add | what happens | `low` holds | `high` holds | median |
|---|---|---|---|---|
| 5 | goes through `low` into `high`, then line 5 moves it back | {5} | {} | 5.0 |
| 2 | enters `low` and pushes 5 out into `high` | {2} | {5} | 3.5 |
| 8 | passes straight through `low` into `high`; `high` is too big, so line 5 moves 5 | {2, 5} | {8} | 5.0 |
| 1 | enters `low` and pushes 5 out into `high` | {1, 2} | {5, 8} | 3.5 |

### D. The heap itself, written by hand (what `heapq` does)

"Implement a heap" is a question of its own, and in a language without one you need it for every problem above. A heap is a list read as a tree, level by level: the children of index `i` are `2i + 1` and `2i + 2`, and its parent is `(i - 1) // 2`. The only rule is that no parent is larger than its children.

```python
class MinHeap:
    def __init__(self, items=()):
        self.a = list(items)
        for i in reversed(range(len(self.a) // 2)):  # (1)
            self._down(i)

    def push(self, x):
        a = self.a
        a.append(x)  # (2)
        i = len(a) - 1
        while i > 0 and a[i] < a[(i - 1) // 2]:  # (3)
            parent = (i - 1) // 2
            a[i], a[parent] = a[parent], a[i]
            i = parent

    def pop(self):
        a = self.a
        a[0], a[-1] = a[-1], a[0]  # (4)
        smallest = a.pop()
        self._down(0)  # (5)
        return smallest

    def _down(self, i):
        a = self.a
        while 2 * i + 1 < len(a):  # (6)
            child = 2 * i + 1
            if child + 1 < len(a) and a[child + 1] < a[child]:  # (7)
                child += 1
            if not a[child] < a[i]:  # (8)
                return
            a[i], a[child] = a[child], a[i]
            i = child


heap = MinHeap([5, 3, 8, 1, 2])
assert heap.a == [1, 2, 8, 3, 5]
heap.push(0)
assert heap.a == [0, 2, 1, 3, 5, 8]
assert [heap.pop() for _ in range(6)] == [0, 1, 2, 3, 5, 8]  # popping everything sorts: heap sort
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Build: repair every node that has children, from the last one up to the root | The second half of the list are leaves, which are heaps already. Going backward means both children of `i` are in order when `i` is repaired. It is O(n), not O(n log n): most nodes are near the bottom and can only move a step or two. |
| 2 | Put the new value at the end | That keeps the tree full, with no gaps in the list. Only the path from there up to the root can be wrong now. |
| 3 | Move it up while it is smaller than its parent | It stops at the root, or at a parent that is not larger. The tree has log n levels, so a push is O(log n). |
| 4 | Swap the root with the last value, then remove the last | Removing the end of a list is O(1). Removing index 0 would shift every value and break all the parent and child positions. |
| 5 | The value now at the root is probably too large: move it down | Everything below the root is still in order, so only this one value has to find its place, in O(log n). |
| 6 | Is there a left child? | A node without a left child has no right child either, because the levels are filled from the left. |
| 7 | Take the smaller of the two children | It becomes the parent of the other one. If the larger child moved up, it would stand above a smaller value. |
| 8 | No child is smaller: the place is found | It stops at an equal value too, since swapping equal values changes nothing. Only `<` is used, as in `heapq`, so any objects that define `<` work. |

### Trace: `push(0)` and then `pop()` on `[1, 2, 8, 3, 5]`

| step | list | what happens |
|---|---|---|
| push 0 | `[1, 2, 8, 3, 5, 0]` | at the end, index 5; its parent is index 2 |
| up | `[1, 2, 0, 3, 5, 8]` | 0 < 8: swap; now at index 2, parent index 0 |
| up | `[0, 2, 1, 3, 5, 8]` | 0 < 1: swap; at the root, done |
| pop | `[8, 2, 1, 3, 5]` | the root and the last value swapped, 0 removed |
| down | `[1, 2, 8, 3, 5]` | the children are 2 and 1: swap with the smaller one; index 2 has no children, done |

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| Which end is the root | A: lines 1, 6-7 | min-heap keeps the k largest (Kth Largest Element in an Array, in a Stream); a negated key keeps the k smallest (K Closest Points to Origin) or makes a max-heap (Last Stone Weight, Reorganize String) |
| What one item is | A: line 7; B: line 4 | `(key, payload)`; `(sum, row, col)`; `(-count, word)` so that ties fall to the alphabetical order (Top K Frequent Words) |
| When to evict | A: lines 3-4 | size above k (`heappushpop` in Kth Largest Element in a Stream); Maximum Subsequence Score sorts by `nums2` descending and keeps the k largest `nums1` in the heap |
| The frontier | B: lines 1, 7 | the rows of a grid (Find K Pairs with Smallest Sums); the head of each of k lists (Smallest Range Covering Elements from K Lists, Merge k Sorted Lists); each user's latest tweet (Design Twitter); the cheapest workers at both ends (Total Cost to Hire K Workers) |
| Two halves | C: lines 1-5 | the running median (Find Median from Data Stream): small half in a max-heap, large half in a min-heap |
| No heap at all | | Top K Frequent Elements: bucket the values by frequency and read the buckets from the top, O(n) |

## Pitfalls

* Python's `heapq` is a min-heap; push `-x` for a max-heap.
* Put a tie-breaker (an index) in tuples so incomparable objects are never compared.
* Two heaps for the median: keep their sizes within one and rebalance after every insert.

<!-- generated:ladder -->

### Problems, easiest first (14: 2 easy, 10 medium, 2 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets |
|---|---|---|---|---|
| 703 | [Kth Largest Element in a Stream](703.Kth_Largest_Element_in_a_Stream.md) | Easy | heap, design | N150 A2Z |
| 1046 | [Last Stone Weight](1046.Last_Stone_Weight.md) | Easy | heap, simulation | N150 |
| 215 | [Kth Largest Element in an Array](215.Kth_Largest_Element_in_an_Array.md) | Medium | heap, quickselect | N150 TI150 A2Z G169 LC75 |
| 347 | [Top K Frequent Elements](347.Top_K_Frequent_Elements.md) | Medium | bucket-sort, heap, hashing | N150 A2Z |
| 355 | [Design Twitter](355.Design_Twitter.md) | Medium | heap, design, hashing | N150 A2Z |
| 373 | [Find K Pairs with Smallest Sums](373.Find_K_Pairs_with_Smallest_Sums.md) | Medium | heap | TI150 |
| 692 | [Top K Frequent Words](692.Top_K_Frequent_Words.md) | Medium | heap, hashing, sorting | G169 |
| 767 | [Reorganize String](767.Reorganize_String.md) | Medium | heap, greedy, counting |  |
| 973 | [K Closest Points to Origin](973.K_Closest_Points_to_Origin.md) | Medium | heap, quickselect | N150 G169 |
| 2336 | [Smallest Number in Infinite Set](2336.Smallest_Number_in_Infinite_Set.md) | Medium | heap, design | LC75 |
| 2462 | [Total Cost to Hire K Workers](2462.Total_Cost_to_Hire_K_Workers.md) | Medium | heap, two-pointers | LC75 |
| 2542 | [Maximum Subsequence Score](2542.Maximum_Subsequence_Score.md) | Medium | heap, sorting, greedy | LC75 |
| 295 | [Find Median from Data Stream](295.Find_Median_from_Data_Stream.md) | Hard | heap, design | N150 TI150 A2Z G169 |
| 632 | [Smallest Range Covering Elements from K Lists](632.Smallest_Range_Covering_Elements_from_K_Lists.md) | Hard | heap, sliding-window | G169 |

### Same pattern, filed elsewhere (14)

| # | Problem | Difficulty | Folder |
|---|---|---|---|
| 253 | [Meeting Rooms II](../Intervals/253.Meeting_Rooms_II.md) | Medium | Intervals |
| 274 | [H-Index](../Arrays_and_Hashing/274.H-Index.md) | Medium | Arrays and Hashing |
| 378 | [Kth Smallest Element in a Sorted Matrix](../Binary_Search/378.Kth_Smallest_Element_in_a_Sorted_Matrix.md) | Medium | Binary Search |
| 451 | [Sort Characters By Frequency](../Strings/451.Sort_Characters_By_Frequency.md) | Medium | Strings |
| 743 | [Network Delay Time](../Graph_Shortest_Path/743.Network_Delay_Time.md) | Medium | Graph Shortest Path |
| 1631 | [Path With Minimum Effort](../Graph_Shortest_Path/1631.Path_With_Minimum_Effort.md) | Medium | Graph Shortest Path |
| 1642 | [Furthest Building You Can Reach](../Greedy/1642.Furthest_Building_You_Can_Reach.md) | Medium | Greedy |
| 1976 | [Number of Ways to Arrive at Destination](../Graph_Shortest_Path/1976.Number_of_Ways_to_Arrive_at_Destination.md) | Medium | Graph Shortest Path |
| 23 | [Merge k Sorted Lists](../Divide_and_Conquer/23.Merge_k_Sorted_Lists.md) | Hard | Divide and Conquer |
| 502 | [IPO](../Greedy/502.IPO.md) | Hard | Greedy |
| 630 | [Course Schedule III](../Greedy/630.Course_Schedule_III.md) | Hard | Greedy |
| 778 | [Swim in Rising Water](../Graph_Shortest_Path/778.Swim_in_Rising_Water.md) | Hard | Graph Shortest Path |
| 871 | [Minimum Number of Refueling Stops](../Greedy/871.Minimum_Number_of_Refueling_Stops.md) | Hard | Greedy |
| 1851 | [Minimum Interval to Include Each Query](../Intervals/1851.Minimum_Interval_to_Include_Each_Query.md) | Hard | Intervals |

<!-- /generated:ladder -->
