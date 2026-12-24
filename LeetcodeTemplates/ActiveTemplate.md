---
difficulty: {{difficulty}}
tags: [{{tags}}]
---

# {{number}}. {{title}}

**Link:** [LeetCode {{number}}](https://leetcode.com/problems/{{slug}}/)

<!-- Created by `python tools/new_note.py`, which fills the {{…}} fields. difficulty: Easy | Medium | Hard.
     tags: 1-4 slugs from tools/taxonomy.json, at least one from the folder's tags_any list.
     `python tools/build_index.py --check` enforces the format. Delete this comment. -->

## Problem Statement

A 2-4 sentence paraphrase. Never copy LeetCode's wording.

* **Example:** `input` → `output`
* **Constraints:** sizes and value ranges (they decide the complexity you need)

## Recognition Signal

> [!TIP]
> One line: the clue in the statement → the pattern, phrased for spotting it in a NEW problem.

## Approach Ladder

| Step | Idea | Time | Space |
|---|---|---|---|
| Brute force | the obvious approach (the first code block below) | O(?) | O(?) |
| Better | a real middle step, if there is one (memoization, sorting first, a heap) | O(?) | O(?) |
| Optimal | the approach in the last code block | O(?) | O(?) |

## How It Works

Walk through the whole optimal solution in plain words, before any code: what it keeps track of, what it does at each
step, and where the answer comes from. Short sentences, 4 to 6 of them.

If the reader could still ask "but why is that correct?", answer it in a second short paragraph.

With a solution between the two, explain that one first, in a paragraph that opens with its name in bold. The optimal
one follows and opens with "**Optimized solution.**".

## Code Snippet (Brute Force)

```python
# the approach from the ladder's first row: same class and method signature as the optimized one
```

## Code Snippet (Optimized)

```python
# must be the LAST python block: tools/verify loads it as the reference solution, and the next section explains it
```

<!-- `python tools/walkthrough.py apply rows.json` adds "Code, line by line" here: a reason for every line. -->

## Dry Run

A short trace of the optimal approach on one small example (a table works well).

## Bugs to Watch

> [!WARNING]
> * A pitfall tied to a specific line or boundary of the optimized code.

## Test Cases

* `input` → `expected`: empty, single element, duplicates, maximum size, and the case that breaks the naive idea.
  Write one backticked literal per argument (`name = value` is fine) and the answer after the arrow:
  verify.py then checks the bullet against your solution (tools/verify/note_cases.py).

## Clarifying Questions

* What you would ask before coding → the answer from the constraints (duplicates? negatives? empty input? sorted?).

## Follow-ups & Variations

* A likely interviewer follow-up → the short answer.

## Related

* [N. Title](../Folder/N.Title.md): how it relates (problems with a note here are links; `build_index.py` keeps the paths right)
