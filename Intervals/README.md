# Intervals

Sort by start (or end), then merge, count overlaps or sweep through events. Cue: meetings, ranges, overlapping segments, "minimum rooms", inserting into a sorted range list.

## Recognise it

* Meetings, bookings, ranges, segments: merge, insert, count overlaps, "minimum rooms", "remove the fewest to make them disjoint".

## Core idea

Sort first. By **start** to merge or insert (only the last merged interval can overlap the next). By **end** to choose the most non-overlapping intervals (greedy: finishing early leaves the most room). For overlap counts, sweep over sorted start and end events, or keep a min-heap of end times.

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. Sort by start and extend the last interval (Merge Intervals)

```python
def merge(intervals):
    out = []
    for start, end in sorted(intervals):  # (1)
        if out and start <= out[-1][1]:  # (2)
            out[-1][1] = max(out[-1][1], end)  # (3)
        else:
            out.append([start, end])  # (4)
    return out  # (5)


assert merge([[1, 3], [8, 10], [2, 6], [9, 9]]) == [[1, 6], [8, 10]]
assert merge([[1, 4], [4, 5]]) == [[1, 5]] and merge([[1, 10], [2, 3]]) == [[1, 10]] and merge([]) == []
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Visit the intervals in order of start | Once sorted, only the last merged interval can overlap the next one; every earlier one ends before the last one starts. Unsorted, a late interval could bridge several earlier ones that this line never compares it with. |
| 2 | The new interval starts no later than the last merged one ends | `out and` covers the first interval. `<=` merges intervals that only touch (`[1, 4]` and `[4, 5]`); use `<` when touching does not count as overlap. |
| 3 | Overlap: push the end out to the larger of the two ends | It has to be `max`. A later interval can sit entirely inside the last one (`[1, 10]` then `[2, 3]`); assigning `end` would shrink the merged interval to 3. |
| 4 | Gap: start a new merged interval | A fresh `[start, end]` list, so editing `out` never changes the caller's lists. |
| 5 | The merged intervals, already in order | Sorting by start made the output sorted too. |

### Trace: `[[1, 3], [8, 10], [2, 6], [9, 9]]`, sorted to `[1, 3], [2, 6], [8, 10], [9, 9]`

| (start, end) | last merged | `start <= last end`? | action | `out` after |
|---|---|---|---|---|
| (1, 3) | none | | new interval | [[1, 3]] |
| (2, 6) | [1, 3] | 2 <= 3, yes | `end = max(3, 6)` | [[1, 6]] |
| (8, 10) | [1, 6] | 8 <= 6, no | new interval | [[1, 6], [8, 10]] |
| (9, 9) | [8, 10] | 9 <= 10, yes | `end = max(10, 9)`, stays 10 | [[1, 6], [8, 10]] |

### B. Keep the most intervals: sort by end (Non-overlapping Intervals)

```python
def erase_overlap(intervals):  # fewest intervals to remove so the rest do not overlap
    removed, last_end = 0, float("-inf")  # (1)
    for start, end in sorted(intervals, key=lambda p: p[1]):  # (2)
        if start < last_end:  # (3)
            removed += 1  # (4)
        else:
            last_end = end  # (5)
    return removed  # (6)


assert erase_overlap([[1, 2], [2, 3], [3, 4], [1, 3]]) == 1
assert erase_overlap([[1, 2], [1, 2], [1, 2]]) == 2 and erase_overlap([]) == 0
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Count removals; `last_end` is the end of the last interval kept | Starting at minus infinity means the first interval always fits, so there is no special case for the first one or for empty input. |
| 2 | Visit the intervals by end time | Greedy: the interval that finishes first leaves the most room for the rest. Sorting by start is the classic wrong greedy: one long interval that starts first blocks many short ones. |
| 3 | The interval starts before the last kept one ends: overlap | Strict `<`: starting exactly when another ends is fine. Minimum Arrows flips it: touching balloons share an arrow, so its test is `start > arrow_x`. |
| 4 | Drop it and count it | It ends no earlier than the kept interval (sorted by end), so dropping it is never worse than dropping the kept one. |
| 5 | No overlap: keep it and move the boundary | `last_end` changes only on a keep. Updating it on a removal would push the boundary later and wrongly reject intervals that fit. |
| 6 | The number removed | The number kept is `len(intervals) - removed`. Minimum Arrows returns that kept count: its `arrows += 1` is this keep branch. |

### Trace: `[[1, 2], [2, 3], [3, 4], [1, 3]]`, sorted by end to `[1, 2], [2, 3], [1, 3], [3, 4]`

| (start, end) | `last_end` before | `start < last_end`? | action | removed after |
|---|---|---|---|---|
| (1, 2) | -inf | no | keep, `last_end = 2` | 0 |
| (2, 3) | 2 | 2 < 2, no | keep, `last_end = 3` | 0 |
| (1, 3) | 3 | 1 < 3, yes | remove | 1 |
| (3, 4) | 3 | 3 < 3, no | keep, `last_end = 4` | 1 |

### C. How many are open at once: a heap of end times (Meeting Rooms II)

```python
import heapq


def min_rooms(meetings):
    ends = []  # (1)
    for start, end in sorted(meetings):  # (2)
        if ends and ends[0] <= start:  # (3)
            heapq.heapreplace(ends, end)  # (4)
        else:
            heapq.heappush(ends, end)  # (5)
    return len(ends)  # (6)


assert min_rooms([[0, 30], [5, 10], [15, 20]]) == 2
assert min_rooms([[1, 5], [5, 8]]) == 1 and min_rooms([[7, 10], [2, 4]]) == 1 and min_rooms([]) == 0
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | A min-heap holding the end time of each meeting that has a room | `ends[0]` is the room that frees up first, found in O(1) and kept up to date in O(log n). A plain list would need a scan per meeting. |
| 2 | Visit the meetings in order of start | Each meeting asks one question at the moment it begins: is a room free right now? |
| 3 | The room that frees first is already free | `<=`: a meeting that ends at 10 and one that starts at 10 can share a room. If the earliest room is still busy, every other room is too. |
| 4 | Reuse it: replace that end time with the new one | `heapreplace` pops and pushes in one step. Pushing without popping would leave the old end behind and count the room twice. |
| 5 | Nothing is free: open a new room | The heap grows only when every room is busy. |
| 6 | The heap size is the rooms needed | Entries are replaced, never removed, so the size at the end equals the peak. |

### Trace: `[[0, 30], [5, 10], [15, 20]]`

| (start, end) | `ends[0]` | free? | action | `ends` after |
|---|---|---|---|---|
| (0, 30) | none | | push 30 | [30] |
| (5, 10) | 30 | 30 <= 5, no | push 10 | [10, 30] |
| (15, 20) | 10 | 10 <= 15, yes | replace 10 with 20 | [20, 30] |

Two rooms.

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| Sort key | A: line 1, B and C: line 2 | **start** to merge or sweep (Merge Intervals, Meeting Rooms, Employee Free Time); **end** to keep the most (Non-overlapping Intervals, Minimum Arrows) |
| Overlap test | A: line 2, B: line 3, C: line 3 | `<=` merges touching intervals; Meeting Rooms returns False only when `start < previous end`; Minimum Arrows opens a new arrow when `start > arrow_x` |
| What the loop remembers | A: `out[-1][1]`, B: `last_end`, C: `ends` | a reach, an end, or a heap of ends. Employee Free Time keeps one `reach` and records the gap `reach` to `start` when `start > reach`, then `reach = max(reach, end)` |
| Input already sorted | | Insert Interval needs no sort: copy those that end before the new one, merge the overlapping ones with `min` of starts and `max` of ends, copy the rest |
| Queries against intervals | | Number of Flowers in Full Bloom: two sorted lists and `bisect`; Minimum Interval to Include Each Query: sort queries too and keep a heap of `(size, right)` |

## Pitfalls

* Decide whether touching intervals (`[1,2]` and `[2,3]`) overlap; the problem statement says.
* Merging needs `max(end)`: a later interval can sit entirely inside the current one.
* Sorting by start for "maximum non-overlapping" is the classic wrong greedy; sort by end.

<!-- generated:ladder -->

### Problems, easiest first (10: 2 easy, 5 medium, 3 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 228 | [Summary Ranges](228.Summary_Ranges.md) | Easy | intervals, arrays | TI150 | Review |
| 252 | [Meeting Rooms](252.Meeting_Rooms.md) | Easy | intervals, sorting | N150 G169 | Review |
| 56 | [Merge Intervals](56.Merge_Intervals.md) | Medium | intervals, sorting, greedy | N150 TI150 A2Z G169 | Re-check |
| 57 | [Insert Interval](57.Insert_Interval.md) | Medium | intervals, greedy | N150 TI150 A2Z G169 | Re-check |
| 253 | [Meeting Rooms II](253.Meeting_Rooms_II.md) | Medium | intervals, heap, line-sweep | N150 G169 | Review |
| 435 | [Non-overlapping Intervals](435.Non-overlapping_Intervals.md) | Medium | intervals, greedy, sorting | N150 A2Z G169 LC75 | Re-check |
| 452 | [Minimum Number of Arrows to Burst Balloons](452.Minimum_Number_of_Arrows_to_Burst_Balloons.md) | Medium | intervals, greedy, sorting | TI150 LC75 | Review |
| 759 | [Employee Free Time](759.Employee_Free_Time.md) | Hard | intervals, line-sweep, sorting | G169 | Review |
| 1851 | [Minimum Interval to Include Each Query](1851.Minimum_Interval_to_Include_Each_Query.md) | Hard | intervals, heap, line-sweep, sorting | N150 | Review |
| 2251 | [Number of Flowers in Full Bloom](2251.Number_of_Flowers_in_Full_Bloom.md) | Hard | line-sweep, binary-search, intervals |  | Review |

### Same pattern, filed elsewhere (7)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 836 | [Rectangle Overlap](../Math/836.Rectangle_Overlap.md) | Easy | Math | Review |
| 763 | [Partition Labels](../Greedy/763.Partition_Labels.md) | Medium | Greedy | Review |
| 1094 | [Car Pooling](../Prefix_Sum/1094.Car_Pooling.md) | Medium | Prefix Sum | Review |
| 699 | [Falling Squares](../Range_Queries/699.Falling_Squares.md) | Hard | Range Queries | Review |
| 715 | [Range Module](../Range_Queries/715.Range_Module.md) | Hard | Range Queries | Review |
| 732 | [My Calendar III](../Range_Queries/732.My_Calendar_III.md) | Hard | Range Queries | Review |
| 1235 | [Maximum Profit in Job Scheduling](../DP/1235.Maximum_Profit_in_Job_Scheduling.md) | Hard | DP | Review |

<!-- /generated:ladder -->
