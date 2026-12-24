---
difficulty: Medium
tags: [greedy, union-find]
---

# GFG 8. Job Sequencing Problem

**Link:** [GeeksforGeeks: Job Sequencing Problem](https://www.geeksforgeeks.org/problems/job-sequencing-problem-1587115620/1)
**Sheets:** Striver A2Z, Apna College 375, Love Babbar 450

## Problem Statement

You have jobs, each with a deadline and a profit. Every job takes exactly one unit of time, only one job can run at a time, and a job pays its profit only if it finishes by its deadline (time units are `1, 2, 3, ...`, so a job with deadline `d` may use any slot from `1` to `d`). Return two numbers: how many jobs are done in a best schedule, and the total profit of that schedule.

* **Example:** `deadline = [3, 1, 2, 2], profit = [50, 10, 20, 30]` → `[3, 100]` (jobs with profits `50, 20, 30`; the profit-`10` job loses its only slot)
* **Constraints:** `n ≤ 10^5`, `1 ≤ deadline[i] ≤ n`, `1 ≤ profit[i] ≤ 500`. GFG expects `O(n log n)` time and `O(n)` space.
* **Signature:** `jobSequencing(self, deadline, profit)` returns `[count, total_profit]`. This is GFG's current version, where every job takes one unit; the classic textbook version returns the schedule itself (see Follow-ups).

## Recognition Signal

> [!TIP]
> "Unit-time jobs with deadlines and profits" → sort by profit, give each job the latest free slot at or before its deadline, skip it if there is none.

## Approach Ladder

| Step | Idea | Time | Space |
|---|---|---|---|
| Brute force | Try every subset of jobs; it is feasible if, sorted by deadline, the `k`-th job has deadline `≥ k`. Keep the best profit. | O(2ⁿ · n log n) | O(n) |
| Better | Sort by profit, descending. For each job scan the slots down from its deadline to find a free one. | O(n²) | O(n) |
| Optimal | The same greedy, but a union-find "latest free slot at or before `t`" replaces the scan. | O(n log n) | O(n) |

## How It Works

**Scan for a free slot** shows the greedy idea in its simplest form. Take the jobs with the highest profit first. Do each one as late as its deadline allows, because then the earlier slots stay free for other jobs. To find the slot, go backwards from the deadline until one is free. If there is none, the job is left out. Every job already placed earns at least as much, so nobody has to leave. The scan can take O(n) for each job, which is too slow for 100,000 jobs with late deadlines. Union-find jumps to the free slot directly.

**Optimized solution.** Take the jobs with the highest profit first. Put each job into the latest free slot before its deadline, because then the earlier slots stay free for jobs with closer deadlines. If there is no free slot, leave the job out. To find the latest free slot quickly, every taken slot points to the one before it. Following these pointers leads to a free slot, and the way is shortened each time. So apart from the sorting, which takes O(n log n), every job needs almost constant time.

Why take the highest profit first? Suppose a best plan leaves out the job with the highest profit. Then this job can take the place of another job in a slot before its deadline, and the total does not get smaller. So there is always a best plan that contains it, and the same thought works for the jobs after it.

## Code Snippet (Brute Force)

```python
from typing import List


class Solution:
    def jobSequencing(self, deadline: List[int], profit: List[int]) -> List[int]:
        n = len(deadline)
        best = [0, 0]
        for mask in range(1 << n):
            picked = [i for i in range(n) if mask >> i & 1]
            slots = sorted(deadline[i] for i in picked)
            # feasible when the k-th job (1-based) in deadline order has deadline >= k
            if all(d >= k for k, d in enumerate(slots, 1)):
                total = sum(profit[i] for i in picked)
                if total > best[1]:
                    best = [len(picked), total]
        return best
```

## Code Snippet (Scan for a Free Slot)

```python
from typing import List


class Solution:
    def jobSequencing(self, deadline: List[int], profit: List[int]) -> List[int]:
        jobs = sorted(zip(profit, deadline), reverse=True)
        taken = [False] * (max(deadline) + 1)
        count = total = 0
        for gain, last in jobs:
            for slot in range(last, 0, -1):
                if not taken[slot]:
                    taken[slot] = True
                    count += 1
                    total += gain
                    break
        return [count, total]
```

## Code Snippet (Optimized)

```python
from typing import List


class Solution:
    def jobSequencing(self, deadline: List[int], profit: List[int]) -> List[int]:
        n = len(deadline)
        free = list(range(n + 1))  # free[t]: the latest free slot at or before t (0 = none)

        def latest(t):
            root = t
            while free[root] != root:
                root = free[root]
            while t != root:  # compress the path
                nxt = free[t]
                free[t] = root
                t = nxt
            return root

        count = total = 0
        for i in sorted(range(n), key=lambda i: -profit[i]):
            slot = latest(min(deadline[i], n))
            if slot > 0:
                free[slot] = slot - 1  # taken: later lookups fall through to slot - 1
                count += 1
                total += profit[i]
        return [count, total]
```

## Code, line by line

**Brute force**

| Line | Why it is written this way |
|---|---|
| `for mask in range(1 << n):` | Every subset of jobs is a mask. The feasible ones are checked below, and the best profit is kept. |
| `slots = sorted(deadline[i] for i in picked)` | Deadlines in increasing order, which is the order a feasible schedule must serve them in: tightest deadline first. |
| `if all(d >= k for k, d in enumerate(slots, 1)):` | `enumerate(slots, 1)` starts at 1: the k-th job in deadline order finishes at time k, so it needs a deadline of at least k. If every job passes, a schedule exists. |

**Scan for a Free Slot**

| Line | Why it is written this way |
|---|---|
| `jobs = sorted(zip(profit, deadline), reverse=True)` | The job with the highest profit comes first. |
| `taken = [False] * (max(deadline) + 1)` | One entry for each time slot; slot 0 is not used. |
| `count = total = 0` | Number of jobs and their profit. |
| `for gain, last in jobs:` | Decide for each job in this order. |
| `for slot in range(last, 0, -1):` | From the latest allowed slot down to the first. |
| `if not taken[slot]:` | This slot is still free. |
| `taken[slot] = True` | The job is done here. |
| `count += 1` | One more job is done. |
| `total += gain` | Its profit is added as well. |
| `break` | Each job is done only once. |
| `return [count, total]` | The two numbers the problem asks for. |

**Optimized solution**

| Line | Why it is written this way |
|---|---|
| `n = len(deadline)` | The number of jobs. |
| `free = list(range(n + 1))` | `free[t]` points to the latest free slot at or before `t`. Every slot starts pointing at itself, meaning free. Slot 0 means no slot. `n` jobs can never use more than `n` slots, so indexes 0 to `n` are enough. |
| `root = t` | Begin at the slot that was asked for. |
| `while free[root] != root:` | Follow the pointers until a slot that points at itself: that slot is still free. A taken slot points down to `slot - 1`, so this skips taken ones. |
| `root = free[root]` | This slot is taken, so go to an earlier one. |
| `while t != root:` | Go along the same way a second time. |
| `nxt = free[t]` | Save the next slot before the pointer changes. |
| `free[t] = root` | Path compression. Every slot passed on the way now points straight at the answer, so later lookups are almost instant. |
| `t = nxt` | Go on to the saved slot. |
| `return root` | The latest free slot, or 0 if there is none. |
| `count = total = 0` | No job has been placed yet. |
| `for i in sorted(range(n), key=lambda i: -profit[i]):` | The greedy order: highest profit first. It sorts job indexes, so the deadline can be looked up by the same index. The minus sign makes the sort descending. |
| `slot = latest(min(deadline[i], n))` | A deadline can be larger than `n`, but only `n` slots matter, so clamp it to keep the index valid. |
| `if slot > 0:` | 0 is the sentinel for no free slot at or before the deadline, so the job is skipped. Otherwise it is taken. |
| `free[slot] = slot - 1` | Mark the slot taken by pointing it at `slot - 1`. A later lookup that lands here falls through to the next free slot below. This is the union step. |
| `count += 1` | One more job is done. |
| `total += profit[i]` | Add the profit of this job. |
| `return [count, total]` | The number of jobs and their total profit. |

## Dry Run

`deadline = [3, 1, 2, 2]`, `profit = [50, 10, 20, 30]`; `free = [0, 1, 2, 3, 4]` (`free[t]` is the latest free slot at or before `t`, `0` meaning none):

| job (profit, deadline) | latest free slot | action | `count`, `total` |
|---|---|---|---|
| (50, 3) | 3 | take; `free[3] = 2` | 1, 50 |
| (30, 2) | 2 | take; `free[2] = 1` | 2, 80 |
| (20, 2) | 1 (`2 → 1`) | take; `free[1] = 0` | 3, 100 |
| (10, 1) | 0 (`1 → 0`) | none left, skip | 3, 100 |

The answer is `[3, 100]`.

## Bugs to Watch

> [!WARNING]
> * A deadline above `n` indexes past the array; use `min(deadline[i], n)`.
> * Slot `0` is the sentinel for "none free"; count a job only when the slot found is positive.
> * After using `slot`, link it to `slot - 1`, not `slot + 1`, or taken slots get reused.
> * Sorting by deadline first and then taking the biggest profits is wrong without evictions; sort by profit.
> * Compress the path inside `latest`, or long runs of taken slots make each lookup linear.

## Test Cases

* Example: `deadline = [3, 1, 2, 2]`, `profit = [50, 10, 20, 30]` → `[3, 100]`
* Three jobs share slot `1`: `deadline = [4, 1, 1, 1]`, `profit = [20, 10, 40, 30]` → `[2, 60]`
* More jobs than slots: `deadline = [2, 1, 2, 1, 1]`, `profit = [100, 19, 27, 25, 15]` → `[2, 127]`
* Single job: `deadline = [1]`, `profit = [7]` → `[1, 7]`
* All deadlines `1`: `deadline = [1, 1, 1]`, `profit = [5, 9, 2]` → `[1, 9]`
* Everything fits: `deadline = [1, 2, 3]`, `profit = [5, 9, 2]` → `[3, 16]`
* Total profit counts, not the number of jobs: `deadline = [2, 2, 1]`, `profit = [1, 1, 100]` → `[2, 101]`

## Clarifying Questions

* Job lengths? → All one unit.
* Deadline larger than `n`? → Not allowed here, but cap it at `n`: no more than `n` jobs can ever run.
* Is the count of jobs unique? → Yes: every maximum-profit schedule has the same number of jobs, because profits are positive and all maximal feasible sets have the same size.
* Do I need the order of the jobs? → Not in GFG's version.

## Follow-ups & Variations

* The classic version that returns the schedule? → Record the job id in the slot you take, then read the slots in order.
* A heap instead of union-find? → Sort by deadline, push each profit onto a min-heap, and pop the smallest whenever the heap is larger than the current deadline: `O(n log n)`.
* Jobs that take different times? → The matroid argument breaks. [630. Course Schedule III](../Greedy/630.Course_Schedule_III.md) handles durations with a max-heap that swaps out the longest job, but it maximizes how many jobs fit, not their profit: with `(time, deadline, profit)` jobs `(2, 2, 100)`, `(1, 2, 1)`, `(1, 2, 1)` that eviction keeps profit 2 instead of 100. With profits it is a knapsack-style DP over time, jobs sorted by deadline.
* Jobs with start and end times, weighted? → [1235. Maximum Profit in Job Scheduling](../DP/1235.Maximum_Profit_in_Job_Scheduling.md), a DP with binary search.

## Related

* [630. Course Schedule III](../Greedy/630.Course_Schedule_III.md): deadlines with a heap, but with different durations
* [1235. Maximum Profit in Job Scheduling](../DP/1235.Maximum_Profit_in_Job_Scheduling.md): weighted jobs on a timeline
* [435. Non-overlapping Intervals](../Intervals/435.Non-overlapping_Intervals.md): the unweighted greedy on intervals
* [GFG 9. Fractional Knapsack](GFG09.Fractional_Knapsack.md): another greedy by a sorted key
