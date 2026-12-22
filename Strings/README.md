# Strings & String Matching

Parsing and comparing strings, plus linear-time matching: KMP and the Z-function, rolling hashes, Manacher for palindromes. Cue: find a pattern, repeated substrings, longest palindrome, string rotations.

## Recognise it

* Parsing and simulation: `atoi`, reverse words, longest common prefix, string compression.
* Find a pattern in text, repeated substrings, rotations, shortest palindrome: **KMP / Z-function / rolling hash**.
* Longest palindromic substring in O(n): Manacher (expand-around-centre is the O(n²) interview answer).

## Core idea

KMP's prefix function `pi[i]` = length of the longest proper prefix of `s[:i + 1]` that is also its suffix. Matching never moves backwards in the text, giving O(n + m). A rolling hash compares substrings in O(1) after O(n) preprocessing (verify on a match to rule out collisions).

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. Prefix function, then match with it (Find the Index of the First Occurrence)

```python
def prefix_function(p):
    pi = [0] * len(p)  # (1)
    k = 0  # (2)
    for i in range(1, len(p)):  # (3)
        while k and p[i] != p[k]:  # (4)
            k = pi[k - 1]  # (5)
        if p[i] == p[k]:  # (6)
            k += 1
        pi[i] = k  # (7)
    return pi


def find_first(haystack, needle):  # index of the first occurrence, or -1 (needle is not empty)
    pi = prefix_function(needle)
    j = 0  # (8)
    for i, c in enumerate(haystack):
        while j and c != needle[j]:  # (9)
            j = pi[j - 1]
        if c == needle[j]:
            j += 1
        if j == len(needle):  # (10)
            return i - j + 1
    return -1


assert prefix_function("aabaaab") == [0, 1, 0, 1, 2, 2, 3] and prefix_function("abab") == [0, 0, 1, 2]
assert find_first("sadbutsad", "sad") == 0 and find_first("leetcode", "leeto") == -1
assert find_first("abababc", "ababc") == 2 and find_first("aaa", "aaaa") == -1
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `pi[i]` is the length of the longest proper prefix of `p[:i + 1]` that is also its suffix (a border) | Proper means shorter than the string itself, so `pi[0]` is 0. |
| 2 | `k` is the border length of the previous prefix, which is also how many characters currently match | It is carried from one step to the next instead of being recomputed. That carrying is what makes the whole table O(n). |
| 3 | Start at 1 | A one-character string has no proper border. Starting at 0 would match the string with itself and give `pi[0] = 1`. |
| 4 | While there is a border and the next character does not extend it | `k and` stops the fall-back at 0: with no border left there is nothing shorter to try. |
| 5 | Fall back to the next shorter border | `pi[k - 1]` is the longest border of the matched part `p[:k]`, and a border of a border is a border of the whole. Stepping down with `k -= 1` is wrong: the next shorter border is whatever `pi[k - 1]` says, not necessarily `k - 1`. |
| 6 | The character extends the border: one more matches | `if`, not `while`: after the fall-back loop, either `k` is 0 or the characters are equal, so one step is all there is to do. |
| 7 | Record the border length for this prefix | Later steps and the matcher read it as `pi[k - 1]`. |
| 8 | `j` is how many characters of `needle` are matched at the current text position | The text index `i` never moves back. Each mismatch only shrinks `j`, so the total work is O(n + m). |
| 9 | Mismatch: fall back through the needle's own borders | The table says how much of the matched part is still a valid match, so no text character is read twice. |
| 10 | The whole needle matched | `i - j + 1` is where it starts. To list every occurrence, record it here and set `j = pi[j - 1]` instead of returning. |

### Trace: `prefix_function("aabaaab")`

| i | `p[i]` | `k` on entry | what happens | `pi[i]` |
|---|---|---|---|---|
| 1 | a | 0 | equals `p[0]`, so `k = 1` | 1 |
| 2 | b | 1 | `b != p[1]`, fall back to `pi[0] = 0`, `b != p[0]` | 0 |
| 3 | a | 0 | equals `p[0]`, so `k = 1` | 1 |
| 4 | a | 1 | equals `p[1]`, so `k = 2` | 2 |
| 5 | a | 2 | `a != p[2]`, fall back to `pi[1] = 1`, equals `p[1]`, so `k = 2` | 2 |
| 6 | b | 2 | equals `p[2]`, so `k = 3` | 3 |

Result **[0, 1, 0, 1, 2, 2, 3]**.

### B. Rolling hash and binary search on the length (Longest Duplicate Substring)

```python
MOD, BASE = (1 << 61) - 1, 131


def repeat_start(s, length):  # start of a second copy of some substring of this length, or -1
    power = pow(BASE, length, MOD)  # (1)
    h = 0
    for i in range(length):
        h = (h * BASE + ord(s[i])) % MOD  # (2)
    seen = {h: [0]}  # (3)
    for i in range(1, len(s) - length + 1):
        h = (h * BASE - ord(s[i - 1]) * power + ord(s[i + length - 1])) % MOD  # (4)
        for j in seen.get(h, ()):
            if s[j:j + length] == s[i:i + length]:  # (5)
                return i
        seen.setdefault(h, []).append(i)  # (6)
    return -1


def longest_repeat(s):  # longest substring that occurs at least twice (copies may overlap)
    best, lo, hi = "", 1, len(s) - 1
    while lo <= hi:  # (7)
        mid = (lo + hi) // 2
        start = repeat_start(s, mid)
        if start != -1:  # (8)
            best, lo = s[start:start + mid], mid + 1
        else:
            hi = mid - 1  # (9)
    return best


assert longest_repeat("banana") == "ana" and longest_repeat("abcd") == "" and longest_repeat("aaaaa") == "aaaa"
assert longest_repeat("a") == "" and repeat_start("abcabc", 3) == 3 and repeat_start("abcabc", 4) == -1
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `BASE` to the power `length`, modulo `MOD` | It is the weight of the character that leaves the window. The third argument of `pow` keeps every number below `MOD`; `BASE ** length` alone would be enormous. |
| 2 | Hash of the first window, one character at a time | A polynomial hash: shift everything one place left (`* BASE`) and add the next character, so the first character carries the highest power. |
| 3 | Map from hash to the start positions that produced it | A list, not a single position, because two different substrings can share a hash. |
| 4 | Slide one place: shift, remove the left character, add the right one | O(1) per window instead of hashing `length` characters again. The `% MOD` also repairs a negative result (Python's `%` is never negative; in Java add `MOD` before the final `%`). |
| 5 | Same hash: compare the real text | A match of hashes can be a collision. The direct comparison makes the answer exact and costs O(length) only when the hashes agree. |
| 6 | Remember this window **after** looking it up | Stored first, a window would find itself and every length would report a repeat. |
| 7 | Binary search on the length | If a substring of length L repeats, its first L - 1 characters repeat too, so "some copy of length L exists" is true up to a point and false after it. That halves the range each time. |
| 8 | Found one: keep it and try a longer length | `best` is saved now because a later step may find nothing. |
| 9 | None of this length: try shorter | No repeat of length `mid` means none of any greater length either. |

### Trace: `longest_repeat("banana")`

| lo | hi | `mid` | windows of length `mid` | repeat? | action |
|---|---|---|---|---|---|
| 1 | 5 | 3 | ban, ana, nan, ana | yes: `ana` at 1 and 3 | `best = "ana"`, `lo = 4` |
| 4 | 5 | 4 | bana, anan, nana | no | `hi = 3` |

`lo > hi`, so the answer is **"ana"**.

### C. One pass with a depth counter (Remove Outermost Parentheses)

```python
def remove_outer(s):  # drop the outermost pair of every primitive "(...)"
    kept, depth = [], 0  # (1)
    for ch in s:
        if ch == "(":
            if depth > 0:  # (2)
                kept.append(ch)
            depth += 1  # (3)
        else:
            depth -= 1  # (4)
            if depth > 0:  # (5)
                kept.append(ch)
    return "".join(kept)  # (6)


assert remove_outer("(()())(())") == "()()()" and remove_outer("(())()") == "()"
assert remove_outer("(()())(())(()(()))") == "()()()()(())" and remove_outer("()()") == ""
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | A list for the output and one number for the position in the nesting | `depth` is all the state this needs. The list is joined once at the end because `+=` on a string in a loop is quadratic. |
| 2 | An opening bracket that is already inside another one is kept | The test comes **before** the increment: the outermost `(` is seen at depth 0 and skipped. |
| 3 | Step one level in | After the test, for the reason in line 2. |
| 4 | A closing bracket: step one level out first | The opposite order from an opener. Decrementing first makes the outermost `)` bring `depth` back to 0. |
| 5 | Keep it if it is still inside a bracket | The mirror image of line 2: the outer pair is exactly the opener seen at depth 0 and the closer that returns to depth 0. |
| 6 | Join the kept characters | |

Trace of `"(())()"`: the first `(` is seen at depth 0 and skipped (depth 1); the second is kept (depth 2); the first `)` drops the depth to 1 and is kept; the second `)` drops it to 0 and is skipped; the last pair is a primitive of its own, so both of its brackets are skipped. Result **"()"**.

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| What the table is run on | A: lines 1-7 | the needle (Find the Index of the First Occurrence); the string itself (Longest Happy Prefix: `s[:pi[-1]]`); `s + "#" + s[::-1]` (Shortest Palindrome: `pi[-1]` is the longest palindromic prefix of `s`); Sum of Scores of Built Strings uses the Z-function: for every start, how far the text matches the prefix |
| What a window is hashed from | B: lines 2, 4 | characters (Longest Duplicate Substring); numbers (Maximum Length of Repeated Subarray adds 1 to each value so a 0 still changes the hash); Repeated DNA Sequences packs 2 bits per letter under a mask, which is exact and needs no collision check |
| What the hash map keeps | B: lines 3, 5, 6 | start positions of one string; a set of the first array's hashes, with the second array streamed against it (Maximum Length of Repeated Subarray); the hashes common to every path, shortest path first (Longest Common Subpath) |
| Choosing the base | B: line 1 | a fixed `BASE` can be attacked with colliding inputs; Longest Common Subpath and Maximum Length of Repeated Subarray pick it at random |
| The one running number | C: lines 1-5 | the nesting depth: Maximum Nesting Depth keeps `best = max(best, depth)` after each `(`; String to Integer keeps the number so far and checks `result > (limit - digit) // 10` **before** multiplying by 10, to catch overflow |
| Scans that need no template | | Length of Last Word and Largest Odd Number walk from the end; Longest Common Prefix goes column by column; Palindromic Substrings uses Manacher: put `#` between the characters so every palindrome has odd length, and start each centre from its mirror inside the palindrome already known |

## Pitfalls

* Building strings with `+=` in a loop is O(n²) in Python; collect parts and `"".join`.
* `atoi`-style parsing: whitespace, sign, overflow clamping and stopping at the first non-digit are each a test case.
* Rolling hashes collide: use a large mod (or two) and confirm matches directly when it matters.

<!-- generated:ladder -->

### Problems, easiest first (20: 7 easy, 7 medium, 6 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 14 | [Longest Common Prefix](14.Longest_Common_Prefix.md) | Easy | strings, arrays | TI150 A2Z G169 | Review |
| 28 | [Find the Index of the First Occurrence in a String](28.Find_the_Index_of_the_First_Occurrence_in_a_String.md) | Easy | string-matching | TI150 A2Z | Review |
| 58 | [Length of Last Word](58.Length_of_Last_Word.md) | Easy | strings | TI150 | Review |
| 796 | [Rotate String](796.Rotate_String.md) | Easy | string-matching, strings | A2Z | Review |
| 1021 | [Remove Outermost Parentheses](1021.Remove_Outermost_Parentheses.md) | Easy | strings, counting | A2Z | Review |
| 1614 | [Maximum Nesting Depth of the Parentheses](1614.Maximum_Nesting_Depth_of_the_Parentheses.md) | Easy | strings, counting | A2Z | Review |
| 1903 | [Largest Odd Number in String](1903.Largest_Odd_Number_in_String.md) | Easy | strings, greedy | A2Z | Review |
| 8 | [String to Integer (atoi)](8.String_to_Integer_atoi.md) | Medium | strings, simulation | A2Z G169 | Review |
| 151 | [Reverse Words in a String](151.Reverse_Words_in_a_String.md) | Medium | strings, two-pointers | TI150 A2Z LC75 | Review |
| 187 | [Repeated DNA Sequences](187.Repeated_DNA_Sequences.md) | Medium | rolling-hash, bit-manipulation, hashing |  | Review |
| 451 | [Sort Characters By Frequency](451.Sort_Characters_By_Frequency.md) | Medium | bucket-sort, counting, strings | A2Z | Review |
| 647 | [Palindromic Substrings](647.Palindromic_Substrings.md) | Medium | palindromes, strings | N150 | Review |
| 718 | [Maximum Length of Repeated Subarray](718.Maximum_Length_of_Repeated_Subarray.md) | Medium | rolling-hash, binary-search-on-answer, dp-2d |  | Review |
| 1781 | [Sum of Beauty of All Substrings](1781.Sum_of_Beauty_of_All_Substrings.md) | Medium | strings, counting | A2Z | Review |
| 214 | [Shortest Palindrome](214.Shortest_Palindrome.md) | Hard | string-matching, palindromes | A2Z | Review |
| 1044 | [Longest Duplicate Substring](1044.Longest_Duplicate_Substring.md) | Hard | rolling-hash, string-matching, binary-search, hashing |  | Review |
| 1316 | [Distinct Echo Substrings](1316.Distinct_Echo_Substrings.md) | Hard | rolling-hash |  | Review |
| 1392 | [Longest Happy Prefix](1392.Longest_Happy_Prefix.md) | Hard | string-matching | A2Z | Review |
| 1923 | [Longest Common Subpath](1923.Longest_Common_Subpath.md) | Hard | rolling-hash, binary-search-on-answer |  | Review |
| 2223 | [Sum of Scores of Built Strings](2223.Sum_of_Scores_of_Built_Strings.md) | Hard | string-matching |  | Review |

### Same pattern, filed elsewhere (54)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 13 | [Roman to Integer](../Matrix_and_Simulation/13.Roman_to_Integer.md) | Easy | Matrix and Simulation | Review |
| 20 | [Valid Parentheses](../Stack/20.Valid_Parentheses.md) | Easy | Stack | Re-check |
| 67 | [Add Binary](../Bit_Manipulation/67.Add_Binary.md) | Easy | Bit Manipulation | Review |
| 125 | [Valid Palindrome](../Two_Pointers/125.Valid_Palindrome.md) | Easy | Two Pointers | Re-check |
| 205 | [Isomorphic Strings](../Arrays_and_Hashing/205.Isomorphic_Strings.md) | Easy | Arrays and Hashing | Review |
| 242 | [Valid Anagram](../Arrays_and_Hashing/242.Valid_Anagram.md) | Easy | Arrays and Hashing | Re-check |
| 290 | [Word Pattern](../Arrays_and_Hashing/290.Word_Pattern.md) | Easy | Arrays and Hashing | Review |
| 345 | [Reverse Vowels of a String](../Two_Pointers/345.Reverse_Vowels_of_a_String.md) | Easy | Two Pointers | Review |
| 383 | [Ransom Note](../Arrays_and_Hashing/383.Ransom_Note.md) | Easy | Arrays and Hashing | Re-check |
| 392 | [Is Subsequence](../Two_Pointers/392.Is_Subsequence.md) | Easy | Two Pointers | Review |
| 409 | [Longest Palindrome](../Arrays_and_Hashing/409.Longest_Palindrome.md) | Easy | Arrays and Hashing | Review |
| 844 | [Backspace String Compare](../Two_Pointers/844.Backspace_String_Compare.md) | Easy | Two Pointers | Review |
| 1071 | [Greatest Common Divisor of Strings](../Math/1071.Greatest_Common_Divisor_of_Strings.md) | Easy | Math | Review |
| 1768 | [Merge Strings Alternately](../Two_Pointers/1768.Merge_Strings_Alternately.md) | Easy | Two Pointers | Review |
| 3 | [Longest Substring Without Repeating Characters](../Sliding_Window/3.Longest_Substring_Without_Repeating_Characters.md) | Medium | Sliding Window | Review |
| 5 | [Longest Palindromic Substring](../Two_Pointers/5.Longest_Palindromic_Substring.md) | Medium | Two Pointers | Re-check |
| 6 | [Zigzag Conversion](../Matrix_and_Simulation/6.Zigzag_Conversion.md) | Medium | Matrix and Simulation | Review |
| 38 | [Count and Say](../Matrix_and_Simulation/38.Count_and_Say.md) | Medium | Matrix and Simulation | Re-check |
| 43 | [Multiply Strings](../Math/43.Multiply_Strings.md) | Medium | Math | Review |
| 49 | [Group Anagrams](../Arrays_and_Hashing/49.Group_Anagrams.md) | Medium | Arrays and Hashing | Review |
| 71 | [Simplify Path](../Stack/71.Simplify_Path.md) | Medium | Stack | Review |
| 97 | [Interleaving String](../DP_Grid_and_Strings/97.Interleaving_String.md) | Medium | DP Grid and Strings | Review |
| 131 | [Palindrome Partitioning](../Backtracking/131.Palindrome_Partitioning.md) | Medium | Backtracking | Review |
| 179 | [Largest Number](../Greedy/179.Largest_Number.md) | Medium | Greedy | Review |
| 227 | [Basic Calculator II](../Stack/227.Basic_Calculator_II.md) | Medium | Stack | Re-check |
| 271 | [Encode and Decode Strings](../Arrays_and_Hashing/271.Encode_and_Decode_Strings.md) | Medium | Arrays and Hashing | Review |
| 340 | [Longest Substring with At Most K Distinct Characters](../Sliding_Window/340.Longest_Substring_with_At_Most_K_Distinct_Characters.md) | Medium | Sliding Window | Review |
| 394 | [Decode String](../Stack/394.Decode_String.md) | Medium | Stack | Review |
| 424 | [Longest Repeating Character Replacement](../Sliding_Window/424.Longest_Repeating_Character_Replacement.md) | Medium | Sliding Window | Re-check |
| 433 | [Minimum Genetic Mutation](../Graphs/433.Minimum_Genetic_Mutation.md) | Medium | Graphs | Review |
| 438 | [Find All Anagrams in a String](../Sliding_Window/438.Find_All_Anagrams_in_a_String.md) | Medium | Sliding Window | Re-check |
| 443 | [String Compression](../Two_Pointers/443.String_Compression.md) | Medium | Two Pointers | Review |
| 516 | [Longest Palindromic Subsequence](../DP_Advanced/516.Longest_Palindromic_Subsequence.md) | Medium | DP Advanced | Review |
| 567 | [Permutation in String](../Sliding_Window/567.Permutation_in_String.md) | Medium | Sliding Window | Review |
| 678 | [Valid Parenthesis String](../Greedy/678.Valid_Parenthesis_String.md) | Medium | Greedy | Review |
| 1048 | [Longest String Chain](../DP/1048.Longest_String_Chain.md) | Medium | DP | Review |
| 1358 | [Number of Substrings Containing All Three Characters](../Sliding_Window/1358.Number_of_Substrings_Containing_All_Three_Characters.md) | Medium | Sliding Window | Review |
| 1456 | [Maximum Number of Vowels in a Substring of Given Length](../Sliding_Window/1456.Maximum_Number_of_Vowels_in_a_Substring_of_Given_Length.md) | Medium | Sliding Window | Review |
| 1657 | [Determine if Two Strings Are Close](../Arrays_and_Hashing/1657.Determine_if_Two_Strings_Are_Close.md) | Medium | Arrays and Hashing | Review |
| 2381 | [Shifting Letters II](../Prefix_Sum/2381.Shifting_Letters_II.md) | Medium | Prefix Sum | Review |
| 2390 | [Removing Stars From a String](../Stack/2390.Removing_Stars_From_a_String.md) | Medium | Stack | Review |
| 10 | [Regular Expression Matching](../DP_Grid_and_Strings/10.Regular_Expression_Matching.md) | Hard | DP Grid and Strings | Review |
| 30 | [Substring with Concatenation of All Words](../Sliding_Window/30.Substring_with_Concatenation_of_All_Words.md) | Hard | Sliding Window | Review |
| 32 | [Longest Valid Parentheses](../Stack/32.Longest_Valid_Parentheses.md) | Hard | Stack | Review |
| 68 | [Text Justification](../Matrix_and_Simulation/68.Text_Justification.md) | Hard | Matrix and Simulation | Review |
| 76 | [Minimum Window Substring](../Sliding_Window/76.Minimum_Window_Substring.md) | Hard | Sliding Window | Review |
| 132 | [Palindrome Partitioning II](../DP/132.Palindrome_Partitioning_II.md) | Hard | DP | Review |
| 224 | [Basic Calculator](../Stack/224.Basic_Calculator.md) | Hard | Stack | Review |
| 269 | [Alien Dictionary](../Graphs/269.Alien_Dictionary.md) | Hard | Graphs | Review |
| 282 | [Expression Add Operators](../Backtracking/282.Expression_Add_Operators.md) | Hard | Backtracking | Review |
| 297 | [Serialize and Deserialize Binary Tree](../Trees/297.Serialize_and_Deserialize_Binary_Tree.md) | Hard | Trees | Review |
| 336 | [Palindrome Pairs](../Trie/336.Palindrome_Pairs.md) | Hard | Trie | Review |
| 730 | [Count Different Palindromic Subsequences](../DP_Grid_and_Strings/730.Count_Different_Palindromic_Subsequences.md) | Hard | DP Grid and Strings | Review |
| 1312 | [Minimum Insertion Steps to Make a String Palindrome](../DP/1312.Minimum_Insertion_Steps_to_Make_a_String_Palindrome.md) | Hard | DP | Review |

<!-- /generated:ladder -->
