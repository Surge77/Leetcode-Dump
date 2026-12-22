# LeetCode-Dump

[![verify-solutions](https://github.com/Surge77/Leetcode-Dump/actions/workflows/verify.yml/badge.svg)](https://github.com/Surge77/Leetcode-Dump/actions/workflows/verify.yml)
[![sql-check](https://github.com/Surge77/Leetcode-Dump/actions/workflows/sql-check.yml/badge.svg)](https://github.com/Surge77/Leetcode-Dump/actions/workflows/sql-check.yml)

Interview problem notes whose code is tested like software. Each LeetCode problem has a note with a paraphrased
statement, the reasoning behind the approach, and two Python solutions, a brute force and an optimized one, kept
in the Markdown itself. CI runs both against LeetCode's official examples, compares the optimized one with the
brute force (or an independent reference) on random inputs, and times it at the problem's maximum constraints.
A spaced-repetition drill picks each day's problems, judges my own solutions against the same checks, and logs
my accepted LeetCode submissions every night.

The repository also contains a practice kit for the Infosys Specialist Programmer / Digital Specialist Engineer
online test, SQL solutions checked on four database engines and in Pandas, and reference pages for the
non-coding rounds.

Browsable version: <https://surge77.github.io/Leetcode-Dump/>, with today's problems on its
[Today page](https://surge77.github.io/Leetcode-Dump/today/). On the site, most notes on arrays, strings,
linked lists, grids and binary search play their optimized solution step by step under **Dry Run**: the code
with the line about to run, the pointers moving over the array or list, and every variable as it changes.
**Quiz me** turns that run into practice, on about 400 notes: it stops before key lines and asks what
happens next (is this test True, what does this variable hold now, what is returned), then scores you.
Recursive solutions (about 120 notes) also get a **call tree**: each call appears as it is made, return values
flow back up, calls a memo answers show as pruned grey branches, and work plain recursion repeats is dashed.
Binary Search notes also get a **bug replay** under Bugs to Watch: the correct code and a copy with one listed bug
(`lo < hi` for `lo <= hi`, `hi = mid` for `mid - 1`, ...) run side by side and stop where they split, ending on the
wrong answer, the crash or the loop that never ends (45 bugs, each checked to really fail).
**Visuals: off** in a note's header folds all of these to one-line bars when you only want the text and code.
Under each **Approach Ladder**, *Brute force vs optimized* counts the steps both solutions take on the
note's input and charts their time as the input doubles (about 300 notes get the chart).
The [Practice](https://surge77.github.io/Leetcode-Dump/practice/) page trains the step before coding:
**Which pattern?** shows a problem with its title hidden and asks for its pattern, and **Which
algorithm?** is a flowchart from the problem's shape to the pattern, with a constraints calculator that
turns the input size into the running time to aim for.

<!-- generated:stats -->
| | |
|---|---|
| LeetCode notes | 527 (110 easy, 292 medium, 125 hard) in 27 pattern folders |
| Progress | 0 solved with a logged review, 89 marked solved earlier and being re-checked, 438 to do |
| Practice log | no reviews logged yet; accepted submissions on [LeetCode](https://leetcode.com/u/Surge77/) are logged nightly |
| Sheet coverage | NeetCode 150 150/150; LeetCode Top Interview 150 150/150; Striver A2Z DSA Sheet (LeetCode problems) 232/232; Grind 169 169/169; LeetCode 75 75/75 |
| Infosys mock problems | 30 across 10 timed tests |
| Automated checks | 2485 |
<!-- /generated:stats -->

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

Most notes, the SQL solutions and the `Interview_Prep/` pages were drafted with an AI assistant (Claude) and are
held to the checks above. A note's **Status** line says whether I have solved the problem myself: `Needs review`
means not yet, and `Solved` means I have. I marked 89 notes `Solved` before the practice log existed, so nothing here
proves those; the numbers above and the lists count them as `Re-check` until a logged review confirms each one. My accepted LeetCode submissions are logged as reviews every night, and each one
adds a dated line to the note's **My Attempts** section.

## Contents

| Path | Contents |
|---|---|
| `<Pattern>/` | One folder per pattern (27 in total), each with a `README.md` that explains the pattern and lists its problems easiest first. |
| [`INDEX.md`](INDEX.md) | Every note, grouped by folder. Also by sheet ([`SHEETS.md`](SHEETS.md)), tag ([`TAGS.md`](TAGS.md)) and company ([`COMPANIES.md`](COMPANIES.md)). |
| [`DP_Classics/`](DP_Classics/README.md) | Striver's DP series (DP 1-56) mapped lecture by lecture to notes, plus notes for its 16 GeeksforGeeks-only problems (0/1 knapsack, matrix chain multiplication, boolean parenthesization...). |
| [`GFG_Classics/`](GFG_Classics/README.md) | Eleven GeeksforGeeks-only problems that most of the popular Indian DSA sheets include (tree views, flatten a linked list, m-coloring, job sequencing, fractional knapsack, celebrity...). |
| [`Infosys_SP_DSE/`](Infosys_SP_DSE/README.md) | Ten mock tests of original stdin/stdout problems, with reference solutions and an offline judge. |
| [`SQL_Problems/`](SQL_Problems/README.md) | LeetCode's Top SQL 50 plus seven classics, each solved in MySQL, PostgreSQL, SQL Server, Oracle and Pandas and checked on all five engines. |
| [`Interview_Prep/`](Interview_Prep/README.md) | CS fundamentals (DBMS, SQL, OOP, operating systems, networks, system design) as one note per topic, plus low-level design, language internals, projects and behavioral questions. |
| [`LeetcodeTemplates/`](LeetcodeTemplates/ActiveTemplate.md) | The note templates (DSA, [SQL](LeetcodeTemplates/SqlTemplate.md), [concept](LeetcodeTemplates/ConceptTemplate.md)). |
| `tools/` | The drill, note linter and index generator, verification harness, mock judge and site builder. |

## Requirements

* Python 3.11 or newer. The tooling uses the standard library only.
* A JDK, only to run `tools/verify/java_check.py` locally.
* The packages in `requirements-docs.txt`, only to build the site locally.

## Getting started

```bash
git clone https://github.com/Surge77/Leetcode-Dump.git
cd Leetcode-Dump
git config core.hooksPath .githooks   # pre-commit: note format and generated files
python tools/review.py                # today's problems
```

## Practice workflow

`tools/review.py` picks three problems a day: due reviews first, then new problems. One slot is kept for a new
problem until every NeetCode 150 problem has been started. New problems come from the NeetCode 150, topic by topic
and easiest first, then from the rest of the repository. It shows only the title, difficulty and link, because recognising the pattern is part of the exercise. The site's
[Today page](https://surge77.github.io/Leetcode-Dump/today/) shows the same list.

1. Solve each problem on LeetCode without opening the note. Every night at midnight (India time) the
   `leetcode-sync` workflow runs `python tools/review.py sync`: each new accepted submission becomes a passing
   review of its note (one per note per day), and a problem without a note is logged as a cold solve. The
   result goes to one pull request, `chore(progress): sync accepted LeetCode submissions`, which the workflow
   keeps adding to until it is merged. To sync by hand, run `python tools/review.py sync` (the first run takes
   `--user NAME`, which is saved in `tools/review_state.json`).
2. Or solve it in a separate file, then judge the file with the note's checks and record the result:

   ```bash
   python tools/review.py check 322 my_322.py --log --mins 24
   ```

   The verdict uses the official examples, the note's own test cases, a comparison against the brute force on
   random inputs, and the time limit at maximum input size. To record a problem solved elsewhere, use
   `python tools/review.py log 322 ok --mins 24` (grades: `fail`, `hard`, `ok`, `easy`).
3. Once a week, run a pattern quiz (`quiz`), a debugging drill (`debug`), and solve one problem you have not seen
   before, logged with `cold`.
4. If you can explain an approach but cannot write its code, read the pattern page's numbered template
   (each line with what it does and why) and the note's **Code, line by line** table, which explains the
   lines where this problem differs from the template. Then run `python tools/review.py blanks 322`: it cuts
   the key expressions out of the verified solution for you to fill in and judge with `check`.

Reviews are spaced 1, 3, 7, 16, 35, 75, 150 and 300 days apart. Two passing reviews in a row mark a note
`Solved`; a failed review marks it `Needs review` again. Progress is stored in `tools/review_state.json`, which
is meant to be committed.

Other commands:

| Command | Purpose |
|---|---|
| `review.py today --sheet grind` | Work through another sheet (`neetcode`, `grind`, `"top interview"`, `striver`, `"leetcode 75"`). |
| `review.py today --all` | Draw new problems from every note, with exam-heavy topics three times as often. |
| `review.py today --company google` | Limit picks to problems reported for one company. |
| `review.py today --topic monotonic-stack` | Limit picks to one folder or tag. |
| `review.py plan --by 2027-06-01` | Daily load needed to finish the NeetCode 150 by a date (`--all`: every note). |
| `review.py stats` | Weakest topics, reasons for failed reviews, solve time against targets. |
| `export_anki.py` | Export every note as an Anki deck (`exports/leetcode-dump-anki.tsv`). |

All commands live in `tools/`; `--help` lists the options of each.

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

`verify.py` enforces the time limits only when `VERIFY_TIMING=1` is set, because CI runners vary in speed. The
drill's `check` command always enforces them.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the note format, how to add a note, and the checks a change must pass.
Report an error in a note or a tooling bug through the issue templates, and security problems as described in
[SECURITY.md](SECURITY.md). Participation is covered by the [Code of Conduct](CODE_OF_CONDUCT.md).

## Related

* [dsa-lab](https://github.com/Surge77/dsa-lab): the underlying data structures implemented from scratch in Python.

## License

The original material is released under the [MIT License](LICENSE). LeetCode problems, sheet lists and company
frequency data belong to their owners; see [NOTICE.md](NOTICE.md).
