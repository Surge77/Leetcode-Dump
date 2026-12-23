---
difficulty: Easy
tags: [greedy, sorting]
---

# GFG 9. Fractional Knapsack

**Link:** [GeeksforGeeks: Fractional Knapsack](https://www.geeksforgeeks.org/problems/fractional-knapsack-1587115620/1)
**Sheets:** Striver A2Z, Apna College 375, Love Babbar 450, AlgoPrep 151

## Problem Statement

Item `i` weighs `wt[i]` and is worth `val[i]`; the bag holds at most `capacity` weight. Unlike 0/1 knapsack, an item may be cut: taking a fraction `f` of it adds `f · wt[i]` weight and `f · val[i]` value. Return the largest total value the bag can hold, as a float rounded to 6 decimal places.

* **Example:** `val = [60, 100, 120], wt = [10, 20, 30], capacity = 50` → `240.0` (items 1 and 2 whole, two thirds of item 3)
* **Constraints:** `n ≤ 10^5`, `1 ≤ val[i], wt[i] ≤ 10^4`, `1 ≤ capacity ≤ 10^9`. GFG expects `O(n log n)` time and `O(n)` space.
* **Signature:** `fractionalKnapsack(self, val, wt, capacity)`, GFG's current Python name and argument order.

## Recognition Signal

> [!TIP]
> "Knapsack, but items can be split" → value per unit of weight is all that matters: sort by it, take the best first, and split only the last item.

## Approach Ladder

| Step | Idea | Time | Space |
|---|---|---|---|
| Brute force | For every subset of whole items that fits, try each remaining item as the single split item, and keep the best value. | O(n · 2ⁿ) | O(1) |
| Optimal | Sort by `val / wt`, descending; take whole items while they fit, then the fitting fraction of the next one. | O(n log n) | O(n) |

## Why It Works

Per unit of weight, item `i` is worth `val[i] / wt[i]`. If the bag holds some weight of a lower-ratio item while a higher-ratio item is not fully in, swapping that weight over never loses value. So an optimal bag fills items in ratio order, whole except possibly the last one it reaches; and once the bag is full, nothing more can be added.

## Code Snippet (Brute Force)

```python
from fractions import Fraction
from typing import List


class Solution:
    def fractionalKnapsack(self, val: List[int], wt: List[int], capacity: int) -> float:
        n, best = len(val), Fraction(0)
        for mask in range(1 << n):
            weight = sum(wt[i] for i in range(n) if mask >> i & 1)
            if weight > capacity:
                continue
            value = Fraction(sum(val[i] for i in range(n) if mask >> i & 1))
            best = max(best, value)
            for j in range(n):  # an optimal bag splits at most one item
                if not mask >> j & 1:
                    part = min(Fraction(1), Fraction(capacity - weight, wt[j]))
                    best = max(best, value + val[j] * part)
        return round(float(best), 6)
```

## Code Snippet (Optimized)

```python
from typing import List


class Solution:
    def fractionalKnapsack(self, val: List[int], wt: List[int], capacity: int) -> float:
        total, room = 0.0, capacity
        for i in sorted(range(len(val)), key=lambda i: val[i] / wt[i], reverse=True):
            if room == 0:
                break
            take = min(wt[i], room)  # the whole item, or what still fits
            total += val[i] * take / wt[i]
            room -= take
        return round(total, 6)
```

## Code, line by line

**In words:** Parts of an item are allowed, so what counts is the value for each unit of weight. Sort the items by this ratio, with the best one first, and fill the bag in this order. Take each item completely as long as there is room for it. When an item no longer fits, take only the part that does, and then the bag is full. No other choice can be better, because any other item would bring less for the same weight. The time is O(n log n) for the sorting.

No pattern template fits this solution, so every key line is explained.

**Optimized solution**

| Line | Why it is written this way |
|---|---|
| `total, room = 0.0, capacity` | `total` is a float because a part of an item is allowed. `room` is the weight that still fits in the bag. |
| `for i in sorted(range(len(val)), key=lambda i: val[i] / wt[i], reverse=True):` | The best value per unit of weight goes first. Sorting indexes keeps `val` and `wt` paired. The ratio is the key, not the raw value, because weight is what the bag is short of. |
| `if room == 0:` | The bag is full, so later items add nothing. This also avoids taking 0 weight from every remaining item. |
| `break` | No more weight can be added. |
| `take = min(wt[i], room)` | The whole item, or just the part that fits. At most one item is ever split, the first one that does not fit whole, and `min` handles both cases with no `if`. |
| `total += val[i] * take / wt[i]` | The share `take / wt[i]` of the item's value. When the whole item is taken this is exactly `val[i]`. |
| `room -= take` | Use up that weight. It reaches 0 right after a split item, which stops the loop at the next check. |
| `return round(total, 6)` | The problem wants six decimals. Rounding only once at the end keeps rounding error from piling up. |

**Brute force**

| Line | Why it is written this way |
|---|---|
| `if weight > capacity:` | Whole items that do not fit cannot be the base of a bag. Only subsets that fit are tried. |
| `for j in range(n):` | An optimal bag splits at most one item, so try each item outside the subset as the split one. |
| `part = min(Fraction(1), Fraction(capacity - weight, wt[j]))` | The share of item `j` that fits in the leftover room, at most 1 (the whole item). `Fraction` keeps the comparison exact, with no float error. |

## Dry Run

`val = [60, 100, 120]`, `wt = [10, 20, 30]`, `capacity = 50`; ratios `6, 5, 4`:

| item (w, v) | ratio | room before | take | value added | total |
|---|---|---|---|---|---|
| (10, 60) | 6 | 50 | 10 (whole) | 60 | 60 |
| (20, 100) | 5 | 40 | 20 (whole) | 100 | 160 |
| (30, 120) | 4 | 20 | 20 of 30 | 80 | 240 |

## Bugs to Watch

> [!WARNING]
> * Sort by `val / wt`. Sorting by value (or weight) alone fails on the fourth test: the heavy item has the higher value but the lower ratio.
> * Use true division: `val[i] * take // wt[i]` truncates the fraction.
> * Stop when the room reaches `0`; and take `min(wt[i], room)` so a capacity above the total weight does not overshoot.
> * GFG's second example prints `166.670000` for `500 · 10 / 30`, which is two-decimal rounding, although the statement says six places. The note follows the statement (`166.666667`). If the judge rejects that case, switch to `round(total, 2)`.
> * Float ratios are safe here: two different ratios `a / b` and `c / d` with weights up to `10^4` differ by at least `10^-8`, far above float error.

## Test Cases

* Example: `val = [60, 100, 120]`, `wt = [10, 20, 30]`, `capacity = 50` → `240.0`
* One item, partly: `val = [500]`, `wt = [30]`, `capacity = 10` → `166.666667`
* Capacity above the total weight: `val = [10, 20]`, `wt = [1, 2]`, `capacity = 100` → `30.0`
* Ratio, not value, decides: `val = [15, 2]`, `wt = [10, 1]`, `capacity = 1` → `2.0`
* Exact fit: `val = [5, 7]`, `wt = [2, 3]`, `capacity = 5` → `12.0`
* One whole item, then half of another: `val = [4, 9]`, `wt = [4, 3]`, `capacity = 5` → `11.0`
* Equal ratios: `val = [2, 4, 6]`, `wt = [1, 2, 3]`, `capacity = 4` → `8.0`

## Clarifying Questions

* Capacity larger than the total weight? → Take everything; the answer is `sum(val)`.
* Can an item be taken more than once? → No, at most once (as a whole or a fraction).
* Zero weights? → Not in the constraints (`wt ≥ 1`), so dividing by weight is safe.
* How is the answer printed? → GFG formats it with six decimals; the code returns `round(total, 6)`.

## Follow-ups & Variations

* No splitting allowed? → That is 0/1 knapsack, and the greedy fails: [DP 19. 0/1 Knapsack](../DP_Classics/DP19.Zero_One_Knapsack.md).
* Which fractions? → Record `take / wt[i]` for each item as you go.
* Only the best item set, `n` huge? → A weighted-median selection (quickselect on the ratio) does it in `O(n)`.
* Equal ratios? → Any order gives the same value.

## Related

* [DP 19. 0/1 Knapsack](../DP_Classics/DP19.Zero_One_Knapsack.md): the version without fractions, where greedy by ratio fails
* [GFG 8. Job Sequencing Problem](GFG08.Job_Sequencing_Problem.md): greedy by a sorted key, with a slot structure
* [1011. Capacity To Ship Packages Within D Days](../Binary_Search/1011.Capacity_To_Ship_Packages_Within_D_Days.md): another "fill capacity" problem, solved by binary search on the answer
* [452. Minimum Number of Arrows to Burst Balloons](../Intervals/452.Minimum_Number_of_Arrows_to_Burst_Balloons.md): a greedy whose correctness is also an exchange argument
