# LeetCode-Dump

[![verify-solutions](https://github.com/Surge77/Leetcode-Dump/actions/workflows/verify.yml/badge.svg)](https://github.com/Surge77/Leetcode-Dump/actions/workflows/verify.yml)
[![sql-check](https://github.com/Surge77/Leetcode-Dump/actions/workflows/sql-check.yml/badge.svg)](https://github.com/Surge77/Leetcode-Dump/actions/workflows/sql-check.yml)

**LeetCode notes whose code is tested like software.** Every note explains how to recognize the pattern and why the
approach works, and CI runs its brute-force and optimized Python solutions on every push.

**[Browse all notes](https://surge77.github.io/Leetcode-Dump/INDEX/)** ·
**[Which algorithm does a problem need?](https://surge77.github.io/Leetcode-Dump/which-algorithm/)**

[![The Dry Run player steps through a binary search: the next line is highlighted and the lo, hi and mid pointers move over the array until the target is found](tools/site/assets/images/dry-run.gif)](https://surge77.github.io/Leetcode-Dump/Binary_Search/704.Binary_Search/#dry-run)

*The Dry Run player on [704. Binary Search](Binary_Search/704.Binary_Search.md), playing the note's own solution.*

<!-- generated:stats -->
| | |
|---|---|
| LeetCode notes | 528 (111 easy, 292 medium, 125 hard) in 27 pattern folders |
| Sheet coverage | NeetCode 150 150/150; LeetCode Top Interview 150 150/150; Striver A2Z DSA Sheet (LeetCode problems) 232/232; Grind 169 169/169; LeetCode 75 75/75 |
| Infosys mock problems | 30 across 10 timed tests |
| Automated checks | 2668 |
<!-- /generated:stats -->

## What the site adds to the notes

The [site](https://surge77.github.io/Leetcode-Dump/) shows the same Markdown, plus:

| Feature | What it does |
|---|---|
| **Dry Run player** | Plays the optimized solution of most array, string, linked list, grid and binary search notes step by step: the line about to run, the pointers, and every variable as it changes. |
| **Call tree** | On about 120 recursive solutions, draws each call as it is made and its value as it returns. Calls a memo answers are gray, and work plain recursion repeats is dashed. |
| **Bug replay** | On Binary Search notes, runs the correct code beside a copy with one listed bug (`lo < hi` for `lo <= hi`, `hi = mid` for `mid - 1`, ...) and stops where they split: 45 bugs, each checked to really fail. |
| **Brute force vs optimized** | Counts the steps both solutions take on the note's input and, on about 300 notes, charts their time as the input doubles. |
| [**Which algorithm?**](https://surge77.github.io/Leetcode-Dump/which-algorithm/) | A flowchart from the problem's shape to the pattern to try, with a calculator that turns the input size into the running time to aim for. |

**Visuals: off** in a note's header folds the animations and charts to one-line bars when you only want the text and code.

## How the notes are kept correct

| Check | What it does |
|---|---|
| Code lives in the notes | `tools/verify/harness.py` loads each note's `python` blocks and runs them, so a note cannot drift away from code that works. The last block is the reference solution. |
| Official examples | Every solution must reproduce LeetCode's own examples (`tools/verify/official_examples.json`); a brute force skips only the few too large for it. |
| Random inputs | The optimized solution must agree with the brute force, or with an independent reference, on random inputs. |
| Time limits | The optimized solution is timed on inputs at the problem's maximum constraints. |
| Five SQL engines | The `sql-check` workflow runs every SQL note on MySQL, PostgreSQL, SQL Server and Oracle (containers pinned by digest) and its Pandas version. |
| Generated files | INDEX, SHEETS, TAGS, COMPANIES, every pattern page's problem ladder and the numbers above are generated; CI fails when one is stale or a note breaks the format. |
| Mock judge | `tools/judge/` scores a stdin/stdout solution to an Infosys mock out of 100 on small and maximum-size tests, as the exam does. |

## Who wrote what

Most notes, the SQL solutions and the `Interview_Prep/` pages were drafted with an AI assistant (Claude) and are held
to the checks above.

## Contents

| Path | Contents |
|---|---|
| `<Pattern>/` | One folder per pattern (27 in total), each with a `README.md` that explains the pattern and lists its problems easiest first. |
| [`INDEX.md`](INDEX.md) | Every note, grouped by folder. Also by sheet ([`SHEETS.md`](SHEETS.md)), tag ([`TAGS.md`](TAGS.md)) and company ([`COMPANIES.md`](COMPANIES.md)). |
| [`DP_Classics/`](DP_Classics/README.md) | Striver's DP series (DP 1-56) mapped lecture by lecture to notes, plus notes for its 16 GeeksforGeeks-only problems (0/1 knapsack, matrix chain multiplication, boolean parenthesization...). |
| [`GFG_Classics/`](GFG_Classics/README.md) | Twelve GeeksforGeeks-only problems from the popular Indian DSA sheets (tree views, flatten a linked list, m-coloring, job sequencing, fractional knapsack, Huffman coding, celebrity...). |
| [`Infosys_SP_DSE/`](Infosys_SP_DSE/README.md) | Ten mock tests of original stdin/stdout problems, with reference solutions and an offline judge. |
| [`SQL_Problems/`](SQL_Problems/README.md) | LeetCode's Top SQL 50 plus seven classics, each solved in MySQL, PostgreSQL, SQL Server, Oracle and Pandas and checked on all five engines. |
| [`Interview_Prep/`](Interview_Prep/README.md) | CS fundamentals (DBMS, SQL, OOP, operating systems, networks, system design) as one note per topic, plus low-level design, language internals, projects and behavioral questions. |
| [`LeetcodeTemplates/`](LeetcodeTemplates/ActiveTemplate.md) | The note templates (DSA, [SQL](LeetcodeTemplates/SqlTemplate.md), [concept](LeetcodeTemplates/ConceptTemplate.md)). |
| `tools/` | The note linter and index generator, verification harness, mock judge and site builder. |

## Requirements

* Python 3.11 or newer. The tooling uses the standard library only.
* A JDK, only to run `tools/verify/java_check.py` locally.
* The packages in `requirements-docs.txt`, only to build the site locally.

## Getting started

```bash
git clone https://github.com/Surge77/Leetcode-Dump.git
cd Leetcode-Dump
git config core.hooksPath .githooks   # pre-commit: note format and generated files
python tools/verify/verify.py 322     # run one note's checks
```

## Infosys mock tests

```bash
python tools/judge/paper.py                   # random paper: one easy, medium and hard problem
python tools/judge/judge.py M1Q2 my_q2.py     # score a solution out of 100
python tools/judge/paper.py --final           # held-out mocks 8 to 10, for the final week
```

Small tests are worth 50 points and maximum-size tests 50, so a correct brute force scores about half, as in the
real exam. See [`Infosys_SP_DSE/README.md`](Infosys_SP_DSE/README.md) for the exam format and a topic map.

## Verification

Every push and pull request runs the following, and the same jobs run weekly:

| Check | Command |
|---|---|
| Note format, links and generated files | `python tools/build_index.py --check` |
| Every solution against its checks | `python tools/verify/verify.py` |
| Java solutions against the official examples | `python tools/verify/java_check.py` |
| Unit tests for the tooling | `python -m unittest discover -s tools/tests` |
| Mock judge against its reference solutions | `python tools/judge/judge.py --self-test` |
| Site build in strict mode | `python tools/site/build_site.py && zensical build --strict -f zensical.site.toml` |

`verify.py` enforces the time limits only when `VERIFY_TIMING=1` is set, because CI runners vary in speed.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the note format, how to add a note, and the checks a change must pass.
Report an error in a note or a tooling bug through the issue templates, and security problems as described in
[SECURITY.md](SECURITY.md). Participation is covered by the [Code of Conduct](CODE_OF_CONDUCT.md).

## Related

* [dsa-lab](https://github.com/Surge77/dsa-lab): the underlying data structures implemented from scratch in Python.

## License

The original material is released under the [MIT License](LICENSE). LeetCode problems, sheet lists and company
frequency data belong to their owners; see [NOTICE.md](NOTICE.md).
