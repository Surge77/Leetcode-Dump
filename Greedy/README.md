# Greedy

Take the locally best choice when an exchange argument shows it never hurts. Cue: scheduling, jumps, gas stations, "minimum number of …" where sorting reveals the order to decide in.

## Recognise it

* "Minimum number of …", "can you reach …", "maximum profit" where a sort or a running best reveals the order to decide in.
* Jump game, gas station, task scheduling, assigning cookies, candy distribution, stock buy/sell with unlimited trades.

## Core idea

Make the locally best choice and never revisit it. It is only correct if an **exchange argument** holds: any optimal solution can be changed to include your choice without getting worse. If you can't argue that, it's probably DP.

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. Sort, then pair from both ends (Boats to Save People)

```python
def min_boats(weights, limit):  # each boat holds at most 2 people, total weight <= limit
    weights = sorted(weights)  # (1)
    lo, hi, boats = 0, len(weights) - 1, 0  # (2)
    while lo <= hi:  # (3)
        if weights[lo] + weights[hi] <= limit:  # (4)
            lo += 1
        hi -= 1  # (5)
        boats += 1  # (6)
    return boats


assert min_boats([3, 2, 2, 1], 3) == 3
assert min_boats([3, 5, 3, 4], 5) == 4
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Sort by weight | The heaviest person is the hardest to place; sorting lines everyone up so the lightest and heaviest are at the two ends. |
| 2 | Lightest at `lo`, heaviest at `hi` | Each round seats the heaviest person still waiting. |
| 3 | `<=`, not `<` | When `lo == hi`, one person is left and still needs a boat. |
| 4 | Can the heaviest take the lightest along? | If even the lightest does not fit with them, nobody does, so the heaviest goes alone. Pairing with the lightest never hurts: anyone else who could join them is heavier. |
| 5 | The heaviest always boards this boat | So `hi` moves every round, with or without a partner. |
| 6 | One boat per round | |

Trace on `[3, 2, 2, 1]`, `limit = 3`, sorted to `[1, 2, 2, 3]`:

| lo | hi | pair | fits? | boats |
|---|---|---|---|---|
| 0 | 3 | 1 + 3 | no: 3 alone | 1 |
| 0 | 2 | 1 + 2 | yes | 2 |
| 1 | 1 | the last 2 alone | | **3** |

### B. Go in order; when a limit breaks, use the best option seen so far (heap)

```python
import heapq


def min_refuel_stops(target, fuel, stations):  # stations: (position, litres) by position; 1 litre = 1 km
    passed = []  # (1)
    stops = 0
    for pos, litres in list(stations) + [(target, 0)]:  # (2)
        while fuel < pos:  # (3)
            if not passed:  # (4)
                return -1
            fuel += -heapq.heappop(passed)  # (5)
            stops += 1
        heapq.heappush(passed, -litres)  # (6)
    return stops


assert min_refuel_stops(100, 10, [(10, 60), (20, 30), (30, 30), (60, 40)]) == 2
assert min_refuel_stops(1, 1, []) == 0 and min_refuel_stops(100, 1, [(10, 100)]) == -1
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Stations driven past but not used yet | A max-heap: `heapq` is a min-heap, so store negated values. |
| 2 | Visit the stations in order, then the target | The target is one last checkpoint with no fuel, so the same loop handles it. |
| 3 | Cannot reach this point: the limit breaks | `fuel` is how far the car can get in total. `while`: one refuel may not be enough. |
| 4 | Nothing left to take | Every passed station is already used, so the point is unreachable. |
| 5 | Refuel at the **biggest** station passed | Decided only now, looking back: the biggest one gives the most distance per stop, so it needs the fewest stops. Negate back. |
| 6 | This station becomes an option | Not used yet; it may be chosen later if a limit breaks. |

Trace on the first example (`fuel = 10`): reach 10 (push 60) → 20 is out of reach, take 60 (fuel 70, 1 stop), push 30 → 30 (push 30) → 60 (push 40) → 100 is out of reach, take 40 (fuel 110, 2 stops): **2**.

### C. Keep a running best while scanning (Jump Game)

```python
def can_jump(nums):
    reach = 0  # (1)
    for i, step in enumerate(nums):
        if i > reach:  # (2)
            return False
        reach = max(reach, i + step)  # (3)
    return True  # (4)


def max_profit_unlimited(prices):
    return sum(max(0, b - a) for a, b in zip(prices, prices[1:]))  # (5)


assert can_jump([2, 3, 1, 1, 4]) and not can_jump([3, 2, 1, 0, 4])
assert max_profit_unlimited([7, 1, 5, 3, 6, 4]) == 7
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | The farthest index reachable so far | One number replaces trying every jump sequence. |
| 2 | Index `i` is beyond every reachable index | Stuck: nothing before `i` can jump this far. |
| 3 | Standing on `i`, the reach may grow | Keep the maximum; a shorter jump never helps more. |
| 4 | Never stuck, so the end is reachable | |
| 5 | Take every price rise | With unlimited trades, the sum of all upward steps is the best profit, and each step is one buy-sell. |

Trace for `[3, 2, 1, 0, 4]`: reach 3, 3, 3, 3, then `i = 4 > 3`: **False**.

### The slots each problem fills in

| Slot | Question | Examples |
|---|---|---|
| Sort key | What order makes the choice obvious? | by weight (boats), by end time (intervals), by deadline (Course Schedule III) |
| Decision | What is decided per item, and why is it safe? | pair with the lightest; take the biggest passed option; extend the reach |
| Heap or not | Is the choice "the best one seen so far"? | yes: heap (502 IPO, 630, 871); no: a running max or two pointers |
| Check | Is greedy actually right here? | brute-force a few small cases; if greedy fails one, the problem needs DP |

## Pitfalls

* Greedy that "looks right" often fails: test it against a brute force on small random inputs (that's what this repo's checks do).
* Two-pass greedies (candy, trapping water) handle constraints from the left and from the right separately.
* Interval scheduling: sort by end, not start.

<!-- generated:ladder -->

### Problems, easiest first (24: 6 easy, 14 medium, 4 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 121 | [Best Time to Buy and Sell Stock](121.Best_Time_to_Buy_and_Sell_Stock.md) | Easy | greedy, arrays | N150 TI150 A2Z G169 | Re-check |
| 455 | [Assign Cookies](455.Assign_Cookies.md) | Easy | greedy, sorting, two-pointers | A2Z | Review |
| 605 | [Can Place Flowers](605.Can_Place_Flowers.md) | Easy | greedy, arrays | LC75 | Review |
| 860 | [Lemonade Change](860.Lemonade_Change.md) | Easy | greedy, simulation | A2Z | Review |
| 1920 | [Build Array from Permutation](1920.Build_Array_from_Permutation.md) | Easy | arrays, math, greedy |  | Re-check |
| 2094 | [Finding 3-Digit Even Numbers](2094.Finding_3-Digit_Even_Numbers.md) | Easy | counting, greedy |  | Re-check |
| 45 | [Jump Game II](45.Jump_Game_II.md) | Medium | greedy, graph-bfs | N150 TI150 A2Z | Review |
| 55 | [Jump Game](55.Jump_Game.md) | Medium | greedy | N150 TI150 A2Z G169 | Review |
| 122 | [Best Time to Buy and Sell Stock II](122.Best_Time_to_Buy_and_Sell_Stock_II.md) | Medium | greedy | TI150 A2Z | Review |
| 134 | [Gas Station](134.Gas_Station.md) | Medium | greedy, prefix-sum | N150 TI150 G169 | Review |
| 179 | [Largest Number](179.Largest_Number.md) | Medium | greedy, sorting, strings | G169 | Review |
| 334 | [Increasing Triplet Subsequence](334.Increasing_Triplet_Subsequence.md) | Medium | greedy, dp-lis | LC75 | Review |
| 621 | [Task Scheduler](621.Task_Scheduler.md) | Medium | greedy, counting | N150 A2Z G169 | Review |
| 649 | [Dota2 Senate](649.Dota2_Senate.md) | Medium | greedy, queue, simulation | LC75 | Review |
| 678 | [Valid Parenthesis String](678.Valid_Parenthesis_String.md) | Medium | greedy, strings | N150 | Review |
| 763 | [Partition Labels](763.Partition_Labels.md) | Medium | greedy, intervals, hashing | N150 | Review |
| 846 | [Hand of Straights](846.Hand_of_Straights.md) | Medium | greedy, hashing, sorting | N150 A2Z | Review |
| 1642 | [Furthest Building You Can Reach](1642.Furthest_Building_You_Can_Reach.md) | Medium | greedy, heap |  | Review |
| 1899 | [Merge Triplets to Form Target Triplet](1899.Merge_Triplets_to_Form_Target_Triplet.md) | Medium | greedy, arrays | N150 | Review |
| 2918 | [Minimum Equal Sum of Two Arrays After Replacing Zeros](2918.Minimum_Equal_Sum_of_Two_Arrays_After_Replacing_Zeros.md) | Medium | greedy, math |  | Re-check |
| 135 | [Candy](135.Candy.md) | Hard | greedy, arrays | TI150 A2Z | Review |
| 502 | [IPO](502.IPO.md) | Hard | greedy, heap, sorting | TI150 | Review |
| 630 | [Course Schedule III](630.Course_Schedule_III.md) | Hard | greedy, heap, sorting |  | Review |
| 871 | [Minimum Number of Refueling Stops](871.Minimum_Number_of_Refueling_Stops.md) | Hard | greedy, heap |  | Review |

### Same pattern, filed elsewhere (22)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 392 | [Is Subsequence](../Two_Pointers/392.Is_Subsequence.md) | Easy | Two Pointers | Review |
| 1903 | [Largest Odd Number in String](../Strings/1903.Largest_Odd_Number_in_String.md) | Easy | Strings | Review |
| 2900 | [Longest Unequal Adjacent Groups Subsequence I](../Two_Pointers/2900.Longest_Unequal_Adjacent_Groups_Subsequence_I.md) | Easy | Two Pointers | Re-check |
| 11 | [Container With Most Water](../Two_Pointers/11.Container_With_Most_Water.md) | Medium | Two Pointers | Re-check |
| 12 | [Integer to Roman](../Matrix_and_Simulation/12.Integer_to_Roman.md) | Medium | Matrix and Simulation | Review |
| 53 | [Maximum Subarray](../DP/53.Maximum_Subarray.md) | Medium | DP | Re-check |
| 56 | [Merge Intervals](../Intervals/56.Merge_Intervals.md) | Medium | Intervals | Re-check |
| 57 | [Insert Interval](../Intervals/57.Insert_Interval.md) | Medium | Intervals | Re-check |
| 402 | [Remove K Digits](../Stack/402.Remove_K_Digits.md) | Medium | Stack | Review |
| 435 | [Non-overlapping Intervals](../Intervals/435.Non-overlapping_Intervals.md) | Medium | Intervals | Re-check |
| 452 | [Minimum Number of Arrows to Burst Balloons](../Intervals/452.Minimum_Number_of_Arrows_to_Burst_Balloons.md) | Medium | Intervals | Review |
| 714 | [Best Time to Buy and Sell Stock with Transaction Fee](../DP/714.Best_Time_to_Buy_and_Sell_Stock_with_Transaction_Fee.md) | Medium | DP | Review |
| 767 | [Reorganize String](../Top_K_Elements/767.Reorganize_String.md) | Medium | Top K Elements | Review |
| 853 | [Car Fleet](../Stack/853.Car_Fleet.md) | Medium | Stack | Review |
| 1011 | [Capacity To Ship Packages Within D Days](../Binary_Search/1011.Capacity_To_Ship_Packages_Within_D_Days.md) | Medium | Binary Search | Review |
| 1482 | [Minimum Number of Days to Make m Bouquets](../Binary_Search/1482.Minimum_Number_of_Days_to_Make_m_Bouquets.md) | Medium | Binary Search | Review |
| 1679 | [Max Number of K-Sum Pairs](../Two_Pointers/1679.Max_Number_of_K-Sum_Pairs.md) | Medium | Two Pointers | Review |
| 2542 | [Maximum Subsequence Score](../Top_K_Elements/2542.Maximum_Subsequence_Score.md) | Medium | Top K Elements | Review |
| 44 | [Wildcard Matching](../DP/44.Wildcard_Matching.md) | Hard | DP | Review |
| 68 | [Text Justification](../Matrix_and_Simulation/68.Text_Justification.md) | Hard | Matrix and Simulation | Review |
| 410 | [Split Array Largest Sum](../Binary_Search/410.Split_Array_Largest_Sum.md) | Hard | Binary Search | Review |
| 968 | [Binary Tree Cameras](../DP_Advanced/968.Binary_Tree_Cameras.md) | Hard | DP Advanced | Review |

<!-- /generated:ladder -->
