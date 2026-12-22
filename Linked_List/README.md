# Linked List

Pointer surgery with a dummy head, reversal in place, and fast/slow pointers for the middle or a cycle. Cue: "reverse", "merge", "reorder", "detect a cycle", O(1) extra space.

## Recognise it

* Reverse a list or a sub-range, reorder, merge sorted lists, remove the n-th node from the end.
* Find the middle, detect a cycle or its start, check a palindrome in O(1) space.

## Core idea

Pointer surgery, one link at a time. A **dummy head** removes the special case for the first node. **Fast and slow** pointers find the middle (fast moves two steps) and cycles (they meet inside the loop).

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way. Each block repeats the small `ListNode` / `build` / `to_list` helpers so that it runs on its own.

### A. Dummy head and a `prev` pointer: rewire in place (Swap Nodes in Pairs)

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next


def build(vals):  # test helper: [1, 2] becomes 1 -> 2
    head = None
    for v in reversed(vals):
        head = ListNode(v, head)
    return head


def to_list(node):  # test helper
    return [node.val] + to_list(node.next) if node else []


def swap_pairs(head):
    dummy = ListNode(0, head)  # (1)
    prev = dummy  # (2)
    while prev.next and prev.next.next:  # (3)
        first, second = prev.next, prev.next.next  # (4)
        first.next = second.next  # (5)
        second.next = first  # (6)
        prev.next = second  # (7)
        prev = first  # (8)
    return dummy.next  # (9)


assert to_list(swap_pairs(build([1, 2, 3, 4, 5]))) == [2, 1, 4, 3, 5]
assert swap_pairs(None) is None and to_list(swap_pairs(build([1]))) == [1]
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | A fake node in front of the real head | The head itself can change (here `2` becomes the head). With a dummy, "the node before the pair" always exists, so the first pair needs no `if`. |
| 2 | `prev` is the node just before the pair being swapped | Every rewiring edits `prev.next`. Without `prev` you would have to walk the list again to find who points at `first`. |
| 3 | Continue while a full pair follows `prev` | `prev.next` is tested first so that `prev.next.next` is never read on `None`. An odd last node simply stays where it is. |
| 4 | Give both nodes a name before touching any pointer | After line 5 or 7, the expression `prev.next.next` no longer means `second`. The names stay correct. |
| 5 | `first` now points past the pair | It reads `second.next`, so it must run before line 6. Swapped around, `second.next` is already `first` and `first.next = first` makes a one-node cycle that loses the rest of the list. |
| 6 | `second` points back at `first` | Together with line 5 the two arrows of the pair are reversed. |
| 7 | The node before the pair now points at `second` | Last, because it only reads `second`. Skipped, the swapped pair is cut off from the front of the list. |
| 8 | `prev` moves to `first` | After the swap `first` is the second node of the pair, which is the node right before the next pair. Moving to `second` would pair `first` with the next node: `[1, 2, 3]` would come out as `[2, 3, 1]`. |
| 9 | Return what follows the dummy | `head` is now the second node of the first pair. `dummy.next` is right even when the head changed. |

### Trace: `[1, 2, 3, 4, 5]`

| round | `prev` | `first`, `second` | list after the round |
|---|---|---|---|
| start | dummy | | D → 1 → 2 → 3 → 4 → 5 |
| 1 | dummy | 1, 2 | D → 2 → 1 → 3 → 4 → 5 |
| 2 | 1 | 3, 4 | D → 2 → 1 → 4 → 3 → 5 |
| 3 | 3 | | `prev.next` is 5 but `prev.next.next` is `None`: stop |

The answer is `dummy.next`: **2 → 1 → 4 → 3 → 5**.

### B. Fast and slow pointers: the middle and the start of a cycle (Middle of the Linked List, Linked List Cycle II)

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next


def build(vals):  # test helper: [1, 2] becomes 1 -> 2
    head = None
    for v in reversed(vals):
        head = ListNode(v, head)
    return head


def middle(head):
    slow = fast = head  # (1)
    while fast and fast.next:  # (2)
        slow, fast = slow.next, fast.next.next  # (3)
    return slow  # (4)


def cycle_start(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        if slow is fast:  # (5)
            finder = head  # (6)
            while finder is not slow:  # (7)
                finder, slow = finder.next, slow.next
            return finder  # (8)
    return None  # (9)


assert middle(build([1, 2, 3, 4, 5])).val == 3 and middle(build([1, 2, 3, 4])).val == 3
nodes = [ListNode(v) for v in range(5)]
for a, b in zip(nodes, nodes[1:]):
    a.next = b
nodes[4].next = nodes[2]  # the tail points back at node 2
assert cycle_start(nodes[0]) is nodes[2] and cycle_start(build([1, 2, 3])) is None
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Both pointers start at the head | They move together from one place, so the distance between them is exactly how far `fast` has gained. |
| 2 | Go on while `fast` can take two steps | `fast.next` is tested after `fast`; `fast.next.next` on `None` would raise. Testing only `fast` crashes on even lengths, where `fast` stops on the last node. |
| 3 | `slow` one step, `fast` two, in one assignment | Both right-hand values are read before either name changes. `fast` covers twice the distance, so when it falls off the end `slow` is halfway. |
| 4 | `slow` is the middle | For an even length this is the second of the two middles (index `n // 2`). For the first middle, which is what deleting or cutting the middle needs, start with `fast = head.next`. |
| 5 | The pointers meet: there is a cycle | Inside a cycle `fast` gains one node per step on `slow`, so they must land on the same node. Compare with `is`: equal values do not mean the same node. |
| 6 | A third pointer starts at the head | From the meeting point, `a` more steps (`a` is the head-to-entry distance) land on the entry, because `slow` has walked a multiple of the cycle length. So a pointer from the head and one from the meeting point reach the entry together. |
| 7 | Move both one step at a time until they are the same node | Both are `a` steps from the entry, so they arrive together. If one of them still moved two steps, they would no longer arrive together. |
| 8 | The meeting node is the cycle's start | Return the node, not a value or an index. |
| 9 | `fast` fell off the end | A list that ends has no cycle. Return `None`, never `head`. |

### Trace: `0 → 1 → 2 → 3 → 4 → 2` (the tail points back at node 2)

| phase | step | `slow` | `fast` or `finder` |
|---|---|---|---|
| 1 | start | 0 | 0 |
| 1 | 1 | 1 | 2 |
| 1 | 2 | 2 | 4 |
| 1 | 3 | 3 | 3: they meet, so there is a cycle |
| 2 | start | 3 | 0 (`finder` from the head) |
| 2 | 1 | 4 | 1 |
| 2 | 2 | 2 | 2: the same node, so the cycle starts at **node 2** |

### C. Reverse in place, then compare the halves (Reverse Linked List, Palindrome Linked List)

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next


def build(vals):  # test helper: [1, 2] becomes 1 -> 2
    head = None
    for v in reversed(vals):
        head = ListNode(v, head)
    return head


def to_list(node):  # test helper
    return [node.val] + to_list(node.next) if node else []


def reverse(head):
    prev = None  # (1)
    while head:  # (2)
        head.next, prev, head = prev, head, head.next  # (3)
    return prev  # (4)


def is_palindrome(head):
    slow = fast = head
    while fast and fast.next:  # (5)
        slow, fast = slow.next, fast.next.next
    tail = reverse(slow)  # (6)
    left, right, same = head, tail, True  # (7)
    while right:  # (8)
        if left.val != right.val:
            same = False
            break
        left, right = left.next, right.next
    reverse(tail)  # (9)
    return same  # (10)


assert to_list(reverse(build([1, 2, 3]))) == [3, 2, 1] and reverse(None) is None
assert is_palindrome(build([1, 2, 2, 1])) and is_palindrome(build([1, 2, 1]))
lst = build([1, 2, 3])
assert not is_palindrome(lst) and to_list(lst) == [1, 2, 3]  # the list is left as it was
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `prev` is the part already reversed, empty at first | Starting from `None` makes the old head the new tail, pointing at `None`. No special case for the end. |
| 2 | Go on while there are nodes left to flip | `head` is the first node not yet reversed. |
| 3 | Flip one arrow and advance both pointers | The right side is evaluated first, so the old `head.next` is saved before it is overwritten. Targets are assigned left to right: `head.next` is written while `head` still names the current node. Written as `head, prev, head.next = ...`, `head` would move first and the arrow of the next node would be flipped instead. |
| 4 | The new head is `prev` | When the loop ends `head` is `None`; the last node flipped is in `prev`. Returning `head` would return `None`. |
| 5 | Find the middle with fast and slow pointers (B) | `slow` stops on the middle (the second middle for an even length), so everything from `slow` on is the second half. No need to count the length first. |
| 6 | Reverse the second half in place | O(1) extra space. Copying the values into a list and comparing it with its reverse would take O(n). |
| 7 | `left` walks forward from the head, `right` walks the reversed half | Both move toward the middle, so the two ends of the list are compared first. |
| 8 | Loop over the reversed half | It ends in `None` (the old middle node), so `while right` stops exactly when it is used up. In an odd list the middle node is compared with itself, which is harmless. |
| 9 | Reverse the second half back | The last node of the first half still points into the second half. Without this the caller's list is changed by a function that only had to answer yes or no. |
| 10 | Return the saved answer | Returning inside the loop on a mismatch would skip line 9. That is why the loop uses `break`. |

### Trace of `reverse`: `[1, 2, 3]`

| round | node flipped | `prev` after | `head` after |
|---|---|---|---|
| 1 | 1 | 1 → None | 2 |
| 2 | 2 | 2 → 1 → None | 3 |
| 3 | 3 | 3 → 2 → 1 → None | None |

The loop ends and `prev` is the new head: **3 → 2 → 1**. For `[1, 2, 2, 1]`, `slow` stops on the third node, the second half `2 → 1` is reversed to `1 → 2`, and it is compared with the first half `1 → 2`: equal, so a palindrome.

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| The node before the work zone | A: lines 1-2 | `dummy` plus `prev`; Reverse Linked List II walks `prev` forward `left - 1` steps; Remove Duplicates from Sorted List II keeps `prev` still until the run of equal values is gone; Reverse Nodes in k-Group keeps `group_prev` |
| Growing a new list | A: line 1 | `dummy = tail = ListNode()`, then `tail.next = node` and `tail = node`: Add Two Numbers, Partition List (two dummies, then join them and set the last `next` to `None`) |
| The order of the pointer writes | A: lines 5-7 | read a `next` before it is overwritten: Swap Nodes in Pairs, Reverse Linked List II (move a node to the front), Reverse Nodes in k-Group |
| Where `fast` starts and stops | B: lines 1-2 | `fast = head.next.next` leaves `slow` before the middle (Delete the Middle Node); `fast and fast.next` (Middle of the Linked List) |
| What to do at the meeting point | B: lines 5-8 | return the entry (Linked List Cycle II); in Find the Duplicate Number the array is the list, `nums[i]` is the next pointer |
| What to do with the middle | B: line 4; C: lines 5-9 | return it; cut after it; reverse the second half (Palindrome Linked List, Maximum Twin Sum of a Linked List) |
| What gets reversed | C: lines 1-4 | the whole list, the second half, or one block between two fixed nodes (Reverse Linked List II, Reverse Nodes in k-Group) |

A few notes use their own trick: Intersection of Two Linked Lists (each pointer switches to the other list's head at the end), Rotate List (close the list into a ring, cut at the new tail) and Copy List with Random Pointer (weave each copy right after its original).

## Pitfalls

* Save `next` before you overwrite it (or use simultaneous assignment, in the right order).
* Removing the n-th from the end: start the fast pointer n steps ahead *from the dummy*.
* Draw three boxes and the arrows before you code; interviewers like seeing it.

<!-- generated:ladder -->

### Problems, easiest first (17: 3 easy, 13 medium, 1 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 160 | [Intersection of Two Linked Lists](160.Intersection_of_Two_Linked_Lists.md) | Easy | linked-list, two-pointers | A2Z | Review |
| 234 | [Palindrome Linked List](234.Palindrome_Linked_List.md) | Easy | fast-slow-pointers, linked-list | A2Z G169 | Review |
| 876 | [Middle of the Linked List](876.Middle_of_the_Linked_List.md) | Easy | fast-slow-pointers, linked-list | A2Z G169 | Review |
| 2 | [Add Two Numbers](2.Add_Two_Numbers.md) | Medium | linked-list, math, simulation | N150 TI150 A2Z G169 | Review |
| 24 | [Swap Nodes in Pairs](24.Swap_Nodes_in_Pairs.md) | Medium | linked-list, recursion | G169 | Review |
| 61 | [Rotate List](61.Rotate_List.md) | Medium | linked-list, two-pointers | TI150 A2Z G169 | Review |
| 82 | [Remove Duplicates from Sorted List II](82.Remove_Duplicates_from_Sorted_List_II.md) | Medium | linked-list, two-pointers | TI150 | Review |
| 86 | [Partition List](86.Partition_List.md) | Medium | linked-list, two-pointers | TI150 | Review |
| 92 | [Reverse Linked List II](92.Reverse_Linked_List_II.md) | Medium | linked-list | TI150 | Review |
| 138 | [Copy List with Random Pointer](138.Copy_List_with_Random_Pointer.md) | Medium | linked-list, hashing | N150 TI150 A2Z | Review |
| 142 | [Linked List Cycle II](142.Linked_List_Cycle_II.md) | Medium | fast-slow-pointers, linked-list | A2Z | Review |
| 287 | [Find the Duplicate Number](287.Find_the_Duplicate_Number.md) | Medium | fast-slow-pointers, binary-search, linked-list | N150 G169 | Review |
| 328 | [Odd Even Linked List](328.Odd_Even_Linked_List.md) | Medium | linked-list | A2Z G169 LC75 | Review |
| 445 | [Add Two Numbers II](445.Add_Two_Numbers_II.md) | Medium | linked-list, stack, math |  | Review |
| 2095 | [Delete the Middle Node of a Linked List](2095.Delete_the_Middle_Node_of_a_Linked_List.md) | Medium | fast-slow-pointers, linked-list | A2Z LC75 | Review |
| 2130 | [Maximum Twin Sum of a Linked List](2130.Maximum_Twin_Sum_of_a_Linked_List.md) | Medium | fast-slow-pointers, linked-list | LC75 | Review |
| 25 | [Reverse Nodes in k-Group](25.Reverse_Nodes_in_k-Group.md) | Hard | linked-list | N150 TI150 A2Z G169 | Review |

### Same pattern, filed elsewhere (12)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 21 | [Merge Two Sorted Lists](../Two_Pointers/21.Merge_Two_Sorted_Lists.md) | Easy | Two Pointers | Re-check |
| 141 | [Linked List Cycle](../Two_Pointers/141.Linked_List_Cycle.md) | Easy | Two Pointers | Re-check |
| 206 | [Reverse Linked List](../Two_Pointers/206.Reverse_Linked_List.md) | Easy | Two Pointers | Re-check |
| 19 | [Remove Nth Node From End of List](../Two_Pointers/19.Remove_Nth_Node_From_End_of_List.md) | Medium | Two Pointers | Re-check |
| 114 | [Flatten Binary Tree to Linked List](../Trees/114.Flatten_Binary_Tree_to_Linked_List.md) | Medium | Trees | Review |
| 116 | [Populating Next Right Pointers in Each Node](../Trees/116.Populating_Next_Right_Pointers_in_Each_Node.md) | Medium | Trees | Review |
| 117 | [Populating Next Right Pointers in Each Node II](../Trees/117.Populating_Next_Right_Pointers_in_Each_Node_II.md) | Medium | Trees | Review |
| 143 | [Reorder List](../Two_Pointers/143.Reorder_List.md) | Medium | Two Pointers | Re-check |
| 146 | [LRU Cache](../Design/146.LRU_Cache.md) | Medium | Design | Re-check |
| 148 | [Sort List](../Divide_and_Conquer/148.Sort_List.md) | Medium | Divide and Conquer | Review |
| 23 | [Merge k Sorted Lists](../Divide_and_Conquer/23.Merge_k_Sorted_Lists.md) | Hard | Divide and Conquer | Re-check |
| 460 | [LFU Cache](../Stack/460.LFU_Cache.md) | Hard | Stack | Review |

<!-- /generated:ladder -->
