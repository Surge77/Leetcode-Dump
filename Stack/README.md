# Stack & Monotonic Stack

Last-in-first-out for matching and nesting; a monotonic stack finds the next greater or smaller element for every index in O(n). Cue: parentheses, expression parsing, "next greater", histogram areas.

## Recognise it

* Matching or nesting: parentheses, tags, nested expressions, "decode string".
* Evaluate expressions (RPN, calculators).
* "Next greater / smaller element", "days until a warmer temperature", histogram rectangles, "sum of subarray minimums": a **monotonic stack**.

## Core idea

A stack remembers what's still waiting for its match. A monotonic stack keeps indices in increasing (or decreasing) order; when a new element breaks the order, everything it pops has just found its "next greater/smaller". Each index is pushed and popped once: O(n).

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. Monotonic stack: next greater element (Daily Temperatures)

```python
def daily_temperatures(temps):  # days to wait until a warmer day, 0 if there is none
    answer, stack = [0] * len(temps), []  # (1)
    for i, t in enumerate(temps):  # (2)
        while stack and temps[stack[-1]] < t:  # (3)
            j = stack.pop()  # (4)
            answer[j] = i - j  # (5)
        stack.append(i)  # (6)
    return answer  # (7)


assert daily_temperatures([73, 74, 75, 71, 69, 72, 76, 73]) == [1, 1, 4, 2, 1, 1, 0, 0]
assert daily_temperatures([30, 30, 30]) == [0, 0, 0] and daily_temperatures([]) == []
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | The answers, and a stack of **indices** still waiting | Every answer starts as 0 ("never"), so days left on the stack need no cleanup. Their temperatures never rise from bottom to top. |
| 2 | Visit each day once; `t` is today | Today is the candidate answer for every day still waiting. |
| 3 | While the newest waiting day is colder than today | Today is the first warmer day for it. `<` is strict: an equal temperature keeps waiting. If the top is not colder, nothing below it is either, because the stack is ordered. |
| 4 | Take that day off the stack | Its question is answered, so it never comes back. |
| 5 | Record the wait | `i - j` is a distance, which is why indices are stored and not values. |
| 6 | Today starts waiting | Pushed after the loop, so the order of the stack is kept. |
| 7 | Done | Each index is pushed once and popped at most once: O(n) in total. |

### Trace: `[73, 74, 75, 71, 69, 72, 76, 73]`

| i | `t` | popped (day: wait) | stack after |
|---|---|---|---|
| 0 | 73 | | [0] |
| 1 | 74 | 0: 1 | [1] |
| 2 | 75 | 1: 1 | [2] |
| 3 | 71 | | [2, 3] |
| 4 | 69 | | [2, 3, 4] |
| 5 | 72 | 4: 1, 3: 2 | [2, 5] |
| 6 | 76 | 5: 1, 2: 4 | [6] |
| 7 | 73 | | [6, 7] |

Result **[1, 1, 4, 2, 1, 1, 0, 0]**. Days 6 and 7 stay on the stack, so they keep 0.

### B. Monotonic stack: how far each element reaches (Largest Rectangle in Histogram)

```python
def largest_rectangle(heights):
    best, stack = 0, []  # (1)
    for i, h in enumerate(heights + [0]):  # (2)
        while stack and heights[stack[-1]] > h:  # (3)
            height = heights[stack.pop()]  # (4)
            left = stack[-1] if stack else -1  # (5)
            best = max(best, height * (i - left - 1))  # (6)
        stack.append(i)  # (7)
    return best


assert largest_rectangle([2, 1, 5, 6, 2, 3]) == 10
assert largest_rectangle([2, 4]) == 4 and largest_rectangle([3, 3, 3]) == 9 and largest_rectangle([]) == 0
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Best area, and a stack of indices whose bars never get shorter from bottom to top | A bar stays on the stack while its right boundary is still unknown. |
| 2 | Append a bar of height 0 | A zero is lower than every real bar, so on the last step it pops everything: no cleanup loop after the `for`. |
| 3 | Pop while the top bar is taller than the new bar | The new bar is the first one on the right that is shorter than the top: its right boundary. |
| 4 | The popped bar sets the height | The rectangle that this bar limits is as tall as the bar. |
| 5 | Left boundary: the bar now on top, or -1 | After the pop, the top is the nearest shorter bar on the left (the stack rises). Everything between it and `i` is at least as tall. |
| 6 | Width is `i - left - 1`, area is height times width | The bars strictly between the two boundaries. |
| 7 | Push the new bar | It waits for its own right boundary. |

### Trace: `[2, 1, 5, 6, 2, 3]` (with the 0 appended)

| i | `h` | height popped | left | width | area |
|---|---|---|---|---|---|
| 1 | 1 | 2 | -1 | 1 | 2 |
| 4 | 2 | 6 | 2 | 1 | 6 |
| 4 | 2 | 5 | 1 | 2 | **10** |
| 6 | 0 | 3 | 4 | 1 | 3 |
| 6 | 0 | 2 | 1 | 4 | 8 |
| 6 | 0 | 1 | -1 | 6 | 6 |

Bars 5 and 6 (indices 2 and 3) are popped by the 2 at index 4: a rectangle of height 5 and width 2 is the best, **10**.

### C. Match and undo with a stack (Valid Parentheses)

```python
def is_valid(s):
    pairs, stack = {")": "(", "]": "[", "}": "{"}, []  # (1)
    for ch in s:  # (2)
        if ch in pairs:  # (3)
            if not stack or stack.pop() != pairs[ch]:  # (4)
                return False
        else:
            stack.append(ch)  # (5)
    return not stack  # (6)


assert is_valid("{[]}") and is_valid("") and not is_valid("([)]") and not is_valid("((") and not is_valid(")")
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Closer to opener map, and a stack of openers not yet closed | A dictionary replaces a chain of `if`s. The top of the stack is the innermost bracket still open. |
| 2 | One pass, left to right | Each character is decided on the spot. |
| 3 | A closing bracket | Openers wait; a closer has to resolve the newest one. |
| 4 | The newest open bracket must be this closer's partner | `not stack` catches `)` with nothing open. The popped value catches `(]`. The `or` short-circuits, so `pop()` never runs on an empty stack. |
| 5 | An opening bracket: push | Innermost on top, so closers have to arrive in nested order. |
| 6 | Valid only if nothing is left open | `((` ends with two openers on the stack. |

### Trace: `"{[]}"`, then `"([)]"`

| ch | action | stack after |
|---|---|---|
| `{` | push | [`{`] |
| `[` | push | [`{`, `[`] |
| `]` | top is `[`: match, pop | [`{`] |
| `}` | top is `{`: match, pop | [] |

The stack is empty at the end: valid. In `"([)]"` the `)` meets `[` on top of the stack: not a pair, so **False**.

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| What goes on the stack | A: line 6; C: line 5 | indices (Daily Temperatures); values (Next Greater Element I); `(price, span)` pairs (Online Stock Span); openers (Valid Parentheses); numbers (Evaluate RPN); `(result so far, sign)` (Basic Calculator); `(text so far, repeat count)` (Decode String); indices with a `-1` base (Longest Valid Parentheses) |
| When to pop | A: line 3; B: line 3; C: line 3 | a smaller value; a taller bar; a closer, `*`, `..`, an operator |
| What a pop produces | A: line 5; B: lines 4-6; C: line 4 | the answer for the popped item; a rectangle; a match check or a combined value |
| Ties | A: line 3; B: line 3 | `<` or `<=` on one side only, so equal values are not counted twice (Sum of Subarray Minimums pops on `>=`) |
| Flush at the end | B: line 2 | append a sentinel (height 0, a final `0`), or loop to `2 * n` for a circular array (Next Greater Element II) |

## Pitfalls

* Store indices, not values, when you need distances or widths.
* Duplicates in contribution problems: use `<` on one side and `<=` on the other so equal values aren't counted twice.
* A sentinel (push 0 height at the end) flushes the stack for histogram problems.

<!-- generated:ladder -->

### Problems, easiest first (22: 2 easy, 14 medium, 6 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 20 | [Valid Parentheses](20.Valid_Parentheses.md) | Easy | stack, strings | N150 TI150 A2Z G169 | Re-check |
| 496 | [Next Greater Element I](496.Next_Greater_Element_I.md) | Easy | monotonic-stack, stack, hashing | A2Z | Review |
| 71 | [Simplify Path](71.Simplify_Path.md) | Medium | stack, strings | TI150 | Review |
| 150 | [Evaluate Reverse Polish Notation](150.Evaluate_Reverse_Polish_Notation.md) | Medium | stack, math | N150 TI150 G169 | Re-check |
| 227 | [Basic Calculator II](227.Basic_Calculator_II.md) | Medium | stack, strings, math | G169 | Re-check |
| 394 | [Decode String](394.Decode_String.md) | Medium | stack, strings, recursion | G169 LC75 | Review |
| 402 | [Remove K Digits](402.Remove_K_Digits.md) | Medium | monotonic-stack, greedy, stack | A2Z | Review |
| 503 | [Next Greater Element II](503.Next_Greater_Element_II.md) | Medium | monotonic-stack, stack, arrays | A2Z | Review |
| 735 | [Asteroid Collision](735.Asteroid_Collision.md) | Medium | stack, simulation | A2Z G169 LC75 | Re-check |
| 739 | [Daily Temperatures](739.Daily_Temperatures.md) | Medium | monotonic-stack, stack, arrays | N150 G169 LC75 | Re-check |
| 853 | [Car Fleet](853.Car_Fleet.md) | Medium | monotonic-stack, sorting, greedy | N150 | Review |
| 901 | [Online Stock Span](901.Online_Stock_Span.md) | Medium | monotonic-stack, stack, design | A2Z LC75 | Review |
| 907 | [Sum of Subarray Minimums](907.Sum_of_Subarray_Minimums.md) | Medium | monotonic-stack, stack, modular-arithmetic | A2Z | Review |
| 946 | [Validate Stack Sequences](946.Validate_Stack_Sequences.md) | Medium | stack, simulation |  | Review |
| 2104 | [Sum of Subarray Ranges](2104.Sum_of_Subarray_Ranges.md) | Medium | monotonic-stack, stack, arrays | A2Z | Review |
| 2390 | [Removing Stars From a String](2390.Removing_Stars_From_a_String.md) | Medium | stack, strings | LC75 | Review |
| 32 | [Longest Valid Parentheses](32.Longest_Valid_Parentheses.md) | Hard | stack, dp-1d, strings | G169 | Review |
| 42 | [Trapping Rain Water](42.Trapping_Rain_Water.md) | Hard | two-pointers, monotonic-stack, prefix-sum | N150 TI150 A2Z G169 | Review |
| 84 | [Largest Rectangle in Histogram](84.Largest_Rectangle_in_Histogram.md) | Hard | monotonic-stack, stack, arrays | N150 A2Z G169 | Review |
| 85 | [Maximal Rectangle](85.Maximal_Rectangle.md) | Hard | monotonic-stack, stack, matrix, dp-2d | A2Z | Review |
| 224 | [Basic Calculator](224.Basic_Calculator.md) | Hard | stack, strings, math | TI150 G169 | Review |
| 460 | [LFU Cache](460.LFU_Cache.md) | Hard | design, hashing, linked-list, stack | A2Z | Review |

### Same pattern, filed elsewhere (11)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 94 | [Binary Tree Inorder Traversal](../Trees/94.Binary_Tree_Inorder_Traversal.md) | Easy | Trees | Review |
| 144 | [Binary Tree Preorder Traversal](../Trees/144.Binary_Tree_Preorder_Traversal.md) | Easy | Trees | Review |
| 145 | [Binary Tree Postorder Traversal](../Trees/145.Binary_Tree_Postorder_Traversal.md) | Easy | Trees | Review |
| 225 | [Implement Stack using Queues](../Design/225.Implement_Stack_using_Queues.md) | Easy | Design | Re-check |
| 232 | [Implement Queue using Stacks](../Design/232.Implement_Queue_using_Stacks.md) | Easy | Design | Review |
| 844 | [Backspace String Compare](../Two_Pointers/844.Backspace_String_Compare.md) | Easy | Two Pointers | Review |
| 106 | [Construct Binary Tree from Inorder and Postorder Traversal](../Trees/106.Construct_Binary_Tree_from_Inorder_and_Postorder_Traversal.md) | Medium | Trees | Review |
| 155 | [Min Stack](../Design/155.Min_Stack.md) | Medium | Design | Re-check |
| 173 | [Binary Search Tree Iterator](../Trees/173.Binary_Search_Tree_Iterator.md) | Medium | Trees | Review |
| 445 | [Add Two Numbers II](../Linked_List/445.Add_Two_Numbers_II.md) | Medium | Linked List | Review |
| 895 | [Maximum Frequency Stack](../Design/895.Maximum_Frequency_Stack.md) | Hard | Design | Review |

<!-- /generated:ladder -->
