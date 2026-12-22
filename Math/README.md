# Math, Number Theory, Geometry & Games

Number theory (gcd, sieve, modular inverse), combinatorics (nCr mod p), geometry, and game theory (Grundy numbers). Cue: answers "modulo 10⁹ + 7", divisibility, primes, "both players play optimally".

## Recognise it

* "Return the answer modulo 10⁹ + 7": counting with modular arithmetic, nCr, fast power.
* Primes, divisors, gcd/lcm, "count numbers divisible by a or b" (inclusion–exclusion).
* Points, lines, rectangles, angles: geometry. "Both players play optimally": game theory (Grundy numbers, or DP on the state).

## Core idea

Keep numbers small with mod after every multiplication. Divide with a **modular inverse**: `pow(a, MOD - 2, MOD)` when MOD is prime. Sieve primes once up to the bound. For games, a position is losing if every move leads to a winning position.

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. Primes: a sieve that records the smallest prime factor (Count Primes, Distinct Prime Factors)

```python
from math import isqrt


def smallest_prime_factors(n):  # spf[x] is the smallest prime that divides x, for 2 <= x <= n
    spf = list(range(n + 1))  # (1)
    for p in range(2, isqrt(n) + 1):  # (2)
        if spf[p] == p:  # (3)
            for multiple in range(p * p, n + 1, p):  # (4)
                if spf[multiple] == multiple:  # (5)
                    spf[multiple] = p
    return spf


def factorize(x, spf):  # {prime: exponent}
    factors = {}
    while x > 1:  # (6)
        p = spf[x]  # (7)
        factors[p] = factors.get(p, 0) + 1  # (8)
        x //= p  # (9)
    return factors


spf = smallest_prime_factors(100)
assert [x for x in range(2, 30) if spf[x] == x] == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
assert factorize(84, spf) == {2: 2, 3: 1, 7: 1} and factorize(97, spf) == {97: 1} and factorize(1, spf) == {}
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Every number starts as its own smallest factor | `spf[x] == x` will end up meaning "x is prime"; everything else gets overwritten with a smaller prime. |
| 2 | Only `p` up to the square root of `n` | A composite number up to `n` has a prime factor of at most `isqrt(n)`, so larger `p` would find nothing new. |
| 3 | `p` is still its own smallest factor: it is prime | No smaller prime divides it, or an earlier pass would have changed it. Composites are skipped, which is what keeps the sieve fast. |
| 4 | Start the multiples at `p * p` | A smaller multiple `p * k` has a factor below `p` (the factor of `k`) and was handled in that factor's pass. |
| 5 | Only claim a number nobody claimed before | The first prime to reach a number is its smallest one; later primes must not overwrite it. |
| 6 | Divide until nothing is left | `x == 1` means every prime factor has been collected. |
| 7 | The smallest prime that divides `x` | One list lookup, no trial division. |
| 8 | Count one more copy of it | The exponent of `p` in `x`. |
| 9 | Remove that prime from `x` | `spf[x // p]` is then known too, so the loop runs at most about `log2(x)` times. |

### Trace: the sieve for `n = 30`, then `factorize(84, spf)`

| p | `spf[p] == p`? | multiples from `p * p` | newly claimed |
|---|---|---|---|
| 2 | yes | 4, 6, 8, ... , 30 | all 14 even numbers from 4 |
| 3 | yes | 9, 12, 15, ... , 30 | 9, 15, 21, 27 (the others already belong to 2) |
| 4 | no, `spf[4] == 2` | skipped | |
| 5 | yes | 25, 30 | 25 (30 already belongs to 2) |

Primes up to 30 are the `x` with `spf[x] == x`: 2, 3, 5, 7, 11, 13, 17, 19, 23, 29. Factorising 84 divides by `spf` each time: 84 by 2 gives 42, by 2 gives 21, by 3 gives 7, by 7 gives 1, so **{2: 2, 3: 1, 7: 1}**.

### B. Counting modulo a prime: fast power and nCr (Count Good Numbers, Number of Ways to Reach a Position)

```python
MOD = 10**9 + 7


def count_good_numbers(n):  # even positions take one of 5 digits, odd positions one of 4
    evens, odds = (n + 1) // 2, n // 2  # (1)
    return pow(5, evens, MOD) * pow(4, odds, MOD) % MOD  # (2)


def ncr(n, r):  # ways to choose r items out of n, modulo MOD
    if r < 0 or r > n:  # (3)
        return 0
    fact = [1] * (n + 1)  # (4)
    for i in range(1, n + 1):
        fact[i] = fact[i - 1] * i % MOD  # (5)
    return fact[n] * pow(fact[r] * fact[n - r], MOD - 2, MOD) % MOD  # (6)


assert count_good_numbers(1) == 5 and count_good_numbers(4) == 400 and count_good_numbers(50) == 564908303
assert ncr(5, 2) == 10 and ncr(1000, 500) == 159835829 and ncr(3, 5) == 0
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Count the even and the odd positions | Every position is chosen independently, so the answer is one product with a power for each kind. |
| 2 | Fast power, with the mod taken inside | Three-argument `pow` squares its way up in O(log exponent) steps, so an exponent near 10^15 is fine. The `% MOD` after the multiplication keeps the product small. |
| 3 | Impossible choices count as 0 | It also keeps line 6 from indexing outside `fact`. |
| 4 | A table of factorials | `n!`, `r!` and `(n - r)!` are all in it. |
| 5 | Each factorial from the previous one, mod `MOD` | Reduce at every step; the true values are astronomically large. |
| 6 | `n! / (r! * (n - r)!)`, with the division turned into a multiplication | There is no division modulo a number; the inverse of `x` is `pow(x, MOD - 2, MOD)` (Fermat's little theorem), valid because `MOD` is prime and `x` is not a multiple of it. |

### Trace: `ncr(5, 2)`

| step | value |
|---|---|
| `fact` | [1, 1, 2, 6, 24, 120] |
| `fact[2] * fact[3]` | 2 * 6 = 12 |
| `pow(12, MOD - 2, MOD)` | the number `inv` with `12 * inv` equal to 1 modulo `MOD` |
| `fact[5] * inv % MOD` | 120 / 12 = **10** |

For `count_good_numbers(4)`: `evens = 2`, `odds = 2`, so 5 squared times 4 squared is 25 * 16 = **400**.

### C. Games: my best margin is what I take minus the opponent's best margin (Stone Game III)

```python
def stone_game_iii(values):  # a player takes 1 to 3 piles from the front; best (first - second) score
    n = len(values)
    best = [0] * (n + 1)  # (1)
    for i in range(n - 1, -1, -1):  # (2)
        taken, best[i] = 0, float("-inf")  # (3)
        for k in range(1, min(3, n - i) + 1):  # (4)
            taken += values[i + k - 1]  # (5)
            best[i] = max(best[i], taken - best[i + k])  # (6)
    return best[0]  # (7)


assert stone_game_iii([1, 2, 3, 7]) == -1 and stone_game_iii([1, 2, 3, 6]) == 0
assert stone_game_iii([1, 2, 3, -9]) == 15 and stone_game_iii([]) == 0
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `best[i]`: the most the player to move can lead by, when the piles from `i` on remain | Both players play perfectly, so one number per position summarises the whole future. `best[n] = 0`: with no piles left nobody gains anything. |
| 2 | From the last pile back to the first | `best[i]` depends only on later positions, which are already filled in. |
| 3 | Reset the running total and the best option | `taken` adds up the piles grabbed so far; the best starts at minus infinity so that every option beats it. |
| 4 | Try taking 1, 2 or 3 piles | `min(3, n - i)` stops at the end of the row. |
| 5 | Add the k-th pile to what was taken | |
| 6 | My lead is what I took minus the opponent's lead from where I stop | After I stop, the opponent is the player to move at `i + k` and leads by `best[i + k]`; subtracting turns their lead into my loss. No separate case for who wins. |
| 7 | The first player's lead | Positive: the first player wins; zero: a tie; negative: the second player wins. |

### Trace: `values = [1, 2, 3, 7]`

| i | k = 1 | k = 2 | k = 3 | `best[i]` |
|---|---|---|---|---|
| 3 | 7 - 0 = 7 | | | 7 |
| 2 | 3 - 7 = -4 | 10 - 0 = 10 | | 10 |
| 1 | 2 - 10 = -8 | 5 - 7 = -2 | 12 - 0 = 12 | 12 |
| 0 | 1 - 12 = -11 | 3 - 10 = -7 | 6 - 7 = -1 | **-1** |

The second player wins by 1, so Bob wins.

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| Yes or no per number, or the full factorisation | A: lines 1-5, 6-9 | Count Primes only needs yes or no, so a `bytearray` and `sieve[p * p::p] = bytes(len(range(p * p, n, p)))` is enough; Distinct Prime Factors and Count the Number of Ideal Arrays need the exponents too |
| One huge value instead of many small ones | A: line 2 | no sieve: trial division with `while p * p <= x` (Count Ways to Make Array With Product, Split the Array to Make Coprime Products) |
| What multiplies | B: lines 1-2 | independent choices (Count Good Numbers); `ans * i * (2 * i - 1)` (Pickup and Delivery); stars and bars `comb(n + e - 1, e)` per prime exponent (Ideal Arrays) |
| Which choose | B: line 6 | which of the `k` steps go right (Number of Ways to Reach a Position); the sizes of two subtrees (Reorder Array to Get Same BST) |
| Many queries, or small `n` | B: lines 4-6 | build `fact` once and reuse it; Pascal's triangle `comb[a][b] = comb[a - 1][b - 1] + comb[a - 1][b]` needs no inverse |
| The exponent is a list of digits | B: line 2 | write `mod_pow` by hand (square and multiply), then `result = mod_pow(result, 10) * mod_pow(a, d)` (Super Pow) |
| The state of the game | C: lines 1, 6 | a position (Stone Game III); an interval (Predict the Winner: `dp[r] = max(nums[l] - dp[r], nums[r] - dp[r - 1])`); `(i, M)` with a memo (Stone Game II); who wins, as a boolean table (Stone Game IV: `win[i + s] = True`); a closed form (Nim Game: `n % 4 != 0`) |
| Number tricks without a template | | `math.gcd` (Greatest Common Divisor of Strings, Check If It Is a Good Array, Max Points on a Line: divide `(dx, dy)` by it); `x, d = divmod(x, 10)` (Happy Number); carries from the right end (Plus One, Multiply Strings); `n //= 5` summed (Factorial Trailing Zeroes) |

## Pitfalls

* Overflow in Java/C++: cast to `long` before multiplying two values below MOD.
* Subtraction under mod: `(a - b) % MOD` is fine in Python, but needs `+ MOD` in Java.
* Floating-point geometry: compare with a tolerance, or keep everything in integers (cross products).

<!-- generated:ladder -->

### Problems, easiest first (28: 6 easy, 12 medium, 10 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 66 | [Plus One](66.Plus_One.md) | Easy | math, arrays | N150 TI150 | Review |
| 202 | [Happy Number](202.Happy_Number.md) | Easy | math, fast-slow-pointers | N150 TI150 | Review |
| 292 | [Nim Game](292.Nim_Game.md) | Easy | game-theory |  | Review |
| 509 | [Fibonacci Number](509.Fibonacci_Number.md) | Easy | dp-1d, math | A2Z | Review |
| 836 | [Rectangle Overlap](836.Rectangle_Overlap.md) | Easy | geometry, intervals |  | Review |
| 1071 | [Greatest Common Divisor of Strings](1071.Greatest_Common_Divisor_of_Strings.md) | Easy | strings, number-theory, math | LC75 | Review |
| 43 | [Multiply Strings](43.Multiply_Strings.md) | Medium | math, strings | N150 | Review |
| 96 | [Unique Binary Search Trees](96.Unique_Binary_Search_Trees.md) | Medium | combinatorics, dp-1d, math |  | Review |
| 172 | [Factorial Trailing Zeroes](172.Factorial_Trailing_Zeroes.md) | Medium | number-theory, math | TI150 | Review |
| 204 | [Count Primes](204.Count_Primes.md) | Medium | number-theory, math |  | Review |
| 372 | [Super Pow](372.Super_Pow.md) | Medium | modular-arithmetic, math |  | Review |
| 486 | [Predict the Winner](486.Predict_the_Winner.md) | Medium | game-theory, dp-interval |  | Review |
| 877 | [Stone Game](877.Stone_Game.md) | Medium | game-theory, dp-interval |  | Review |
| 1140 | [Stone Game II](1140.Stone_Game_II.md) | Medium | game-theory, memoization |  | Review |
| 1922 | [Count Good Numbers](1922.Count_Good_Numbers.md) | Medium | combinatorics, modular-arithmetic, math | A2Z | Review |
| 2013 | [Detect Squares](2013.Detect_Squares.md) | Medium | hashing, counting, design, geometry | N150 | Review |
| 2400 | [Number of Ways to Reach a Position After Exactly k Steps](2400.Number_of_Ways_to_Reach_a_Position_After_Exactly_k_Steps.md) | Medium | combinatorics, modular-arithmetic, math |  | Review |
| 2521 | [Distinct Prime Factors of Product of Array](2521.Distinct_Prime_Factors_of_Product_of_Array.md) | Medium | number-theory, hashing, math |  | Review |
| 60 | [Permutation Sequence](60.Permutation_Sequence.md) | Hard | combinatorics, math |  | Review |
| 149 | [Max Points on a Line](149.Max_Points_on_a_Line.md) | Hard | geometry, hashing, math | TI150 | Review |
| 1250 | [Check If It Is a Good Array](1250.Check_If_It_Is_a_Good_Array.md) | Hard | number-theory |  | Review |
| 1359 | [Count All Valid Pickup and Delivery Options](1359.Count_All_Valid_Pickup_and_Delivery_Options.md) | Hard | combinatorics, modular-arithmetic, math |  | Review |
| 1406 | [Stone Game III](1406.Stone_Game_III.md) | Hard | game-theory, dp-1d |  | Review |
| 1510 | [Stone Game IV](1510.Stone_Game_IV.md) | Hard | game-theory, dp-1d |  | Review |
| 1569 | [Number of Ways to Reorder Array to Get Same BST](1569.Number_of_Ways_to_Reorder_Array_to_Get_Same_BST.md) | Hard | combinatorics, dp-tree, modular-arithmetic, bst |  | Review |
| 1735 | [Count Ways to Make Array With Product](1735.Count_Ways_to_Make_Array_With_Product.md) | Hard | combinatorics, number-theory, modular-arithmetic |  | Review |
| 2338 | [Count the Number of Ideal Arrays](2338.Count_the_Number_of_Ideal_Arrays.md) | Hard | combinatorics, number-theory, modular-arithmetic |  | Review |
| 2584 | [Split the Array to Make Coprime Products](2584.Split_the_Array_to_Make_Coprime_Products.md) | Hard | number-theory, hashing |  | Review |

### Same pattern, filed elsewhere (39)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 9 | [Palindrome Number](../Two_Pointers/9.Palindrome_Number.md) | Easy | Two Pointers | Re-check |
| 67 | [Add Binary](../Bit_Manipulation/67.Add_Binary.md) | Easy | Bit Manipulation | Review |
| 69 | [Sqrt(x)](../Binary_Search/69.Sqrtx.md) | Easy | Binary Search | Re-check |
| 118 | [Pascal's Triangle](../DP/118.Pascals_Triangle.md) | Easy | DP | Re-check |
| 231 | [Power of Two](../Bit_Manipulation/231.Power_of_Two.md) | Easy | Bit Manipulation | Review |
| 268 | [Missing Number](../Bit_Manipulation/268.Missing_Number.md) | Easy | Bit Manipulation | Re-check |
| 1399 | [Count Largest Group](../Arrays_and_Hashing/1399.Count_Largest_Group.md) | Easy | Arrays and Hashing | Re-check |
| 1920 | [Build Array from Permutation](../Greedy/1920.Build_Array_from_Permutation.md) | Easy | Greedy | Re-check |
| 2176 | [Count Equal and Divisible Pairs in an Array](../Arrays_and_Hashing/2176.Count_Equal_and_Divisible_Pairs_in_an_Array.md) | Easy | Arrays and Hashing | Re-check |
| 2894 | [Divisible and Non-divisible Sums Difference](../Prefix_Sum/2894.Divisible_and_Non-divisible_Sums_Difference.md) | Easy | Prefix Sum | Re-check |
| 3392 | [Count Subarrays of Length Three With a Condition](../Sliding_Window/3392.Count_Subarrays_of_Length_Three_With_a_Condition.md) | Easy | Sliding Window | Re-check |
| 2 | [Add Two Numbers](../Linked_List/2.Add_Two_Numbers.md) | Medium | Linked List | Review |
| 7 | [Reverse Integer](../Bit_Manipulation/7.Reverse_Integer.md) | Medium | Bit Manipulation | Review |
| 29 | [Divide Two Integers](../Bit_Manipulation/29.Divide_Two_Integers.md) | Medium | Bit Manipulation | Review |
| 50 | [Pow(x, n)](../Divide_and_Conquer/50.Powx_n.md) | Medium | Divide and Conquer | Re-check |
| 62 | [Unique Paths](../DP_Grid_and_Strings/62.Unique_Paths.md) | Medium | DP Grid and Strings | Review |
| 77 | [Combinations](../Backtracking/77.Combinations.md) | Medium | Backtracking | Re-check |
| 150 | [Evaluate Reverse Polish Notation](../Stack/150.Evaluate_Reverse_Polish_Notation.md) | Medium | Stack | Re-check |
| 227 | [Basic Calculator II](../Stack/227.Basic_Calculator_II.md) | Medium | Stack | Re-check |
| 368 | [Largest Divisible Subset](../DP/368.Largest_Divisible_Subset.md) | Medium | DP | Review |
| 375 | [Guess Number Higher or Lower II](../DP_Advanced/375.Guess_Number_Higher_or_Lower_II.md) | Medium | DP Advanced | Review |
| 445 | [Add Two Numbers II](../Linked_List/445.Add_Two_Numbers_II.md) | Medium | Linked List | Review |
| 523 | [Continuous Subarray Sum](../Prefix_Sum/523.Continuous_Subarray_Sum.md) | Medium | Prefix Sum | Review |
| 907 | [Sum of Subarray Minimums](../Stack/907.Sum_of_Subarray_Minimums.md) | Medium | Stack | Review |
| 935 | [Knight Dialer](../DP_Advanced/935.Knight_Dialer.md) | Medium | DP Advanced | Review |
| 974 | [Subarray Sums Divisible by K](../Prefix_Sum/974.Subarray_Sums_Divisible_by_K.md) | Medium | Prefix Sum | Review |
| 1155 | [Number of Dice Rolls With Target Sum](../DP_Knapsack/1155.Number_of_Dice_Rolls_With_Target_Sum.md) | Medium | DP Knapsack | Review |
| 1201 | [Ugly Number III](../Binary_Search/1201.Ugly_Number_III.md) | Medium | Binary Search | Review |
| 1884 | [Egg Drop With 2 Eggs and N Floors](../DP/1884.Egg_Drop_With_2_Eggs_and_N_Floors.md) | Medium | DP | Review |
| 2918 | [Minimum Equal Sum of Two Arrays After Replacing Zeros](../Greedy/2918.Minimum_Equal_Sum_of_Two_Arrays_After_Replacing_Zeros.md) | Medium | Greedy | Re-check |
| 224 | [Basic Calculator](../Stack/224.Basic_Calculator.md) | Hard | Stack | Review |
| 233 | [Number of Digit One](../DP_Advanced/233.Number_of_Digit_One.md) | Hard | DP Advanced | Review |
| 282 | [Expression Add Operators](../Backtracking/282.Expression_Add_Operators.md) | Hard | Backtracking | Review |
| 878 | [Nth Magical Number](../Binary_Search/878.Nth_Magical_Number.md) | Hard | Binary Search | Review |
| 887 | [Super Egg Drop](../DP/887.Super_Egg_Drop.md) | Hard | DP | Review |
| 902 | [Numbers At Most N Given Digit Set](../DP_Advanced/902.Numbers_At_Most_N_Given_Digit_Set.md) | Hard | DP Advanced | Review |
| 1012 | [Numbers With Repeated Digits](../DP_Advanced/1012.Numbers_With_Repeated_Digits.md) | Hard | DP Advanced | Review |
| 1220 | [Count Vowels Permutation](../DP_Advanced/1220.Count_Vowels_Permutation.md) | Hard | DP Advanced | Review |
| 2376 | [Count Special Integers](../DP_Advanced/2376.Count_Special_Integers.md) | Hard | DP Advanced | Review |

<!-- /generated:ladder -->
