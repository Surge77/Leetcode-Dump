# DP Classics: Striver's DP Series, Lecture by Lecture

Striver's (take U forward) dynamic programming playlist, DP 1 to DP 56, mapped to the notes in this repo. Most lectures are LeetCode problems and link to their regular note in a pattern folder. The lectures that use GeeksforGeeks or Code Studio problems have their notes **in this folder**, in the same format: problem statement, recognition signal, approach ladder, dry run, a brute force and an optimized solution, both checked by `python tools/verify/verify.py DP19` (and so on) in `tools/verify/tests_dp_classics.py`.

Notes in this folder are not LeetCode problems, so the review drill (`tools/review.py`), INDEX.md and the sheets do not list them. Practise them from this page.

## How to use it with the playlist

1. Watch the lecture, then solve the problem on its judge before opening the note.
2. Read the note's Approach Ladder: Striver's order (recursion → memoization → tabulation → space optimization) is the same ladder.
3. Lectures 14-24 (subsets and knapsack) and 48-54 (partition DP) are the two blocks that matter most for the Infosys SP/DSE medium and hard slots.

## Which DP is it?

Once a problem looks like DP (choices that overlap, and greedy fails on a small example), ask what a single step of
the answer decides. That names the family and the lectures that teach it.

```mermaid
flowchart LR
    S{"What does one<br>step decide?"}
    S -->|"take or skip,<br>jump 1 or k"| A["1-D DP<br>DP 1-7"]
    S -->|"a move in a grid<br>or triangle"| B["grid DP<br>DP 8-13"]
    S -->|"pick items<br>within a limit"| K{"Can an item<br>be reused?"}
    K -->|"no"| K1["0/1 knapsack<br>DP 14-19, 21"]
    K -->|"yes"| K2["unbounded<br>knapsack<br>DP 20, 22-24"]
    S -->|"compare two<br>strings"| C["LCS family<br>DP 25-34"]
    S -->|"buy, sell<br>or hold"| D["stocks<br>DP 35-40"]
    S -->|"extend an<br>increasing<br>subsequence"| E["LIS family<br>DP 41-47"]
    S -->|"where to cut,<br>what goes last"| F["partition DP<br>DP 48-54"]
    S -->|"largest block<br>of 1s"| G["rectangles<br>DP 55-56"]
```

## The map

| Lecture | Problem | Note |
|---|---|---|
| DP 1 | Introduction (Fibonacci) | [509. Fibonacci Number](../Math/509.Fibonacci_Number.md) |
| DP 2 | Climbing Stairs | [70. Climbing Stairs](../DP/70.Climbing_Stairs.md) |
| DP 3 | Frog Jump | [DP 3. Frog Jump](DP03.Frog_Jump.md) |
| DP 4 | Frog Jump with K Distances | [DP 4. Frog Jump with K Distances](DP04.Frog_Jump_with_K_Distances.md) |
| DP 5 | Maximum Sum of Non-Adjacent Elements | [198. House Robber](../DP/198.House_Robber.md) |
| DP 6 | House Robber II | [213. House Robber II](../DP/213.House_Robber_II.md) |
| DP 7 | Ninja's Training | [DP 7. Ninja's Training](DP07.Ninjas_Training.md) |
| DP 8 | Grid Unique Paths | [62. Unique Paths](../DP_Grid_and_Strings/62.Unique_Paths.md) |
| DP 9 | Unique Paths II (with obstacles) | [63. Unique Paths II](../DP_Grid_and_Strings/63.Unique_Paths_II.md) |
| DP 10 | Minimum Path Sum in a Grid | [64. Minimum Path Sum](../DP_Grid_and_Strings/64.Minimum_Path_Sum.md) |
| DP 11 | Triangle | [120. Triangle](../DP_Grid_and_Strings/120.Triangle.md) |
| DP 12 | Minimum / Maximum Falling Path Sum | [931. Minimum Falling Path Sum](../DP/931.Minimum_Falling_Path_Sum.md) |
| DP 13 | Cherry Pickup II (3-D DP) | [1463. Cherry Pickup II](../DP_Grid_and_Strings/1463.Cherry_Pickup_II.md) |
| DP 14 | Subset Sum Equal to Target | [DP 14. Subset Sum Equal to Target](DP14.Subset_Sum_Equal_to_Target.md) |
| DP 15 | Partition Equal Subset Sum | [416. Partition Equal Subset Sum](../DP_Knapsack/416.Partition_Equal_Subset_Sum.md) |
| DP 16 | Partition into Two Subsets with Minimum Difference | [DP 16. Minimum Subset Sum Difference](DP16.Minimum_Subset_Sum_Difference.md) |
| DP 17 | Count Subsets with Sum K | [DP 17. Count Subsets with Sum K](DP17.Count_Subsets_with_Sum_K.md) |
| DP 18 | Count Partitions with Given Difference | [DP 18. Count Partitions with Given Difference](DP18.Count_Partitions_with_Given_Difference.md) |
| DP 19 | 0/1 Knapsack | [DP 19. 0/1 Knapsack](DP19.Zero_One_Knapsack.md) |
| DP 20 | Minimum Coins | [322. Coin Change](../DP_Knapsack/322.Coin_Change.md) |
| DP 21 | Target Sum | [494. Target Sum](../DP_Knapsack/494.Target_Sum.md) |
| DP 22 | Coin Change 2 | [518. Coin Change II](../DP_Knapsack/518.Coin_Change_II.md) |
| DP 23 | Unbounded Knapsack | [DP 23. Unbounded Knapsack](DP23.Unbounded_Knapsack.md) |
| DP 24 | Rod Cutting | [DP 24. Rod Cutting](DP24.Rod_Cutting.md) |
| DP 25 | Longest Common Subsequence | [1143. Longest Common Subsequence](../DP_Grid_and_Strings/1143.Longest_Common_Subsequence.md) |
| DP 26 | Print the LCS | [DP 26. Print the Longest Common Subsequence](DP26.Print_Longest_Common_Subsequence.md) |
| DP 27 | Longest Common Substring | [DP 27. Longest Common Substring](DP27.Longest_Common_Substring.md) |
| DP 28 | Longest Palindromic Subsequence | [516. Longest Palindromic Subsequence](../DP_Advanced/516.Longest_Palindromic_Subsequence.md) |
| DP 29 | Minimum Insertions to Make a String Palindrome | [1312. Minimum Insertion Steps to Make a String Palindrome](../DP/1312.Minimum_Insertion_Steps_to_Make_a_String_Palindrome.md) |
| DP 30 | Minimum Insertions/Deletions to Convert A to B | [583. Delete Operation for Two Strings](../DP_Grid_and_Strings/583.Delete_Operation_for_Two_Strings.md) |
| DP 31 | Shortest Common Supersequence | [1092. Shortest Common Supersequence](../DP/1092.Shortest_Common_Supersequence.md) |
| DP 32 | Distinct Subsequences | [115. Distinct Subsequences](../DP_Grid_and_Strings/115.Distinct_Subsequences.md) |
| DP 33 | Edit Distance | [72. Edit Distance](../DP_Grid_and_Strings/72.Edit_Distance.md) |
| DP 34 | Wildcard Matching | [44. Wildcard Matching](../DP/44.Wildcard_Matching.md) |
| DP 35 | Best Time to Buy and Sell Stock | [121. Best Time to Buy and Sell Stock](../Greedy/121.Best_Time_to_Buy_and_Sell_Stock.md) |
| DP 36 | Buy and Sell Stock II | [122. Best Time to Buy and Sell Stock II](../Greedy/122.Best_Time_to_Buy_and_Sell_Stock_II.md) |
| DP 37 | Buy and Sell Stock III | [123. Best Time to Buy and Sell Stock III](../DP_Grid_and_Strings/123.Best_Time_to_Buy_and_Sell_Stock_III.md) |
| DP 38 | Buy and Sell Stock IV | [188. Best Time to Buy and Sell Stock IV](../DP_Grid_and_Strings/188.Best_Time_to_Buy_and_Sell_Stock_IV.md) |
| DP 39 | Buy and Sell Stock with Cooldown | [309. Best Time to Buy and Sell Stock with Cooldown](../DP/309.Best_Time_to_Buy_and_Sell_Stock_with_Cooldown.md) |
| DP 40 | Buy and Sell Stock with Transaction Fee | [714. Best Time to Buy and Sell Stock with Transaction Fee](../DP/714.Best_Time_to_Buy_and_Sell_Stock_with_Transaction_Fee.md) |
| DP 41 | Longest Increasing Subsequence | [300. Longest Increasing Subsequence](../DP/300.Longest_Increasing_Subsequence.md) |
| DP 42 | Print the LIS | [DP 42. Print the Longest Increasing Subsequence](DP42.Print_Longest_Increasing_Subsequence.md) |
| DP 43 | LIS with Binary Search | [300. Longest Increasing Subsequence](../DP/300.Longest_Increasing_Subsequence.md) (the optimized solution) |
| DP 44 | Largest Divisible Subset | [368. Largest Divisible Subset](../DP/368.Largest_Divisible_Subset.md) |
| DP 45 | Longest String Chain | [1048. Longest String Chain](../DP/1048.Longest_String_Chain.md) |
| DP 46 | Longest Bitonic Subsequence | [DP 46. Longest Bitonic Subsequence](DP46.Longest_Bitonic_Subsequence.md) |
| DP 47 | Number of Longest Increasing Subsequences | [673. Number of Longest Increasing Subsequence](../DP/673.Number_of_Longest_Increasing_Subsequence.md) |
| DP 48 | Matrix Chain Multiplication (memoization) | [DP 48. Matrix Chain Multiplication](DP48.Matrix_Chain_Multiplication.md) |
| DP 49 | Matrix Chain Multiplication (bottom-up) | [DP 48. Matrix Chain Multiplication](DP48.Matrix_Chain_Multiplication.md) (the optimized solution) |
| DP 50 | Minimum Cost to Cut the Stick | [1547. Minimum Cost to Cut a Stick](../DP/1547.Minimum_Cost_to_Cut_a_Stick.md) |
| DP 51 | Burst Balloons | [312. Burst Balloons](../DP_Advanced/312.Burst_Balloons.md) |
| DP 52 | Evaluate Boolean Expression to True | [DP 52. Evaluate Boolean Expression to True](DP52.Evaluate_Boolean_Expression_to_True.md) |
| DP 53 | Palindrome Partitioning II | [132. Palindrome Partitioning II](../DP/132.Palindrome_Partitioning_II.md) |
| DP 54 | Partition Array for Maximum Sum | [1043. Partition Array for Maximum Sum](../DP/1043.Partition_Array_for_Maximum_Sum.md) |
| DP 55 | Maximum Rectangle Area with All 1's | [85. Maximal Rectangle](../Stack/85.Maximal_Rectangle.md) |
| DP 56 | Count Square Submatrices with All Ones | [1277. Count Square Submatrices with All Ones](../DP/1277.Count_Square_Submatrices_with_All_Ones.md) |
