# GFG Classics: Sheet Problems Not on LeetCode

Twelve problems that the popular Indian DSA sheets (Striver's A2Z, Love Babbar's 450, Apna College's 375, Arsh Goyal's sheet and AlgoPrep's 151) keep asking for, but that have no free LeetCode version. Most appear in three or more of those sheets. Each note uses the usual template: problem statement, recognition signal, approach ladder, dry run, a brute force and an optimized solution, both checked by `python tools/verify/verify.py GFG01` (and so on) in `tools/verify/tests_gfg_classics.py`.

Like [DP_Classics](../DP_Classics/README.md), these notes are not LeetCode problems, so INDEX.md and the sheets do not list them. This page is their index.

Sheet codes: S = Striver A2Z, B = Love Babbar 450, A = Apna College 375, R = Arsh Goyal, P = AlgoPrep 151.

| # | Problem | Pattern | Sheets | Closest LeetCode note |
|---|---|---|---|---|
| GFG 1 | [Flatten Linked List](GFG01.Flatten_Linked_List.md) | merge sorted lists | S A R B | [21. Merge Two Sorted Lists](../Two_Pointers/21.Merge_Two_Sorted_Lists.md) |
| GFG 2 | [Binary Tree to DLL](GFG02.Binary_Tree_to_DLL.md) | inorder with a `prev` pointer | A R B P | [114. Flatten Binary Tree to Linked List](../Trees/114.Flatten_Binary_Tree_to_Linked_List.md) |
| GFG 3 | [Top View of Binary Tree](GFG03.Top_View_of_Binary_Tree.md) | BFS by column, first node per column | S B A P | [987. Vertical Order Traversal](../Trees/987.Vertical_Order_Traversal_of_a_Binary_Tree.md) |
| GFG 4 | [Bottom View of Binary Tree](GFG04.Bottom_View_of_Binary_Tree.md) | BFS by column, last node per column | S B A P | [987. Vertical Order Traversal](../Trees/987.Vertical_Order_Traversal_of_a_Binary_Tree.md) |
| GFG 5 | [Tree Boundary Traversal](GFG05.Tree_Boundary_Traversal.md) | left edge, leaves, reversed right edge | S B A | [199. Binary Tree Right Side View](../Trees/199.Binary_Tree_Right_Side_View.md) |
| GFG 6 | [M-Coloring Problem](GFG06.M-Coloring_Problem.md) | backtracking on a graph | S A R B | [785. Is Graph Bipartite?](../Graphs/785.Is_Graph_Bipartite.md) (m = 2) |
| GFG 7 | [Rat in Maze](GFG07.Rat_in_Maze.md) | grid backtracking, every path | S A R B P | [79. Word Search](../Backtracking/79.Word_Search.md) |
| GFG 8 | [Job Sequencing Problem](GFG08.Job_Sequencing_Problem.md) | greedy by profit, latest free slot | S A B | [630. Course Schedule III](../Greedy/630.Course_Schedule_III.md) |
| GFG 9 | [Fractional Knapsack](GFG09.Fractional_Knapsack.md) | greedy by value per weight | S A B P | [DP 19. 0/1 Knapsack](../DP_Classics/DP19.Zero_One_Knapsack.md) |
| GFG 10 | [Celebrity Problem](GFG10.Celebrity_Problem.md) | elimination with two pointers | S A R B | [997. Find the Town Judge](../Arrays_and_Hashing/997.Find_the_Town_Judge.md) |
| GFG 11 | [Count Subarrays with XOR](GFG11.Count_Subarrays_with_XOR.md) | prefix XOR with a count map | S | [560. Subarray Sum Equals K](../Prefix_Sum/560.Subarray_Sum_Equals_K.md) |
| GFG 12 | [Huffman Encoding](GFG12.Huffman_Encoding.md) | greedy with a min-heap: join the two smallest | B | [1046. Last Stone Weight](../Top_K_Elements/1046.Last_Stone_Weight.md) |

## How to use it

1. Solve the problem on GeeksforGeeks first; the judge's examples and limits are in each note.
2. If you are stuck, read only the Recognition Signal and the Approach Ladder, then try again.
3. Each note's Related section links the LeetCode notes that use the same idea; do one of those next.
