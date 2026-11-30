# Infosys SP / DSE Practice

Practice material for the Infosys Specialist Programmer (SP) and Digital Specialist Engineer (DSE) coding test:
ten mock tests, an offline judge that scores your own programs, a Python contest template, a chart for choosing
the approach from the constraints, the problems candidates reported from the 2026 in-person drives, and a map from
each topic to the notes in this repository.

The format below comes from candidate reports, not from an official Infosys document. Infosys publishes no pattern
and no cut-off, and the format changes between hiring cycles, so check the notice for your drive. Last updated on
30 Nov 2026 from reports on the in-person drives of 11 Oct to 29 Nov 2026.

## Exam format (2026 off-campus, in person)

* Four coding problems in three hours, labelled Easy, Medium, Hard and Complex, and nothing else: no MCQ,
  aptitude, pseudocode or SQL section. Three-problem papers (36 hidden test cases) were the online first round and
  older HackWithInfy tests. Some centres say "solve any three", but all four can be submitted.
* Each problem has 3 visible samples, which do not count, and 12 hidden test cases: 48 in all. Marks are per hidden
  case passed, and a correct brute force typically passes 3 to 9 of the 12 before it runs out of time.
* The numbering is only a rough guide to difficulty: candidates found Q3 easier than Q2, or spent two hours on Q4
  while an easier problem sat unread. Every statement is a long story. Even the Easy one runs three or four
  paragraphs, and one candidate needed 40 minutes just to work out its rules.
* Candidates in the same slot and room get different sets (five or more per slot), but some problems repeat across
  centres on the same day, and the same pattern families come back from drive to drive.
* The test runs on Infosys's Wingspan assessment platform on the lab's desktops. Languages: C, C++, Java,
  Python 3 and JavaScript. Each problem comes with a function signature and pre-written input code, which has been
  wrong (see the Python notes). Expect no autocomplete, and expect pasting from outside the editor to be blocked.
* Each problem can be submitted more than once. Whether the best or the last submission counts is not known.
* Hall rules: a printed admit card and a government photo ID; no phone, watch or calculator; stationery allowed.
  Switching away from the test window is logged as a violation, and login closes 15 minutes after the start.
* Clearing the test leads to an in-person interview: two easy-to-medium problems coded live on Wingspan (solve at
  least one), then SQL (top N per group with `DENSE_RANK`, joins), OOP, OS and DBMS, and your projects. See
  [Interview_Prep](../Interview_Prep/README.md).

| Slot | Difficulty | Topics reported in 2026 | Examples from the drives |
|---|---|---|---|
| Q1 | Easy | Greedy with sorting, ceiling division and cost arithmetic, simulation | Seat couples and singles at tables; buy paint in cans or buckets; deepest folder after `cd` commands |
| Q2 | Medium | Prefix sums from both ends, greedy with a heap, interval sweeps, 1-D DP | K cards from the ends, at most R from the right; fire stabilisers when strain passes a limit; count tilings |
| Q3 | Hard | DP whose state also tracks a run length, colour, gear or fatigue; modified knapsack; subsequence DP | Choose gears for a ride; stack trophies with at most K of one colour in a row; a multi-day shopping knapsack |
| Q4 | Complex | Interval DP, graph or tree plus DP, game theory | Fold paper at minimum cost; jump across stones under a colour rule; a Sprague–Grundy game |

Across the problems reported from the October and November drives, DP was about 43% and greedy about a
third: together about three quarters. Half of the DP was 1-D DP with a small extra state (a tiling rule, a run
limit, a colour, fatigue, a gear), not a textbook problem. Segment and Fenwick trees, DSU, digit DP and bit tricks
appear in no report, and tree or bitmask DP in at most a couple. Compilations of the same reports disagree by a few points, so read these
as rough weights, not exact shares.

### Scores that got an interview call

Self-reported by candidates, out of 48, September to November 2026:

| Total | Per problem | Outcome |
|---|---|---|
| 15 | 11, 4 | Rejected |
| 16 | 12, 2, 2, 0 | Interview |
| 18 | 12, 3, 3, 0 | Interview |
| 19 | 12, 3, 2, 2 | SP L1 offer |
| 20 | 12, 4, 3, 1 | Interview |
| 24 | 12, 12, 0, 0 | SP L1 offer |
| 27 | 10, 11, 6, 0 | Interview |

In this table every shortlisted total below 24 includes one full 12/12, and 15 without one was rejected. So the first goal is one
problem fully solved, the second is partial marks on the others, and 24 or more (two full solves, or one plus two
strong partials) is a safe margin. The role (DSE, or SP L1, L2 or L3) is decided after the interview. One on-campus
dataset put DSE at 19 to 22, SP L1 at 23 to 26, L2 at 27 to 30 and L3 at 31 and above, and shortlist bars move with
how the rest of the centre scored.

### Spending the three hours

| Minutes | Do |
|---|---|
| 0–10 | Read all four statements, constraints first, and pick the one you can solve fully. |
| 10–60 | Solve it to 12/12. |
| 60–105 | Submit a brute force for two of the others to bank their small hidden cases. |
| 105–170 | Optimise whichever partial is closest to passing everything. |
| 170–180 | Check that every problem has a submission that passes its samples. |

## Problems reported from the 2026 drives

Paraphrased from candidates' recollections, which are often incomplete. Sets differ per candidate, so you will not
get these exact problems, but the patterns repeat. Where no close LeetCode problem exists, solve it from the line
below.

| Reported problem | Drive | Practise with |
|---|---|---|
| Take exactly K cards from the two ends of a row, at most R from the right; maximise the sum | 22 Nov, 4 centres | [1423](../Sliding_Window/1423.Maximum_Points_You_Can_Obtain_from_Cards.md) |
| Cut strips into flags of exact length L with at most K cuts (no joining); maximise the flags | 22 Nov, 3 centres | none close: solve it from the line |
| Pick L speakers (rating, topic) with at most K per topic; maximise the total rating | 22 Nov, 2 centres | [1090](https://leetcode.com/problems/largest-values-from-labels/) |
| Tile a 2 × N board with dominoes and single squares, no two squares sharing an edge; count mod 10⁹ + 7 | 22 Nov, 2 centres | [790](../DP/790.Domino_and_Tromino_Tiling.md), [1411](../DP_Advanced/1411.Number_of_Ways_to_Paint_N_3_Grid.md) |
| Seat c couples (kept together) and s singles at tables of T seats; minimum tables, or -1 | 22 Nov | none close: ceiling division |
| Paint rooms needing x litres each from 1-litre cans or S-litre buckets, nothing carried over; minimum cost | 22 Nov | none close: compare the cases per room |
| Ride N segments in gears 1 to G, each gear with its own cost, switching costs s per gear step; minimum cost | 22 Nov | [Ninja's Training](../DP_Classics/DP07.Ninjas_Training.md), [1473](https://leetcode.com/problems/paint-house-iii/) |
| Guards on towers in a circle, each covering two towers either side; minimum cost to cover all | 22 Nov | [213](../DP/213.House_Robber_II.md) |
| Watch shows with at least D days between picks; maximise the value | 22 Nov | [2140](https://leetcode.com/problems/solving-questions-with-brainpower/), [198](../DP/198.House_Robber.md) |
| Load items onto two ships of capacities C1 and C2 with a weight-difference limit | 22 Nov | [Minimum Subset Sum Difference](../DP_Classics/DP16.Minimum_Subset_Sum_Difference.md), [1049](https://leetcode.com/problems/last-stone-weight-ii/) |
| Each module adds strain; past a limit, fire the largest stabiliser unlocked so far; minimum firings, or -1 | 29 Nov, 2 sets | [502](../Greedy/502.IPO.md), [871](https://leetcode.com/problems/minimum-number-of-refueling-stops/) |
| Pair riders on tandem bikes: one licensed captain, at most d heavier than the partner; maximise the pairs | 29 Nov | [455](../Greedy/455.Assign_Cookies.md), [881](https://leetcode.com/problems/boats-to-save-people/) |
| Tile a hallway of length L with 1 m and 3 m tiles, every 3 m tile next to a 1 m tile; count the ways | 29 Nov | [790](../DP/790.Domino_and_Tromino_Tiling.md), [552](../DP_Advanced/552.Student_Attendance_Record_II.md) |
| Binary strings of length N with no 000 inside (ends allowed), counted by their number of adjacent 1-pairs | 29 Nov | [552](../DP_Advanced/552.Student_Attendance_Record_II.md), [600](../DP_Advanced/600.Non-negative_Integers_without_Consecutive_Ones.md) |
| Signal i is jammed by any frequency in [A_i, B_i], at most K signals per frequency; maximise the jammed | 29 Nov | [1353](https://leetcode.com/problems/maximum-number-of-events-that-can-be-attended/), [1851](../Intervals/1851.Minimum_Interval_to_Include_Each_Query.md) |
| Keep trophies in order with at most K of one colour in a row; maximise the value | 29 Nov | [Ninja's Training](../DP_Classics/DP07.Ninjas_Training.md), [552](../DP_Advanced/552.Student_Attendance_Record_II.md) |
| Count the common substrings of two strings | 29 Nov | [718](../Strings/718.Maximum_Length_of_Repeated_Subarray.md), [Longest Common Substring](../DP_Classics/DP27.Longest_Common_Substring.md) |
| Fold a strip of weighted segments into one stack at minimum cost (Q4) | 29 Nov | [1547](../DP/1547.Minimum_Cost_to_Cut_a_Stick.md), [1000](https://leetcode.com/problems/minimum-cost-to-merge-stones/) |
| Count subsequences of length M whose index gaps stay within a limit | 29 Nov | [300](../DP/300.Longest_Increasing_Subsequence.md), [2407](../Range_Queries/2407.Longest_Increasing_Subsequence_II.md) |
| A Sprague–Grundy game (Q4) | 22 Nov | [292](../Math/292.Nim_Game.md), [1406](../Math/1406.Stone_Game_III.md), [Coin Piles](Mock_Test_5/Q1_Easy_Coin_Piles.md) |
| Deepest folder after commands `./` (stay), `/name` (one level down), `~/` (back to the top) | 25 Oct, 3 reports | [1614](../Strings/1614.Maximum_Nesting_Depth_of_the_Parentheses.md), [71](../Stack/71.Simplify_Path.md) |
| Longest palindromic subsequence allowing one mismatched pair | 25 Oct | [516](../DP_Advanced/516.Longest_Palindromic_Subsequence.md), [3472](https://leetcode.com/problems/longest-palindromic-subsequence-after-at-most-k-operations/) |
| Place k dustbins at approved houses to minimise the largest walk to one | 12 Nov | [1011](../Binary_Search/1011.Capacity_To_Ship_Packages_Within_D_Days.md), [1552](https://leetcode.com/problems/magnetic-force-between-two-balls/) |
| A star player scores less each match from fatigue; up to R rests, each scoring the substitute's points and cutting fatigue | 12 Nov | [Ninja's Training](../DP_Classics/DP07.Ninjas_Training.md), [CF 1195C](https://codeforces.com/problemset/problem/1195/C) |
| Every dish in a small or a big container, total weight at most C; maximise satisfaction, or -1 | 12 Nov | [0/1 Knapsack](../DP_Classics/DP19.Zero_One_Knapsack.md) |

## Mock tests

Every problem reads standard input and writes to standard output and has constraints that force the intended complexity. The problem files contain only the statement. Each one's brute force (partial score) and optimized solution, checked against each other on random inputs, are in that mock's `solutions/` folder.

The mocks have three problems each and were written before the 2026 in-person reports. Their hard problems lean
on topics those reports never show (segment and Fenwick trees, digit DP, SCCs, articulation points), so use them for timing, reading
constraints and banking partial marks, and use the reported problems above for the topics.

| Mock | Q1 (easy) | Q2 (medium) | Q3 (hard) |
|---|---|---|---|
| 1 | [Festival Pairs](Mock_Test_1/Q1_Easy_Festival_Pairs.md) | [Lucky Subsets](Mock_Test_1/Q2_Medium_Lucky_Subsets.md) | [Stock Ticker Queries](Mock_Test_1/Q3_Hard_Stock_Ticker_Queries.md) |
| 2 | [Server Rack Shuffle](Mock_Test_2/Q1_Easy_Server_Rack_Shuffle.md) | [Toll Pass](Mock_Test_2/Q2_Medium_Toll_Pass.md) | [Treasure Route](Mock_Test_2/Q3_Hard_Treasure_Route.md) |
| 3 | [Special Numbers](Mock_Test_3/Q1_Easy_Special_Numbers.md) | [Factory Output](Mock_Test_3/Q2_Medium_Factory_Output.md) | [Smooth Numbers](Mock_Test_3/Q3_Hard_Smooth_Numbers.md) |
| 4 | [Balanced Segments](Mock_Test_4/Q1_Easy_Balanced_Segments.md) | [Rival Teams](Mock_Test_4/Q2_Medium_Rival_Teams.md) | [Gold Roads](Mock_Test_4/Q3_Hard_Gold_Roads.md) |
| 5 | [Coin Piles](Mock_Test_5/Q1_Easy_Coin_Piles.md) | [Price Spread](Mock_Test_5/Q2_Medium_Price_Spread.md) | [Critical Routers](Mock_Test_5/Q3_Hard_Critical_Routers.md) |
| 6 | [Festival Lamps](Mock_Test_6/Q1_Easy_Festival_Lamps.md) | [Stair Climber](Mock_Test_6/Q2_Medium_Stair_Climber.md) | [Rising Streaks](Mock_Test_6/Q3_Hard_Rising_Streaks.md) |
| 7 | [Signal Boost](Mock_Test_7/Q1_Easy_Signal_Boost.md) | [Price Volatility](Mock_Test_7/Q2_Medium_Price_Volatility.md) | [Lantern Paths](Mock_Test_7/Q3_Hard_Lantern_Paths.md) |
| 8 | [Ferry Seats](Mock_Test_8/Q1_Easy_Ferry_Seats.md) | [Island Hopping](Mock_Test_8/Q2_Medium_Island_Hopping.md) | [Office Network](Mock_Test_8/Q3_Hard_Office_Network.md) |
| 9 | [Even Streak](Mock_Test_9/Q1_Easy_Even_Streak.md) | [Exam Hall](Mock_Test_9/Q2_Medium_Exam_Hall.md) | [Gem Splitter](Mock_Test_9/Q3_Hard_Gem_Splitter.md) |
| 10 | [Tray Stack](Mock_Test_10/Q1_Easy_Tray_Stack.md) | [Club Merge](Mock_Test_10/Q2_Medium_Club_Merge.md) | [Freight Limits](Mock_Test_10/Q3_Hard_Freight_Limits.md) |

Mocks 8 to 10 are held out. Random papers never use them. Leave them unopened, including their separate spoiler block below, until the week before the exam. Then sit `python tools/judge/paper.py --final` once, under a 3-hour timer. It is the only paper that tells you how you would do on problems you have never seen.

<details>
<summary>Topic of each question (spoilers: spotting the pattern is part of the test)</summary>

| Mock | Q1 | Q2 | Q3 |
|---|---|---|---|
| 1 | hashing on remainders | DP over remainders, mod | segment tree, custom merge |
| 2 | circular sliding window | Dijkstra on states | BFS + bitmask DP |
| 3 | sieve, divisors | binary search on answer | digit DP, mod |
| 4 | prefix sum + hashing | bipartite + subset-sum DP | SCC condensation + DAG DP |
| 5 | Sprague–Grundy | sparse table | articulation points |
| 6 | inclusion–exclusion | matrix exponentiation | DP + Fenwick tree |
| 7 | difference array | monotonic stack, contribution technique | nCr mod p + DP over obstacles |

</details>

<details>
<summary>Topics of the held-out mocks 8-10 (open only after sitting <code>paper.py --final</code>)</summary>

| Mock | Q1 | Q2 | Q3 |
|---|---|---|---|
| 8 | greedy two pointers | 0-1 BFS | rerooting DP on a weighted tree |
| 9 | sliding window | binary search on answer | meet-in-the-middle knapsack |
| 10 | stack with running max | union-find with sizes | binary lifting, path maximum |

</details>

### Judging your own code

```bash
python tools/judge/judge.py M1Q2 my_q2.py   # samples + 50 random tests + max-size tests, scored /100
python tools/judge/judge.py --list          # every problem key
python tools/judge/paper.py                 # random paper: one Easy, Medium, Hard from three different mocks 1-7
python tools/judge/paper.py --final         # the held-out mocks 8-10: sit it once, in the last week
```

The judge compares your program with the reference solution. Small tests (the samples plus random ones) are worth 50 points and the max-constraint tests 50, so a correct brute force scores about half, as in the real exam. The time limit on large tests is 3× the reference's own time on your machine (at least 2 s), so it adjusts to how fast your computer is. A failing small test prints its input, the expected output and your output. Every run prints its seed; rerun with `--seed N` to reproduce a failure.

To sit a mock:

1. Run `python tools/judge/paper.py`, or pick a mock. A paper has three problems and the real test four, so either
   add a fourth from the reported problems above and keep three hours, or give the paper 2 h 15 min (45 minutes a
   problem). Use no notes.
2. Follow [Spending the three hours](#spending-the-three-hours): read everything, solve the surest problem fully,
   bank brute forces on the others, then optimise.
3. Judge every answer, then read the `solutions/` file. Mark a problem solved only when you can re-code the optimized version unaided and it scores 100.

Know the input, binary-search-on-answer and recursion-fallback parts of
[Python_Contest_Template.md](Python_Contest_Template.md) by heart. Its sieve, nCr mod p, DSU, Dijkstra, Fenwick and
segment-tree blocks matter less for the 2026 in-person test.

## Choosing an approach

Read the constraints before the story. The largest input size tells you the complexity the setter intends, and
that narrows the technique to a few choices. Setters size inputs for about 10⁸ simple steps a second (C++); Python
manages roughly 10⁷, so near the top of a bucket use the fast idioms in the Python notes below.

```mermaid
flowchart LR
    N{"Largest n in<br>the constraints"}
    N -->|"≤ 10"| A["O(n!)<br>backtracking"]
    N -->|"≤ 20"| B["O(2ⁿ · n)<br>bitmask DP"]
    N -->|"≤ 40"| C["O(2^(n/2))<br>meet in the<br>middle"]
    N -->|"≤ 500"| D["O(n³)<br>interval DP,<br>Floyd-Warshall"]
    N -->|"≤ 5000"| E["O(n²)<br>2-D DP: LCS,<br>edit distance,<br>knapsack"]
    N -->|"≤ 10⁶"| F["O(n log n)<br>sort, heap,<br>binary search,<br>segment tree,<br>Dijkstra, DSU"]
    N -->|"≤ 10⁷"| G["O(n)<br>prefix sums,<br>two pointers,<br>sliding window"]
    N -->|"≤ 10¹²"| R["O(√n)<br>divisors, trial<br>division"]
    N -->|"up to 10¹⁸"| H["O(log n)<br>fast power,<br>matrix power,<br>digit DP, math"]
```

Check the other numbers too: n ≤ 100 with a sum or capacity up to 10⁵ means a DP over sums (knapsack), and an
answer taken modulo 10⁹ + 7 is a count or a sum too large to build one item at a time, so compute it with DP or a
formula (the statement says which of the two it is). Within a bucket, the wording of the
statement usually picks the technique. The first four rows are the shapes the 2026 in-person problems took most:

| The statement asks | Try | Start with |
|---|---|---|
| Count or optimise a sequence under a rule about runs, colours or neighbours | State DP: one dimension per thing the rule must remember | [552](../DP_Advanced/552.Student_Attendance_Record_II.md), [Ninja's Training](../DP_Classics/DP07.Ninjas_Training.md), [790](../DP/790.Domino_and_Tromino_Tiling.md) |
| Go through items in order and, when a limit breaks, use the biggest option seen so far | Greedy with a max-heap (`heapq` on negated values) | [502](../Greedy/502.IPO.md), [630](../Greedy/630.Course_Schedule_III.md) |
| Take k items from the two ends of a row | Prefix sums from both ends | [1423](../Sliding_Window/1423.Maximum_Points_You_Can_Obtain_from_Cards.md) |
| Pair items up under a size or weight limit | Sort, then two pointers | [455](../Greedy/455.Assign_Cookies.md) |
| Count the ways, answer modulo 10⁹ + 7 | Counting DP; nCr mod p for arrangements | [DP 17](../DP_Classics/DP17.Count_Subsets_with_Sum_K.md), [2400](../Math/2400.Number_of_Ways_to_Reach_a_Position_After_Exactly_k_Steps.md) |
| Pick a subset whose sum or weight stays within a limit | Knapsack DP over sums | [DP 19](../DP_Classics/DP19.Zero_One_Knapsack.md), [416](../DP_Knapsack/416.Partition_Equal_Subset_Sum.md) |
| Minimise the largest part, or maximise the smallest | Binary search on the answer with a greedy check | [410](../Binary_Search/410.Split_Array_Largest_Sum.md), [1011](../Binary_Search/1011.Capacity_To_Ship_Packages_Within_D_Days.md) |
| Many range queries, with updates between them | Fenwick or segment tree; with no updates, prefix sums or a sparse table | [307](../Range_Queries/307.Range_Sum_Query_Mutable.md), [304](../Prefix_Sum/304.Range_Sum_Query_2D_Immutable.md) |
| Cheapest or shortest route | BFS for equal weights, 0-1 BFS for weights 0 and 1, Dijkstra for non-negative weights, Bellman-Ford for at most k edges | [994](../Graphs/994.Rotting_Oranges.md), [1368](../Graph_Shortest_Path/1368.Minimum_Cost_to_Make_at_Least_One_Valid_Path_in_a_Grid.md), [743](../Graph_Shortest_Path/743.Network_Delay_Time.md), [787](../Graph_Shortest_Path/787.Cheapest_Flights_Within_K_Stops.md) |
| Tasks with prerequisites, or groups that merge | Topological sort; union-find (DSU) | [207](../Graphs/207.Course_Schedule.md), [684](../Graph_Advanced/684.Redundant_Connection.md) |
| Which single road or router disconnects the network | Bridges and articulation points (Tarjan) | [1192](../Graph_Advanced/1192.Critical_Connections_in_a_Network.md) |
| Paths or ancestors in a tree | LCA with binary lifting; for an answer at every root, rerooting DP | [1483](../Trees/1483.Kth_Ancestor_of_a_Tree_Node.md), [834](../DP_Advanced/834.Sum_of_Distances_in_Tree.md) |
| The best order to merge or split a range | Interval DP | [DP 48](../DP_Classics/DP48.Matrix_Chain_Multiplication.md), [312](../DP_Advanced/312.Burst_Balloons.md) |
| Count the numbers in a range with a digit property | Digit DP | [233](../DP_Advanced/233.Number_of_Digit_One.md), [902](../DP_Advanced/902.Numbers_At_Most_N_Given_Digit_Set.md) |
| Nearest smaller or greater element, a sum over all subarrays | Monotonic stack | [84](../Stack/84.Largest_Rectangle_in_Histogram.md), [907](../Stack/907.Sum_of_Subarray_Minimums.md) |
| Find a pattern in a text, or a repeated substring | KMP, Z-function, rolling hash | [28](../Strings/28.Find_the_Index_of_the_First_Occurrence_in_a_String.md), [1044](../Strings/1044.Longest_Duplicate_Substring.md) |

If nothing fits after ten minutes, write the brute force for the small tests first (about half the marks), then
optimise it.

## Topic map

The table picks the most exam-relevant problems per topic, ordered by how often the topic came up in the October
and November 2026 in-person reports: High (about a third of all problems or more), Medium (several problems), Low
(one or two) and None (no report). For the full set, work through [SHEETS.md](../SHEETS.md) topic by topic and drill daily with `python tools/review.py`. For DP lecture by lecture, follow [DP_Classics](../DP_Classics/README.md).

| Topic | 2026 | Slot | Problems |
|---|---|---|---|
| DP: 1-D and state machines (take or skip, runs, colours, tiling) | High | Q2–Q4 | [70](../DP/70.Climbing_Stairs.md), [746](../DP/746.Min_Cost_Climbing_Stairs.md), [198](../DP/198.House_Robber.md), [213](../DP/213.House_Robber_II.md), [Frog Jump](../DP_Classics/DP03.Frog_Jump.md), [Frog Jump with K Distances](../DP_Classics/DP04.Frog_Jump_with_K_Distances.md), [Ninja's Training](../DP_Classics/DP07.Ninjas_Training.md), [309](../DP/309.Best_Time_to_Buy_and_Sell_Stock_with_Cooldown.md), [714](../DP/714.Best_Time_to_Buy_and_Sell_Stock_with_Transaction_Fee.md), [91](../DP/91.Decode_Ways.md), [1696](../DP/1696.Jump_Game_VI.md), [790](../DP/790.Domino_and_Tromino_Tiling.md), [552](../DP_Advanced/552.Student_Attendance_Record_II.md), [600](../DP_Advanced/600.Non-negative_Integers_without_Consecutive_Ones.md), [1220](../DP_Advanced/1220.Count_Vowels_Permutation.md), [1411](../DP_Advanced/1411.Number_of_Ways_to_Paint_N_3_Grid.md); no note yet: [2140](https://leetcode.com/problems/solving-questions-with-brainpower/), [801](https://leetcode.com/problems/minimum-swaps-to-make-sequences-increasing/), [1473](https://leetcode.com/problems/paint-house-iii/) |
| Greedy with sorting and two pointers | High | Q1–Q2 | [455](../Greedy/455.Assign_Cookies.md), [135](../Greedy/135.Candy.md), [763](../Greedy/763.Partition_Labels.md), [846](../Greedy/846.Hand_of_Straights.md), [55](../Greedy/55.Jump_Game.md), [45](../Greedy/45.Jump_Game_II.md), [134](../Greedy/134.Gas_Station.md), [435](../Intervals/435.Non-overlapping_Intervals.md), [452](../Intervals/452.Minimum_Number_of_Arrows_to_Burst_Balloons.md); no note yet: [881](https://leetcode.com/problems/boats-to-save-people/), [1090](https://leetcode.com/problems/largest-values-from-labels/) |
| Greedy with heaps and interval sweeps | High | Q2–Q3 | [502](../Greedy/502.IPO.md), [630](../Greedy/630.Course_Schedule_III.md), [621](../Greedy/621.Task_Scheduler.md), [1046](../Top_K_Elements/1046.Last_Stone_Weight.md), [2542](../Top_K_Elements/2542.Maximum_Subsequence_Score.md), [253](../Intervals/253.Meeting_Rooms_II.md), [1851](../Intervals/1851.Minimum_Interval_to_Include_Each_Query.md), [1094](../Prefix_Sum/1094.Car_Pooling.md); no note yet: [871](https://leetcode.com/problems/minimum-number-of-refueling-stops/), [1353](https://leetcode.com/problems/maximum-number-of-events-that-can-be-attended/) |
| Sliding window and two pointers | Medium (the most repeated problem) | Q1–Q2 | [1423](../Sliding_Window/1423.Maximum_Points_You_Can_Obtain_from_Cards.md), [76](../Sliding_Window/76.Minimum_Window_Substring.md), [239](../Sliding_Window/239.Sliding_Window_Maximum.md), [42](../Stack/42.Trapping_Rain_Water.md), [Server Rack Shuffle](Mock_Test_2/Q1_Easy_Server_Rack_Shuffle.md) |
| DP: knapsack and partitions | Medium | Q3 | [322](../DP_Knapsack/322.Coin_Change.md), [518](../DP_Knapsack/518.Coin_Change_II.md), [416](../DP_Knapsack/416.Partition_Equal_Subset_Sum.md), [494](../DP_Knapsack/494.Target_Sum.md), [1155](../DP_Knapsack/1155.Number_of_Dice_Rolls_With_Target_Sum.md), [0/1 Knapsack](../DP_Classics/DP19.Zero_One_Knapsack.md), [Unbounded Knapsack](../DP_Classics/DP23.Unbounded_Knapsack.md), [Count Subsets with Sum K](../DP_Classics/DP17.Count_Subsets_with_Sum_K.md), [Minimum Subset Sum Difference](../DP_Classics/DP16.Minimum_Subset_Sum_Difference.md), [Lucky Subsets](Mock_Test_1/Q2_Medium_Lucky_Subsets.md); no note yet: [1049](https://leetcode.com/problems/last-stone-weight-ii/) |
| DP: strings, LCS, LIS, palindromes | Medium | Q3–Q4 | [1143](../DP_Grid_and_Strings/1143.Longest_Common_Subsequence.md), [72](../DP_Grid_and_Strings/72.Edit_Distance.md), [115](../DP_Grid_and_Strings/115.Distinct_Subsequences.md), [718](../Strings/718.Maximum_Length_of_Repeated_Subarray.md), [Longest Common Substring](../DP_Classics/DP27.Longest_Common_Substring.md), [516](../DP_Advanced/516.Longest_Palindromic_Subsequence.md), [1312](../DP/1312.Minimum_Insertion_Steps_to_Make_a_String_Palindrome.md), [300](../DP/300.Longest_Increasing_Subsequence.md), [354](../DP/354.Russian_Doll_Envelopes.md), [2407](../Range_Queries/2407.Longest_Increasing_Subsequence_II.md), [1235](../DP/1235.Maximum_Profit_in_Job_Scheduling.md) |
| Simulation, stacks and story problems | Medium | Q1 | [1614](../Strings/1614.Maximum_Nesting_Depth_of_the_Parentheses.md), [71](../Stack/71.Simplify_Path.md), [735](../Stack/735.Asteroid_Collision.md), [2390](../Stack/2390.Removing_Stars_From_a_String.md), [443](../Two_Pointers/443.String_Compression.md), [860](../Greedy/860.Lemonade_Change.md), [289](../Matrix_and_Simulation/289.Game_of_Life.md); no note yet: [1209](https://leetcode.com/problems/remove-all-adjacent-duplicates-in-string-ii/) |
| Hashing and prefix sums | Low | Q1 | [1](../Arrays_and_Hashing/1.Two_Sum.md), [560](../Prefix_Sum/560.Subarray_Sum_Equals_K.md), [304](../Prefix_Sum/304.Range_Sum_Query_2D_Immutable.md), [Festival Pairs](Mock_Test_1/Q1_Easy_Festival_Pairs.md), [Balanced Segments](Mock_Test_4/Q1_Easy_Balanced_Segments.md) |
| DP: interval | Low | Q4 | [Matrix Chain Multiplication](../DP_Classics/DP48.Matrix_Chain_Multiplication.md), [Boolean Parenthesization](../DP_Classics/DP52.Evaluate_Boolean_Expression_to_True.md), [312](../DP_Advanced/312.Burst_Balloons.md), [1547](../DP/1547.Minimum_Cost_to_Cut_a_Stick.md), [1039](../DP_Advanced/1039.Minimum_Score_Triangulation_of_Polygon.md), [664](../DP_Advanced/664.Strange_Printer.md) |
| DP: grids | Low | Q3 | [62](../DP_Grid_and_Strings/62.Unique_Paths.md), [64](../DP_Grid_and_Strings/64.Minimum_Path_Sum.md), [329](../DP_Grid_and_Strings/329.Longest_Increasing_Path_in_a_Matrix.md) |
| Binary search on the answer | Low | Q2 | [875](../Binary_Search/875.Koko_Eating_Bananas.md), [1011](../Binary_Search/1011.Capacity_To_Ship_Packages_Within_D_Days.md), [410](../Binary_Search/410.Split_Array_Largest_Sum.md), [1201](../Binary_Search/1201.Ugly_Number_III.md), [Factory Output](Mock_Test_3/Q2_Medium_Factory_Output.md), [878](../Binary_Search/878.Nth_Magical_Number.md) |
| Game theory | Low | Q4 | [292](../Math/292.Nim_Game.md), [1406](../Math/1406.Stone_Game_III.md), [Coin Piles](Mock_Test_5/Q1_Easy_Coin_Piles.md) |
| Number theory and modular arithmetic | Low | Q1–Q3 | [204](../Math/204.Count_Primes.md), [372](../Math/372.Super_Pow.md), [1922](../Math/1922.Count_Good_Numbers.md), [2521](../Math/2521.Distinct_Prime_Factors_of_Product_of_Array.md), [1359](../Math/1359.Count_All_Valid_Pickup_and_Delivery_Options.md), [Special Numbers](Mock_Test_3/Q1_Easy_Special_Numbers.md), [96](../Math/96.Unique_Binary_Search_Trees.md), [Festival Lamps](Mock_Test_6/Q1_Easy_Festival_Lamps.md), [2400](../Math/2400.Number_of_Ways_to_Reach_a_Position_After_Exactly_k_Steps.md) (nCr mod p), [1569](../Math/1569.Number_of_Ways_to_Reorder_Array_to_Get_Same_BST.md) |
| Graphs: BFS, bipartite and shortest paths | Low (also asked in interviews) | Q3–Q4 | [200](../Graphs/200.Number_of_Islands.md), [994](../Graphs/994.Rotting_Oranges.md), [542](../Graphs/542.01_Matrix.md), [127](../Graphs/127.Word_Ladder.md), [743](../Graph_Shortest_Path/743.Network_Delay_Time.md), [787](../Graph_Shortest_Path/787.Cheapest_Flights_Within_K_Stops.md), [1631](../Graph_Shortest_Path/1631.Path_With_Minimum_Effort.md), [1368](../Graph_Shortest_Path/1368.Minimum_Cost_to_Make_at_Least_One_Valid_Path_in_a_Grid.md), [1334](../Graph_Shortest_Path/1334.Find_the_City_With_the_Smallest_Number_of_Neighbors_at_a_Threshold_Distance.md), [Toll Pass](Mock_Test_2/Q2_Medium_Toll_Pass.md), [785](../Graphs/785.Is_Graph_Bipartite.md), [886](../Graphs/886.Possible_Bipartition.md), [Rival Teams](Mock_Test_4/Q2_Medium_Rival_Teams.md); no note yet: [1129](https://leetcode.com/problems/shortest-path-with-alternating-colors/) |
| DP: bitmask, digit and trees | Low (tree DP; digit DP none) | Q3 | [698](../DP_Advanced/698.Partition_to_K_Equal_Sum_Subsets.md), [847](../DP_Advanced/847.Shortest_Path_Visiting_All_Nodes.md), [1986](../DP_Advanced/1986.Minimum_Number_of_Work_Sessions_to_Finish_the_Tasks.md), [233](../DP_Advanced/233.Number_of_Digit_One.md), [902](../DP_Advanced/902.Numbers_At_Most_N_Given_Digit_Set.md), [337](../DP_Advanced/337.House_Robber_III.md), [968](../DP_Advanced/968.Binary_Tree_Cameras.md), [834](../DP_Advanced/834.Sum_of_Distances_in_Tree.md) (rerooting), [2581](../DP_Advanced/2581.Count_Number_of_Possible_Root_Nodes.md), [124](../Trees/124.Binary_Tree_Maximum_Path_Sum.md), [Treasure Route](Mock_Test_2/Q3_Hard_Treasure_Route.md), [Smooth Numbers](Mock_Test_3/Q3_Hard_Smooth_Numbers.md) |
| Difference array and sweep line | None | Q1–Q3 | [1094](../Prefix_Sum/1094.Car_Pooling.md), [2381](../Prefix_Sum/2381.Shifting_Letters_II.md), [2251](../Intervals/2251.Number_of_Flowers_in_Full_Bloom.md) |
| DP: matrix exponentiation | None | Q2–Q3 | [935](../DP_Advanced/935.Knight_Dialer.md), [1220](../DP_Advanced/1220.Count_Vowels_Permutation.md), [Stair Climber](Mock_Test_6/Q2_Medium_Stair_Climber.md) |
| Graphs: topo sort, DSU, MST, SCC, bridges, cut vertices | None | Q2–Q3 | [207](../Graphs/207.Course_Schedule.md), [210](../Graphs/210.Course_Schedule_II.md), [1857](../Graphs/1857.Largest_Color_Value_in_a_Directed_Graph.md), [684](../Graph_Advanced/684.Redundant_Connection.md), [1319](../Graph_Advanced/1319.Number_of_Operations_to_Make_Network_Connected.md), [1584](../Graph_Advanced/1584.Min_Cost_to_Connect_All_Points.md), [1192](../Graph_Advanced/1192.Critical_Connections_in_a_Network.md), [Gold Roads](Mock_Test_4/Q3_Hard_Gold_Roads.md), [Critical Routers](Mock_Test_5/Q3_Hard_Critical_Routers.md) |
| Segment tree, Fenwick tree and sparse table | None | Q3 | [307](../Range_Queries/307.Range_Sum_Query_Mutable.md), [699](../Range_Queries/699.Falling_Squares.md), [2407](../Range_Queries/2407.Longest_Increasing_Subsequence_II.md), [315](../Range_Queries/315.Count_of_Smaller_Numbers_After_Self.md), [493](../Range_Queries/493.Reverse_Pairs.md), [327](../Range_Queries/327.Count_of_Range_Sum.md), [1649](../Range_Queries/1649.Create_Sorted_Array_through_Instructions.md), [Stock Ticker Queries](Mock_Test_1/Q3_Hard_Stock_Ticker_Queries.md), [Price Spread](Mock_Test_5/Q2_Medium_Price_Spread.md), [Rising Streaks](Mock_Test_6/Q3_Hard_Rising_Streaks.md) |
| Trees: LCA and binary lifting | None | Q2–Q3 | [236](../Trees/236.Lowest_Common_Ancestor_of_a_Binary_Tree.md), [1483](../Trees/1483.Kth_Ancestor_of_a_Tree_Node.md), [2846](../Trees/2846.Minimum_Edge_Weight_Equilibrium_Queries_in_a_Tree.md) (LCA + path counts), [2836](../Trees/2836.Maximize_Value_of_Function_in_a_Ball_Passing_Game.md) (lifting on a functional graph) |
| Strings (KMP, Z-function, rolling hash, Manacher), trie, bits | None | Q2–Q3 | [28](../Strings/28.Find_the_Index_of_the_First_Occurrence_in_a_String.md), [214](../Strings/214.Shortest_Palindrome.md), [1392](../Strings/1392.Longest_Happy_Prefix.md), [208](../Trie/208.Implement_Trie_Prefix_Tree.md), [421](../Trie/421.Maximum_XOR_of_Two_Numbers_in_an_Array.md), [2223](../Strings/2223.Sum_of_Scores_of_Built_Strings.md), [1044](../Strings/1044.Longest_Duplicate_Substring.md), [187](../Strings/187.Repeated_DNA_Sequences.md), [647](../Strings/647.Palindromic_Substrings.md) |
| Monotonic stack | None | Q2 | [84](../Stack/84.Largest_Rectangle_in_Histogram.md), [907](../Stack/907.Sum_of_Subarray_Minimums.md) |
| Meet in the middle | None | Q3 | [1755](../Divide_and_Conquer/1755.Closest_Subsequence_Sum.md), [2035](../Divide_and_Conquer/2035.Partition_Array_Into_Two_Arrays_to_Minimize_Sum_Difference.md) |
| Backtracking and geometry | None | Q1–Q2 | [51](../Backtracking/51.N-Queens.md), [79](../Backtracking/79.Word_Search.md), [836](../Math/836.Rectangle_Overlap.md) |

## Python notes for the exam

* Check the pre-written input code before your logic. On 29 Nov a Python template read an array from one line
  while the tests gave one element per line, so it saw a single element; on 22 Nov the C++, Java and C templates
  for 2-D input used an undeclared variable. Run the samples printing what was read (`len(arr)` and the first few
  values), and if it is wrong, replace the reading with the token reader below. Invigilators cannot fix it.
* Input: `data = sys.stdin.buffer.read().split()` once, then walk an index. It reads the same values whether they
  sit on one line or many, and `input()` in a loop is slow for 10⁵ lines.
* DP: write it bottom-up with loops, keeping only the rows you need. Candidates lost hidden cases to the time limit
  with memoised recursion (`lru_cache`).
* Recursion: the default limit is 1000. Prefer iterative DFS/BFS (see 124, 337, 968, 1192 in this repo) or the threading fallback in the template.
* Submitting: never replace a submission that passes some hidden cases with an untested edit. One candidate's 7/12
  became 0/12, and it is not known whether the best or the last submission counts.
* Modulo: reduce after every `+` / `*`; `pow(a, b, MOD)` for powers; `pow(a, MOD - 2, MOD)` for division.
* Built-ins: `heapq` (min-heap; negate for max), `deque`, `bisect`, `defaultdict`, `Counter`, `lru_cache`, `math.isqrt`, `math.comb`.
* Precompute once (sieve, factorials, BFS distances) outside the query loop.
* Output: collect answers in a list and print once with `"\n".join(...)`.

## Sources

* [r/infosys](https://www.reddit.com/r/infosys/): candidates' threads on each 2026 in-person drive (11 Oct to
  29 Nov), the main source for the format, problems and scores above
* [GeeksforGeeks: SP and DSE off-campus retest, 1 Nov 2026](https://www.geeksforgeeks.org/interview-experiences/infosys-specialist-programmer-digital-specialist-engineer-off-campus-retest-experience/)
* [Desi QnA: cleared SP L1 after the four-problem offline test (Set-26)](https://www.desiqna.in/19371/specialist-programmer-detailed-breakdown-question-interview)
* [Great Learning: Infosys SP & DSE Interview Guide 2026](https://www.mygreatlearning.com/blog/infosys-sp-dse-interview-guide-2026/)
* [LeetCode Discuss: Infosys Specialist Programmer L3 experience](https://leetcode.com/discuss/post/8433956/infosys-specialist-programmer-l3-intervi-mes3/)
* [Medium: HackWithInfy guide: rounds, questions, DSE role](https://medium.com/@pravallikaseshasai/hackwithinfy-guide-rounds-questions-how-i-landed-the-dse-role-bc4f64db465d)
* [PrepInsta: Infosys SP and DSE placement papers](https://prepinsta.com/?p=975993)
