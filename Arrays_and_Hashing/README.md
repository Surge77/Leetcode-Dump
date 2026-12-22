# Arrays & Hashing

Trade memory for time: a hash map or set answers "have I seen this / how many times?" in O(1), turning nested loops into one pass. Cue: pairs, duplicates, anagrams, frequencies, grouping.

## Recognise it

* "Have I seen this before?", "how many times?", "group the ones that match", "find a pair with sum k".
* A nested loop that searches for something you could have remembered instead.
* Anagrams, duplicates, frequencies, first unique element, longest consecutive run.

## Core idea

Spend O(n) memory to turn a search into an O(1) lookup. Pick the key carefully: the value itself, a canonical form (sorted string, character-count tuple), or a running quantity (complement `k - x`, prefix sum).

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. Remember what you have seen (Two Sum)

```python
def two_sum(nums, k):
    seen = {}  # (1)
    for i, x in enumerate(nums):
        if k - x in seen:  # (2)
            return [seen[k - x], i]  # (3)
        seen[x] = i  # (4)
    return []


assert two_sum([2, 7, 11, 15], 9) == [0, 1] and two_sum([3, 2, 4], 6) == [1, 2]
assert two_sum([3, 3], 6) == [0, 1] and two_sum([1, 2], 9) == []
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | A dict from value to the index where it was seen | O(1) lookups are what turn the nested loop into one pass. The index is what the answer needs. |
| 2 | Is the partner that completes the pair already stored? | A pair is found when its **later** element arrives, so the partner is always an earlier element. |
| 3 | Return the partner's index, then the current one | `seen[k - x]` is older than `i`, so the order is `[earlier, later]`. |
| 4 | Store `x` **after** the lookup | Stored first, `x` could pair with itself when `2 * x == k`: `two_sum([3, 2, 4], 6)` would return `[0, 0]`. |

### Trace: `two_sum([3, 2, 4], 6)`

| i | `x` | `k - x` | in `seen`? | `seen` after |
|---|---|---|---|---|
| 0 | 3 | 3 | no (empty) | {3: 0} |
| 1 | 2 | 4 | no | {3: 0, 2: 1} |
| 2 | 4 | 2 | yes, at 1 | return **[1, 2]** |

### B. Count, then spend or compare (Ransom Note)

```python
from collections import Counter


def can_construct(note, magazine):
    left = Counter(magazine)  # (1)
    for ch in note:  # (2)
        if left[ch] == 0:  # (3)
            return False
        left[ch] -= 1  # (4)
    return True


assert can_construct("aab", "baa") and not can_construct("aa", "ab") and can_construct("", "")
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Count every letter of the magazine once | One O(n) pass. Calling `magazine.count(ch)` inside the loop would be O(n * m). |
| 2 | Take the note's letters one at a time | Each letter needs its own copy. |
| 3 | No copy left: fail at once | A `Counter` answers 0 for a missing key without inserting it, so no separate `in` test is needed. One missing copy settles the answer. |
| 4 | Spend one copy | Without this line `"aa"` against `"ab"` would pass, because the single `a` would be counted twice. |

Trace of `can_construct("aa", "ab")`: `left = {a: 1, b: 1}`; first `a` finds 1 and leaves 0; second `a` finds 0, so **False**.

### C. Group by a canonical key (Group Anagrams)

```python
from collections import defaultdict


def group_anagrams(words):
    groups = defaultdict(list)  # (1)
    for w in words:
        groups["".join(sorted(w))].append(w)  # (2)
    return list(groups.values())  # (3)


assert group_anagrams(["eat", "tea", "tan", "ate", "nat", "bat"]) == [["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]
assert group_anagrams([""]) == [[""]] and group_anagrams([]) == []
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Key to the list of items that have it | `defaultdict(list)` makes the empty list on first use, so there is no `if key not in groups`. |
| 2 | Key by the sorted letters, then append the word | Anagrams, and only anagrams, sort to the same string. A key must be hashable and equal exactly when items belong together: use a string or a tuple, never a list or a set (`frozenset` is fine). |
| 3 | The groups, in the order their key first appeared | Dicts keep insertion order. |

Trace: `eat` and `tea` and `ate` all sort to `aet`, `tan` and `nat` to `ant`, `bat` to `abt`; three keys, so **[[eat, tea, ate], [tan, nat], [bat]]**.

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| What is remembered | A: line 1 | the latest index (Contains Duplicate II checks `i - last[x] <= k`; the newest copy is the nearest); a bare `set` (Contains Duplicate); one map per direction (Isomorphic Strings, Word Pattern) |
| What is looked up | A: line 2 | the complement `k - x`; `x` itself (Contains Duplicate); what this letter was paired with before (Isomorphic Strings) |
| Count, then spend or compare | B | `+1` for one string and `-1` for the other, then `not any(counts)` (Valid Anagram); a table of counts of counts (Unique Number of Occurrences: `len(set(counts)) == len(counts)`; Find Lucky Integer; Determine if Two Strings Are Close; Longest Palindrome) |
| The key | C: line 2 | sorted letters; digit sum (Count Largest Group); `(r // 3, c // 3)` for the box (Valid Sudoku keeps a set per row, column and box); `tuple(row)` (Equal Row and Column Pairs counts rows, then looks up each column) |
| No map needed | | Longest Consecutive Sequence: a set, and only start counting at `x` when `x - 1` is absent; First Missing Positive, Find All Duplicates, Set Mismatch: swap each value to index `value - 1`; Majority Element: Boyer-Moore voting |

## Pitfalls

* Check before you insert (two-sum): inserting first lets an element pair with itself.
* Lists aren't hashable; use tuples or `frozenset` as keys.
* "O(1)" is average case; say so if asked about adversarial inputs.

<!-- generated:ladder -->

### Problems, easiest first (32: 19 easy, 12 medium, 1 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 1 | [Two Sum](1.Two_Sum.md) | Easy | hashing, arrays | N150 TI150 A2Z G169 | Re-check |
| 169 | [Majority Element](169.Majority_Element.md) | Easy | boyer-moore, arrays, counting | TI150 A2Z G169 | Re-check |
| 205 | [Isomorphic Strings](205.Isomorphic_Strings.md) | Easy | hashing, strings | TI150 A2Z | Review |
| 217 | [Contains Duplicate](217.Contains_Duplicate.md) | Easy | hashing, arrays | N150 G169 | Re-check |
| 219 | [Contains Duplicate II](219.Contains_Duplicate_II.md) | Easy | hashing, sliding-window | TI150 | Review |
| 242 | [Valid Anagram](242.Valid_Anagram.md) | Easy | counting, hashing, strings | N150 TI150 A2Z G169 | Re-check |
| 290 | [Word Pattern](290.Word_Pattern.md) | Easy | hashing, strings | TI150 | Review |
| 383 | [Ransom Note](383.Ransom_Note.md) | Easy | counting, hashing, strings | TI150 G169 | Re-check |
| 409 | [Longest Palindrome](409.Longest_Palindrome.md) | Easy | counting, hashing, palindromes | G169 | Review |
| 485 | [Max Consecutive Ones](485.Max_Consecutive_Ones.md) | Easy | arrays | A2Z | Review |
| 645 | [Set Mismatch](645.Set_Mismatch.md) | Easy | hashing, bit-manipulation, cyclic-sort |  | Review |
| 997 | [Find the Town Judge](997.Find_the_Town_Judge.md) | Easy | counting, arrays |  | Review |
| 1207 | [Unique Number of Occurrences](1207.Unique_Number_of_Occurrences.md) | Easy | counting, hashing | LC75 | Review |
| 1394 | [Find Lucky Integer in an Array](1394.Find_Lucky_Integer_in_an_Array.md) | Easy | counting, hashing, arrays |  | Re-check |
| 1399 | [Count Largest Group](1399.Count_Largest_Group.md) | Easy | counting, hashing, math |  | Re-check |
| 1431 | [Kids With the Greatest Number of Candies](1431.Kids_With_the_Greatest_Number_of_Candies.md) | Easy | arrays | LC75 | Review |
| 1752 | [Check if Array Is Sorted and Rotated](1752.Check_if_Array_Is_Sorted_and_Rotated.md) | Easy | arrays | A2Z | Review |
| 2176 | [Count Equal and Divisible Pairs in an Array](2176.Count_Equal_and_Divisible_Pairs_in_an_Array.md) | Easy | hashing, number-theory |  | Re-check |
| 2215 | [Find the Difference of Two Arrays](2215.Find_the_Difference_of_Two_Arrays.md) | Easy | hashing | LC75 | Review |
| 31 | [Next Permutation](31.Next_Permutation.md) | Medium | arrays, two-pointers | A2Z G169 | Review |
| 36 | [Valid Sudoku](36.Valid_Sudoku.md) | Medium | hashing, matrix | N150 TI150 G169 | Re-check |
| 49 | [Group Anagrams](49.Group_Anagrams.md) | Medium | hashing, strings, sorting | N150 TI150 G169 | Review |
| 128 | [Longest Consecutive Sequence](128.Longest_Consecutive_Sequence.md) | Medium | hashing | N150 TI150 A2Z G169 | Review |
| 229 | [Majority Element II](229.Majority_Element_II.md) | Medium | boyer-moore, arrays, counting | A2Z | Review |
| 271 | [Encode and Decode Strings](271.Encode_and_Decode_Strings.md) | Medium | hashing, strings | N150 G169 | Review |
| 274 | [H-Index](274.H-Index.md) | Medium | counting, sorting, bucket-sort | TI150 | Review |
| 380 | [Insert Delete GetRandom O(1)](380.Insert_Delete_GetRandom_O%281%29.md) | Medium | design, hashing, arrays, randomized | TI150 G169 | Re-check |
| 442 | [Find All Duplicates in an Array](442.Find_All_Duplicates_in_an_Array.md) | Medium | arrays, cyclic-sort |  | Review |
| 1657 | [Determine if Two Strings Are Close](1657.Determine_if_Two_Strings_Are_Close.md) | Medium | counting, hashing, strings | LC75 | Review |
| 2149 | [Rearrange Array Elements by Sign](2149.Rearrange_Array_Elements_by_Sign.md) | Medium | arrays, two-pointers | A2Z | Review |
| 2352 | [Equal Row and Column Pairs](2352.Equal_Row_and_Column_Pairs.md) | Medium | hashing, matrix | LC75 | Review |
| 41 | [First Missing Positive](41.First_Missing_Positive.md) | Hard | cyclic-sort, arrays | G169 | Review |

### Same pattern, filed elsewhere (110)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 14 | [Longest Common Prefix](../Strings/14.Longest_Common_Prefix.md) | Easy | Strings | Review |
| 66 | [Plus One](../Math/66.Plus_One.md) | Easy | Math | Review |
| 88 | [Merge Sorted Array](../Two_Pointers/88.Merge_Sorted_Array.md) | Easy | Two Pointers | Review |
| 121 | [Best Time to Buy and Sell Stock](../Greedy/121.Best_Time_to_Buy_and_Sell_Stock.md) | Easy | Greedy | Re-check |
| 228 | [Summary Ranges](../Intervals/228.Summary_Ranges.md) | Easy | Intervals | Review |
| 252 | [Meeting Rooms](../Intervals/252.Meeting_Rooms.md) | Easy | Intervals | Review |
| 283 | [Move Zeroes](../Two_Pointers/283.Move_Zeroes.md) | Easy | Two Pointers | Re-check |
| 455 | [Assign Cookies](../Greedy/455.Assign_Cookies.md) | Easy | Greedy | Review |
| 496 | [Next Greater Element I](../Stack/496.Next_Greater_Element_I.md) | Easy | Stack | Review |
| 605 | [Can Place Flowers](../Greedy/605.Can_Place_Flowers.md) | Easy | Greedy | Review |
| 643 | [Maximum Average Subarray I](../Sliding_Window/643.Maximum_Average_Subarray_I.md) | Easy | Sliding Window | Review |
| 653 | [Two Sum IV - Input is a BST](../Trees/653.Two_Sum_IV_-_Input_is_a_BST.md) | Easy | Trees | Review |
| 977 | [Squares of a Sorted Array](../Two_Pointers/977.Squares_of_a_Sorted_Array.md) | Easy | Two Pointers | Review |
| 1021 | [Remove Outermost Parentheses](../Strings/1021.Remove_Outermost_Parentheses.md) | Easy | Strings | Review |
| 1550 | [Three Consecutive Odds](../Two_Pointers/1550.Three_Consecutive_Odds.md) | Easy | Two Pointers | Re-check |
| 1614 | [Maximum Nesting Depth of the Parentheses](../Strings/1614.Maximum_Nesting_Depth_of_the_Parentheses.md) | Easy | Strings | Review |
| 1920 | [Build Array from Permutation](../Greedy/1920.Build_Array_from_Permutation.md) | Easy | Greedy | Re-check |
| 2094 | [Finding 3-Digit Even Numbers](../Greedy/2094.Finding_3-Digit_Even_Numbers.md) | Easy | Greedy | Re-check |
| 2900 | [Longest Unequal Adjacent Groups Subsequence I](../Two_Pointers/2900.Longest_Unequal_Adjacent_Groups_Subsequence_I.md) | Easy | Two Pointers | Re-check |
| 3392 | [Count Subarrays of Length Three With a Condition](../Sliding_Window/3392.Count_Subarrays_of_Length_Three_With_a_Condition.md) | Easy | Sliding Window | Re-check |
| 3423 | [Maximum Difference Between Adjacent Elements in a Circular Array](../Sliding_Window/3423.Maximum_Difference_Between_Adjacent_Elements_in_a_Circular_Array.md) | Easy | Sliding Window | Re-check |
| 3 | [Longest Substring Without Repeating Characters](../Sliding_Window/3.Longest_Substring_Without_Repeating_Characters.md) | Medium | Sliding Window | Review |
| 15 | [3Sum](../Two_Pointers/15.3Sum.md) | Medium | Two Pointers | Review |
| 16 | [3Sum Closest](../Two_Pointers/16.3Sum_Closest.md) | Medium | Two Pointers | Review |
| 18 | [4Sum](../Two_Pointers/18.4Sum.md) | Medium | Two Pointers | Review |
| 56 | [Merge Intervals](../Intervals/56.Merge_Intervals.md) | Medium | Intervals | Re-check |
| 73 | [Set Matrix Zeroes](../Matrix_and_Simulation/73.Set_Matrix_Zeroes.md) | Medium | Matrix and Simulation | Re-check |
| 75 | [Sort Colors](../Two_Pointers/75.Sort_Colors.md) | Medium | Two Pointers | Re-check |
| 80 | [Remove Duplicates from Sorted Array II](../Two_Pointers/80.Remove_Duplicates_from_Sorted_Array_II.md) | Medium | Two Pointers | Review |
| 105 | [Construct Binary Tree from Preorder and Inorder Traversal](../Divide_and_Conquer/105.Construct_Binary_Tree_from_Preorder_and_Inorder_Traversal.md) | Medium | Divide and Conquer | Re-check |
| 133 | [Clone Graph](../Graphs/133.Clone_Graph.md) | Medium | Graphs | Review |
| 138 | [Copy List with Random Pointer](../Linked_List/138.Copy_List_with_Random_Pointer.md) | Medium | Linked List | Review |
| 146 | [LRU Cache](../Design/146.LRU_Cache.md) | Medium | Design | Re-check |
| 167 | [Two Sum II - Input Array Is Sorted](../Two_Pointers/167.Two_Sum_II_-_Input_Array_Is_Sorted.md) | Medium | Two Pointers | Review |
| 179 | [Largest Number](../Greedy/179.Largest_Number.md) | Medium | Greedy | Review |
| 187 | [Repeated DNA Sequences](../Strings/187.Repeated_DNA_Sequences.md) | Medium | Strings | Review |
| 189 | [Rotate Array](../Two_Pointers/189.Rotate_Array.md) | Medium | Two Pointers | Re-check |
| 236 | [Lowest Common Ancestor of a Binary Tree](../Trees/236.Lowest_Common_Ancestor_of_a_Binary_Tree.md) | Medium | Trees | Review |
| 238 | [Product of Array Except Self](../Prefix_Sum/238.Product_of_Array_Except_Self.md) | Medium | Prefix Sum | Re-check |
| 340 | [Longest Substring with At Most K Distinct Characters](../Sliding_Window/340.Longest_Substring_with_At_Most_K_Distinct_Characters.md) | Medium | Sliding Window | Review |
| 347 | [Top K Frequent Elements](../Top_K_Elements/347.Top_K_Frequent_Elements.md) | Medium | Top K Elements | Re-check |
| 355 | [Design Twitter](../Top_K_Elements/355.Design_Twitter.md) | Medium | Top K Elements | Review |
| 368 | [Largest Divisible Subset](../DP/368.Largest_Divisible_Subset.md) | Medium | DP | Review |
| 435 | [Non-overlapping Intervals](../Intervals/435.Non-overlapping_Intervals.md) | Medium | Intervals | Re-check |
| 437 | [Path Sum III](../Trees/437.Path_Sum_III.md) | Medium | Trees | Review |
| 438 | [Find All Anagrams in a String](../Sliding_Window/438.Find_All_Anagrams_in_a_String.md) | Medium | Sliding Window | Re-check |
| 451 | [Sort Characters By Frequency](../Strings/451.Sort_Characters_By_Frequency.md) | Medium | Strings | Review |
| 452 | [Minimum Number of Arrows to Burst Balloons](../Intervals/452.Minimum_Number_of_Arrows_to_Burst_Balloons.md) | Medium | Intervals | Review |
| 503 | [Next Greater Element II](../Stack/503.Next_Greater_Element_II.md) | Medium | Stack | Review |
| 523 | [Continuous Subarray Sum](../Prefix_Sum/523.Continuous_Subarray_Sum.md) | Medium | Prefix Sum | Review |
| 525 | [Contiguous Array](../Prefix_Sum/525.Contiguous_Array.md) | Medium | Prefix Sum | Review |
| 560 | [Subarray Sum Equals K](../Prefix_Sum/560.Subarray_Sum_Equals_K.md) | Medium | Prefix Sum | Review |
| 567 | [Permutation in String](../Sliding_Window/567.Permutation_in_String.md) | Medium | Sliding Window | Review |
| 621 | [Task Scheduler](../Greedy/621.Task_Scheduler.md) | Medium | Greedy | Review |
| 692 | [Top K Frequent Words](../Top_K_Elements/692.Top_K_Frequent_Words.md) | Medium | Top K Elements | Review |
| 721 | [Accounts Merge](../Graph_Advanced/721.Accounts_Merge.md) | Medium | Graph Advanced | Review |
| 739 | [Daily Temperatures](../Stack/739.Daily_Temperatures.md) | Medium | Stack | Re-check |
| 763 | [Partition Labels](../Greedy/763.Partition_Labels.md) | Medium | Greedy | Review |
| 767 | [Reorganize String](../Top_K_Elements/767.Reorganize_String.md) | Medium | Top K Elements | Review |
| 846 | [Hand of Straights](../Greedy/846.Hand_of_Straights.md) | Medium | Greedy | Review |
| 853 | [Car Fleet](../Stack/853.Car_Fleet.md) | Medium | Stack | Review |
| 863 | [All Nodes Distance K in Binary Tree](../Trees/863.All_Nodes_Distance_K_in_Binary_Tree.md) | Medium | Trees | Review |
| 904 | [Fruit Into Baskets](../Sliding_Window/904.Fruit_Into_Baskets.md) | Medium | Sliding Window | Review |
| 912 | [Sort an Array](../Divide_and_Conquer/912.Sort_an_Array.md) | Medium | Divide and Conquer | Review |
| 974 | [Subarray Sums Divisible by K](../Prefix_Sum/974.Subarray_Sums_Divisible_by_K.md) | Medium | Prefix Sum | Review |
| 981 | [Time Based Key-Value Store](../Binary_Search/981.Time_Based_Key-Value_Store.md) | Medium | Binary Search | Review |
| 1048 | [Longest String Chain](../DP/1048.Longest_String_Chain.md) | Medium | DP | Review |
| 1268 | [Search Suggestions System](../Trie/1268.Search_Suggestions_System.md) | Medium | Trie | Review |
| 1358 | [Number of Substrings Containing All Three Characters](../Sliding_Window/1358.Number_of_Substrings_Containing_All_Three_Characters.md) | Medium | Sliding Window | Review |
| 1552 | [Magnetic Force Between Two Balls](../Binary_Search/1552.Magnetic_Force_Between_Two_Balls.md) | Medium | Binary Search | Review |
| 1679 | [Max Number of K-Sum Pairs](../Two_Pointers/1679.Max_Number_of_K-Sum_Pairs.md) | Medium | Two Pointers | Review |
| 1781 | [Sum of Beauty of All Substrings](../Strings/1781.Sum_of_Beauty_of_All_Substrings.md) | Medium | Strings | Review |
| 1899 | [Merge Triplets to Form Target Triplet](../Greedy/1899.Merge_Triplets_to_Form_Target_Triplet.md) | Medium | Greedy | Review |
| 2013 | [Detect Squares](../Math/2013.Detect_Squares.md) | Medium | Math | Review |
| 2104 | [Sum of Subarray Ranges](../Stack/2104.Sum_of_Subarray_Ranges.md) | Medium | Stack | Review |
| 2300 | [Successful Pairs of Spells and Potions](../Binary_Search/2300.Successful_Pairs_of_Spells_and_Potions.md) | Medium | Binary Search | Review |
| 2471 | [Minimum Number of Operations to Sort a Binary Tree by Level](../Trees/2471.Minimum_Number_of_Operations_to_Sort_a_Binary_Tree_by_Level.md) | Medium | Trees | Review |
| 2521 | [Distinct Prime Factors of Product of Array](../Math/2521.Distinct_Prime_Factors_of_Product_of_Array.md) | Medium | Math | Review |
| 2542 | [Maximum Subsequence Score](../Top_K_Elements/2542.Maximum_Subsequence_Score.md) | Medium | Top K Elements | Review |
| 2563 | [Count the Number of Fair Pairs](../Binary_Search/2563.Count_the_Number_of_Fair_Pairs.md) | Medium | Binary Search | Re-check |
| 2799 | [Count Complete Subarrays in an Array](../Sliding_Window/2799.Count_Complete_Subarrays_in_an_Array.md) | Medium | Sliding Window | Re-check |
| 3335 | [Total Characters in String After Transformations I](../DP/3335.Total_Characters_in_String_After_Transformations_I.md) | Medium | DP | Review |
| 30 | [Substring with Concatenation of All Words](../Sliding_Window/30.Substring_with_Concatenation_of_All_Words.md) | Hard | Sliding Window | Review |
| 76 | [Minimum Window Substring](../Sliding_Window/76.Minimum_Window_Substring.md) | Hard | Sliding Window | Review |
| 84 | [Largest Rectangle in Histogram](../Stack/84.Largest_Rectangle_in_Histogram.md) | Hard | Stack | Review |
| 126 | [Word Ladder II](../Graphs/126.Word_Ladder_II.md) | Hard | Graphs | Review |
| 127 | [Word Ladder](../Graphs/127.Word_Ladder.md) | Hard | Graphs | Review |
| 135 | [Candy](../Greedy/135.Candy.md) | Hard | Greedy | Review |
| 149 | [Max Points on a Line](../Math/149.Max_Points_on_a_Line.md) | Hard | Math | Review |
| 336 | [Palindrome Pairs](../Trie/336.Palindrome_Pairs.md) | Hard | Trie | Review |
| 354 | [Russian Doll Envelopes](../DP/354.Russian_Doll_Envelopes.md) | Hard | DP | Review |
| 381 | [Insert Delete GetRandom O(1) - Duplicates allowed](../Design/381.Insert_Delete_GetRandom_O%281%29_-_Duplicates_allowed.md) | Hard | Design | Review |
| 403 | [Frog Jump](../DP/403.Frog_Jump.md) | Hard | DP | Review |
| 460 | [LFU Cache](../Stack/460.LFU_Cache.md) | Hard | Stack | Review |
| 502 | [IPO](../Greedy/502.IPO.md) | Hard | Greedy | Review |
| 630 | [Course Schedule III](../Greedy/630.Course_Schedule_III.md) | Hard | Greedy | Review |
| 759 | [Employee Free Time](../Intervals/759.Employee_Free_Time.md) | Hard | Intervals | Review |
| 815 | [Bus Routes](../Graphs/815.Bus_Routes.md) | Hard | Graphs | Review |
| 827 | [Making A Large Island](../Graphs/827.Making_A_Large_Island.md) | Hard | Graphs | Review |
| 895 | [Maximum Frequency Stack](../Design/895.Maximum_Frequency_Stack.md) | Hard | Design | Review |
| 987 | [Vertical Order Traversal of a Binary Tree](../Trees/987.Vertical_Order_Traversal_of_a_Binary_Tree.md) | Hard | Trees | Review |
| 992 | [Subarrays with K Different Integers](../Sliding_Window/992.Subarrays_with_K_Different_Integers.md) | Hard | Sliding Window | Review |
| 1044 | [Longest Duplicate Substring](../Strings/1044.Longest_Duplicate_Substring.md) | Hard | Strings | Review |
| 1074 | [Number of Submatrices That Sum to Target](../Prefix_Sum/1074.Number_of_Submatrices_That_Sum_to_Target.md) | Hard | Prefix Sum | Review |
| 1707 | [Maximum XOR With an Element From Array](../Trie/1707.Maximum_XOR_With_an_Element_From_Array.md) | Hard | Trie | Review |
| 1755 | [Closest Subsequence Sum](../Divide_and_Conquer/1755.Closest_Subsequence_Sum.md) | Hard | Divide and Conquer | Review |
| 1851 | [Minimum Interval to Include Each Query](../Intervals/1851.Minimum_Interval_to_Include_Each_Query.md) | Hard | Intervals | Review |
| 2444 | [Count Subarrays With Fixed Bounds](../Sliding_Window/2444.Count_Subarrays_With_Fixed_Bounds.md) | Hard | Sliding Window | Re-check |
| 2581 | [Count Number of Possible Root Nodes](../DP_Advanced/2581.Count_Number_of_Possible_Root_Nodes.md) | Hard | DP Advanced | Review |
| 2584 | [Split the Array to Make Coprime Products](../Math/2584.Split_the_Array_to_Make_Coprime_Products.md) | Hard | Math | Review |

<!-- /generated:ladder -->
