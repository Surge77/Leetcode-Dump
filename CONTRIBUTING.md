# Contributing

This repository is a personal study collection, but it is maintained like a codebase: every note is linted,
every solution runs in CI, and generated files are rebuilt rather than edited. This document describes the
conventions a change has to follow. Participation is covered by the [Code of Conduct](CODE_OF_CONDUCT.md).

To report a mistake in a note, use the "Error in a note" issue template; for a failing command, use
"Tooling bug".

## Setup

```bash
git config core.hooksPath .githooks
```

The pre-commit hook runs `tools/build_index.py --check` on the staged snapshot. It takes about a second.

## Repository layout

| Path | Notes |
|---|---|
| `<Pattern>/N.Title.md` | One note per problem. The folder is the problem's main pattern (`tools/taxonomy.json`). |
| `DP_Classics/DPnn.Title.md` | Notes for Striver's DP lectures whose problems are not on LeetCode. See [Notes outside LeetCode](#notes-outside-leetcode). |
| `GFG_Classics/GFGnn.Title.md` | Notes for problems from the popular DSA sheets that only exist on GeeksforGeeks. Same rules as `DP_Classics/`. |
| `<Pattern>/README.md` | Pattern page. The prose is hand-written; the problem list between the `generated:ladder` markers is generated. |
| `INDEX.md`, `SHEETS.md`, `TAGS.md`, `COMPANIES.md` | Generated. Do not edit. |
| `tools/verify/` | Verification harness and checks (`tests_*.py`), plus `official_examples.json`. |
| `tools/notebook/` | Note model, linter, link maintenance and page generators. |
| `tools/judge/` | Offline judge for the Infosys mock problems. |
| `tools/site/` | Stages the Markdown for the static site (`zensical.toml`). |

## Note format

Notes follow [`LeetcodeTemplates/ActiveTemplate.md`](LeetcodeTemplates/ActiveTemplate.md). The linter enforces:

* Front matter with `difficulty` (`Easy`, `Medium` or `Hard`) and 1 to 4 `tags` from `tools/taxonomy.json`, at
  least one of which belongs to the note's folder.
* A `# N. Title` heading with LeetCode's exact title, in a file named after it (`N.Title_With_Underscores.md`;
  letters, digits and their case must match the title).
* The link line `**Link:** [LeetCode N](https://leetcode.com/problems/<slug>/)`, whose slug is the title's.
* Every section of the template and no others, in order: Problem Statement, Recognition Signal, Approach Ladder, How
  It Works, the code sections, Code line by line, Dry Run, Bugs to Watch, Test Cases, Clarifying Questions, Follow-ups &
  Variations, and Related.
* The brute force is the first solution, and `## Code Snippet (Optimized)` holds the last Python block, the one the note
  explains. Another solution goes between them, and a Java version after them.
  A solution between them is checked by `tools/verify/tests_middle.py` without a test of its own.
* Links to other notes as relative Markdown links. `build_index.py` repairs them when notes move.

Further conventions:

* The problem statement is a paraphrase, never a copy of LeetCode's text.
* Test Cases bullets written as `` `arg1`, `name = arg2` → `expected` `` are executed against the optimized
  solution. Use that form wherever the inputs fit on one line.

## Adding a note

```bash
python tools/new_note.py 2999 "Count Powerful Integers" --difficulty Hard --folder DP_Advanced --tags dp-digit
```

This creates the note from the template and appends a failing `@case(2999)` stub to `tools/verify/`.

1. Write the note and both solutions.
2. Replace the stub with real checks: every official example, a comparison of brute force and optimized
   solution on a few hundred random inputs, and one run at the maximum constraints timed with `timed_call`.
   Build the worst-case input for the algorithm, not a random one.
3. Add the problem's official examples to `tools/verify/official_examples.json`. Both solutions run on them:
   `N-official` checks the optimized one, `N-official-brute` every block before it.
4. Write the "Code, line by line" section as JSON and add it with `python tools/walkthrough.py apply rows.json` (the
   format is at the top of that file). Every line of the optimized code needs a row that says why it is there. A
   solution between the brute force and the optimized one can have a table of its own. The solution as a whole is
   explained before the code, in "How It Works".
5. For a tree, grid or graph problem, run `python tools/pictures.py`: it draws the example from the note's own input. A
   grid or graph needs one line in `SPECS` (`tools/notebook/pictures.py`) that says how to read it.
6. Run the checks below, then `python tools/build_index.py` to regenerate the indexes.

## Notes outside LeetCode

`DP_Classics/` holds notes for problems that only exist on GeeksforGeeks or Code Studio. Their file names start
with `DPnn.` (the lecture number in Striver's DP series), not a LeetCode number, so the note linter, `INDEX.md` and
the sheets skip them. They still follow the template's sections, with a `**Link:**` to the problem's own judge and a
`**Lecture:**` line.

1. Write the note in `DP_Classics/` and add its row to `DP_Classics/README.md`.
2. Add a check to `tools/verify/tests_dp_classics.py` keyed `"DPnn"`: the judge's examples, brute force against
   optimized on random inputs, and one timed run at the maximum constraints.
3. Run the checks below; `python tools/verify/verify.py DPnn` runs only the new one.

`GFG_Classics/` works the same way for GeeksforGeeks-only problems from the DSA sheets: files `GFGnn.Title.md`, a
`**Sheets:**` line instead of `**Lecture:**`, a row in `GFG_Classics/README.md`, and checks keyed `"GFGnn"` in
`tools/verify/tests_gfg_classics.py`.

## Concept notes

The CS-fundamentals subjects in `Interview_Prep/` (`DBMS`, `SQL`, `OOP`, `OS`, `Computer_Networks`,
`System_Design`, `Java`, `LLD`, `GenAI`, `Software_Engineering`, `Web`; the list is `SUBJECTS` in
`tools/notebook/concepts.py`) hold one note per topic, named `NN_Topic.md` with an underscore. A digit-and-dot name such as
`03.Topic.md` would be read as LeetCode note 3. Every note follows `LeetcodeTemplates/ConceptTemplate.md`:

1. Create it with `python tools/new_note.py concept <Subject> NN "Title" --asked service|product|both`. The
   command writes a `Stub` and adds its row to the subject README.
2. Fill in the sections and set **Status** to `Draft`:
   * the one-minute answer, core idea and details, with worked examples;
   * at least three `### Q:` interview questions with answers and follow-ups;
   * gotchas, where the author used the concept, related notes and sources.

   A `Draft` may not keep any `Not written yet.` or `Not answered yet.` placeholders.
3. `Reviewed` means the author has checked the note and rewritten it in their own words. The README's status
   column must match the note's.
4. Code blocks are checked:
   * Java blocks must be a self-contained `class Main` that asserts its claims (run with `java -ea`).
   * Python blocks run as they are.
   * JavaScript blocks (fence `javascript`) run with Node.js as CommonJS and assert with `require('node:assert')`;
     browser-only or JSX code goes in a `js` or `jsx` fence, which is not executed.
   * SQL queries run against the schema in `SQL/README.md` and must be followed by a `**Result**` block holding
     SQLite's real output.

`python tools/build_index.py --check` lints the layout (`tools/notebook/concepts.py`).

## Checks

A change is ready when all of these pass:

```bash
python tools/build_index.py --check
VERIFY_TIMING=1 python tools/verify/verify.py
python -m unittest discover -s tools/tests
python tools/judge/judge.py --self-test
npx pyright
```

Run `python tools/verify/java_check.py` as well if the change touches a Java solution. To run only some notes,
pass their numbers or keys: `python tools/verify/verify.py 322 322-official 322-official-brute 322-max`.

A timed run must finish in at most a third of its limit on a typical machine, so the check is not flaky on
slower runners. Do not shrink an input below the stated constraints to make it pass; make the solution faster.

## Dependencies

The tooling uses the Python standard library only. The site build depends on the packages pinned with hashes in
`requirements-docs.txt` (generated from `requirements-docs.in`). A new dependency needs a reason, a maintained
upstream, a compatible license and no known vulnerabilities, and must be pinned to an exact version.

## Commits and pull requests

* Branch from `master` as `feature/…`, `fix/…` or `docs/…`.
* Use Conventional Commits with a scope, for example `feat(site): add a call tree` or
  `fix(trees): handle a skewed tree in 104`.
* Every change goes through a pull request. CI must pass before merging.
