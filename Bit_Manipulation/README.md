# Bit Manipulation

Work on the bits directly: XOR cancels pairs, `x & (x - 1)` drops the lowest set bit, masks enumerate subsets. Cue: "single number", powers of two, counting bits, no extra space.

## Recognise it

* "Every element appears twice except one", "missing number", "count set bits", "power of two / four".
* Enumerate all subsets of a small set (n ≤ 20) as integers.
* O(1) extra space demanded on a problem that "obviously" needs a set.

## Core idea

XOR cancels pairs (`x ^ x = 0`, `x ^ 0 = x`). `x & (x - 1)` clears the lowest set bit; `x & -x` isolates it. A mask `m` represents a subset: bit i is set when element i is in it.

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. XOR cancels pairs (Single Number, Missing Number, Single Number III)

```python
def single_number(nums):  # every value appears twice except one
    out = 0  # (1)
    for x in nums:
        out ^= x  # (2)
    return out


def missing_number(nums):  # nums holds 0..n with one value missing
    out = len(nums)  # (3)
    for i, x in enumerate(nums):
        out ^= i ^ x  # (4)
    return out


def two_singles(nums):  # two values appear once, every other value twice
    diff = 0
    for x in nums:
        diff ^= x  # (5)
    low = diff & -diff  # (6)
    a = 0
    for x in nums:
        if x & low:  # (7)
            a ^= x
    return [a, diff ^ a]  # (8)


assert single_number([4, 1, 2, 1, 2]) == 4 and single_number([7]) == 7
assert missing_number([3, 0, 1]) == 2 and missing_number([0]) == 1 and missing_number([1]) == 0
assert sorted(two_singles([1, 2, 1, 3, 2, 5])) == [3, 5]
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Start at 0 | `0 ^ x == x`, so 0 is the neutral start: it changes nothing. |
| 2 | Fold every value in with XOR | `x ^ x == 0`, and XOR does not care about order, so each pair cancels wherever it sits. A set or a counter would also work but needs O(n) memory. |
| 3 | Start at `n`, the one value no index will supply | The values are `0..n` but the indices are only `0..n - 1`. Folding in `n` first makes the two groups line up. |
| 4 | Fold in each index and each value | Every number that is present shows up once as an index and once as a value and cancels. Only the missing number is left. Unlike `n * (n + 1) // 2 - sum(nums)`, it cannot overflow in a fixed-width language. |
| 5 | XOR everything: pairs cancel, `a ^ b` is left | The two singles are different, so `diff` is not 0 and has at least one set bit. |
| 6 | Isolate the lowest set bit of `diff` | `-diff` keeps the lowest set bit and the zeros below it and flips every bit above, so the AND leaves only that one bit. `a` and `b` differ at this bit. |
| 7 | Split the numbers by that bit | `a` and `b` land in different groups; each pair stays together because equal values share every bit. XOR of one group is `a` alone. |
| 8 | The other single is `diff ^ a` | `(a ^ b) ^ a == b`. |

### Trace: `single_number([4, 1, 2, 1, 2])`

| x | `out` before (binary) | `x` (binary) | `out` after (binary) |
|---|---|---|---|
| 4 | 000 | 100 | 100 |
| 1 | 100 | 001 | 101 |
| 2 | 101 | 010 | 111 |
| 1 | 111 | 001 | 110 |
| 2 | 110 | 010 | 100 |

The two 1s and the two 2s cancel; **4** is left.

### B. Clear the lowest set bit (Number of 1 Bits, Power of Two, Minimum Bit Flips)

```python
def count_bits(x):
    count = 0
    while x:  # (1)
        x &= x - 1  # (2)
        count += 1  # (3)
    return count


def is_power_of_two(n):
    return n > 0 and (n & (n - 1)) == 0  # (4)


def min_bit_flips(start, goal):
    return count_bits(start ^ goal)  # (5)


assert count_bits(0b101100) == 3 and count_bits(0) == 0 and count_bits(2**31 - 1) == 31
assert is_power_of_two(1) and is_power_of_two(64) and not is_power_of_two(0) and not is_power_of_two(12)
assert min_bit_flips(10, 7) == 3 and min_bit_flips(3, 4) == 3 and min_bit_flips(5, 5) == 0
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Loop while any bit is set | The loop runs once per **set** bit, not once per bit position: `1 << 30` takes one round, not 31. |
| 2 | Drop the lowest set bit | Subtracting 1 turns the lowest set bit into 0 and every 0 below it into 1; AND with the original clears exactly that one bit and keeps the rest. `0b1100 - 1 = 0b1011`, and `0b1100 & 0b1011 = 0b1000`. |
| 3 | Count it | One round, one bit. |
| 4 | Exactly one set bit means clearing it leaves 0 | `n > 0` is needed: 0 has no set bit, so `0 & (0 - 1)` is 0 and would pass the AND test. |
| 5 | Count the positions where the two numbers differ | XOR is 1 exactly where the bits differ, so the count of set bits of the XOR is the number of flips. |

### Trace: `count_bits(0b101100)`

| round | `x` before | `x - 1` | `x & (x - 1)` | count |
|---|---|---|---|---|
| 1 | 101100 | 101011 | 101000 | 1 |
| 2 | 101000 | 100111 | 100000 | 2 |
| 3 | 100000 | 011111 | 000000 | 3 |

`x` is 0, so the loop ends with **3**.

### C. Add with a carry loop and a 32-bit mask (Sum of Two Integers)

```python
def get_sum(a, b):  # a + b without using +
    mask, max_int = 0xFFFFFFFF, 0x7FFFFFFF  # (1)
    while b:  # (2)
        carry = (a & b) << 1  # (3)
        a = (a ^ b) & mask  # (4)
        b = carry & mask  # (5)
    return a if a <= max_int else ~(a ^ mask)  # (6)


assert get_sum(5, 3) == 8 and get_sum(1, 2) == 3 and get_sum(0, 0) == 0
assert get_sum(-2, 3) == 1 and get_sum(2, -3) == -1 and get_sum(-5, -7) == -12
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | A 32-bit mask, and the largest positive 32-bit value | Python integers never overflow: a negative number behaves like an endless run of 1s on the left, so without the mask the carry never dies out and the loop never ends. |
| 2 | Repeat until there is no carry left | Each round pushes the carry at least one position to the left, so at most 32 rounds. |
| 3 | Carry: the columns where both bits are 1, moved one place left | `1 + 1` is `10` in binary: the 1 moves up a column. |
| 4 | Sum of every column ignoring carries: XOR | `0 + 0`, `0 + 1`, `1 + 0` give 0, 1, 1: exactly XOR. |
| 5 | The carry is the next number to add | Masked for the same reason as line 4: a carry shifted past bit 31 has to be thrown away. |
| 6 | Turn the 32-bit pattern back into a Python integer | If bit 31 is set, the value is negative. `a ^ mask` flips the low 32 bits, then `~` flips everything above them, which gives `a - 2**32`. |

### Trace: `get_sum(5, 3)`

| round | `a` | `b` | carry = `(a & b) << 1` | `a ^ b` |
|---|---|---|---|---|
| 1 | 0101 | 0011 | 0010 | 0110 |
| 2 | 0110 | 0010 | 0100 | 0100 |
| 3 | 0100 | 0100 | 1000 | 0000 |
| 4 | 0000 | 1000 | 0000 | 1000 |

After round 4 `b` is 0 and `a` is 1000, which is **8**.

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| What is folded with XOR | A: lines 2, 4 | the values (Single Number); the values and the indices (Missing Number); two counters `ones` and `twos` when everything else appears three times (Single Number II) |
| Splitting two unknowns | A: lines 6-8 | the lowest set bit of `a ^ b` tells the two groups apart (Single Number III) |
| What is counted after a bit trick | B: lines 2, 5 | set bits (Number of 1 Bits); set bits of `start ^ goal` (Minimum Bit Flips); of `(a \| b) ^ c` plus `a & b & diff` (Minimum Flips to Make a OR b Equal to c) |
| Building a table of counts | | Counting Bits: `dp[i] = dp[i >> 1] + (i & 1)` reuses the answer for `i` with its last bit dropped |
| Fixed width | C: lines 1, 4-6 | the same mask for Reverse Bits; Divide Two Integers tries shifts 31 down to 0 and sets quotient bits with `\|= 1 << shift`; Bitwise AND of Numbers Range shifts both ends right until they match, then shifts back |
| Subsets as integers | | `for mask in range(1 << n)` and test `mask >> i & 1`; no note in this folder needs it yet |

## Pitfalls

* Operator precedence differs by language: Python reads `x & 1 == 0` as `(x & 1) == 0`, but C and Java bind `==` first (`x & (1 == 0)`). Write `(x & 1) == 0` so the code means the same everywhere.
* Python ints are unbounded: emulate 32-bit with `& 0xFFFFFFFF` and fix the sign for negatives.
* `>>` on negatives is arithmetic (keeps the sign) in both Python and Java (`>>>` is logical in Java).

<!-- generated:ladder -->

### Problems, easiest first (15: 8 easy, 7 medium, 0 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 67 | [Add Binary](67.Add_Binary.md) | Easy | bit-manipulation, strings, math | TI150 G169 | Review |
| 136 | [Single Number](136.Single_Number.md) | Easy | bit-manipulation | N150 TI150 A2Z G169 LC75 | Re-check |
| 190 | [Reverse Bits](190.Reverse_Bits.md) | Easy | bit-manipulation, divide-and-conquer | N150 TI150 G169 | Re-check |
| 191 | [Number of 1 Bits](191.Number_of_1_Bits.md) | Easy | bit-manipulation | N150 TI150 A2Z G169 | Re-check |
| 231 | [Power of Two](231.Power_of_Two.md) | Easy | bit-manipulation, math | A2Z | Review |
| 268 | [Missing Number](268.Missing_Number.md) | Easy | bit-manipulation, math | N150 A2Z G169 | Re-check |
| 338 | [Counting Bits](338.Counting_Bits.md) | Easy | bit-manipulation, dp-1d | N150 G169 LC75 | Re-check |
| 2220 | [Minimum Bit Flips to Convert Number](2220.Minimum_Bit_Flips_to_Convert_Number.md) | Easy | bit-manipulation | A2Z | Review |
| 7 | [Reverse Integer](7.Reverse_Integer.md) | Medium | bit-manipulation, math | N150 G169 | Review |
| 29 | [Divide Two Integers](29.Divide_Two_Integers.md) | Medium | bit-manipulation, math | A2Z | Review |
| 137 | [Single Number II](137.Single_Number_II.md) | Medium | bit-manipulation | TI150 | Review |
| 201 | [Bitwise AND of Numbers Range](201.Bitwise_AND_of_Numbers_Range.md) | Medium | bit-manipulation | TI150 | Review |
| 260 | [Single Number III](260.Single_Number_III.md) | Medium | bit-manipulation | A2Z | Review |
| 371 | [Sum of Two Integers](371.Sum_of_Two_Integers.md) | Medium | bit-manipulation | N150 | Re-check |
| 1318 | [Minimum Flips to Make a OR b Equal to c](1318.Minimum_Flips_to_Make_a_OR_b_Equal_to_c.md) | Medium | bit-manipulation | LC75 | Review |

### Same pattern, filed elsewhere (11)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 645 | [Set Mismatch](../Arrays_and_Hashing/645.Set_Mismatch.md) | Easy | Arrays and Hashing | Review |
| 78 | [Subsets](../Backtracking/78.Subsets.md) | Medium | Backtracking | Re-check |
| 187 | [Repeated DNA Sequences](../Strings/187.Repeated_DNA_Sequences.md) | Medium | Strings | Review |
| 289 | [Game of Life](../Matrix_and_Simulation/289.Game_of_Life.md) | Medium | Matrix and Simulation | Review |
| 416 | [Partition Equal Subset Sum](../DP_Knapsack/416.Partition_Equal_Subset_Sum.md) | Medium | DP Knapsack | Review |
| 421 | [Maximum XOR of Two Numbers in an Array](../Trie/421.Maximum_XOR_of_Two_Numbers_in_an_Array.md) | Medium | Trie | Review |
| 37 | [Sudoku Solver](../Backtracking/37.Sudoku_Solver.md) | Hard | Backtracking | Review |
| 52 | [N-Queens II](../Backtracking/52.N-Queens_II.md) | Hard | Backtracking | Review |
| 600 | [Non-negative Integers without Consecutive Ones](../DP_Advanced/600.Non-negative_Integers_without_Consecutive_Ones.md) | Hard | DP Advanced | Review |
| 1521 | [Find a Value of a Mysterious Function Closest to Target](../Range_Queries/1521.Find_a_Value_of_a_Mysterious_Function_Closest_to_Target.md) | Hard | Range Queries | Review |
| 1707 | [Maximum XOR With an Element From Array](../Trie/1707.Maximum_XOR_With_an_Element_From_Array.md) | Hard | Trie | Review |

<!-- /generated:ladder -->
