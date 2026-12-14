# LeetCode-Dump

[![verify-solutions](https://github.com/Surge77/Leetcode-Dump/actions/workflows/verify.yml/badge.svg)](https://github.com/Surge77/Leetcode-Dump/actions/workflows/verify.yml)

A tested collection of interview problem notes and the tooling to practise them. Each LeetCode problem has a note
with a paraphrased statement, the reasoning behind the approach, and two Python solutions: a brute force and an
optimized one. CI runs both solutions against LeetCode's official examples, checks the optimized one on random
inputs against the brute force or an independent reference, and times it at the problem's maximum constraints. A spaced-repetition drill schedules reviews and judges your own
solutions against the same checks.

The repository also contains a practice kit for the Infosys Specialist Programmer / Digital Specialist Engineer
online test and reference pages for the non-coding interview rounds.

Browsable version: <https://surge77.github.io/Leetcode-Dump/> (rebuilt from `master` on every merge).

<!-- generated:stats -->
| | |
|---|---|
| LeetCode notes | 527 (110 easy, 292 medium, 125 hard) in 27 pattern folders |
| Solved / to review | 89 / 438 |
| Practice log | no reviews logged yet; accepted submissions on [LeetCode](https://leetcode.com/u/Surge77/) are logged nightly |
| Sheet coverage | NeetCode 150 150/150; LeetCode Top Interview 150 150/150; Striver A2Z DSA Sheet (LeetCode problems) 232/232; Grind 169 169/169; LeetCode 75 75/75 |
| Infosys mock problems | 30 across 10 timed tests |
| Automated checks | 2485 |
<!-- /generated:stats -->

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

`tools/review.py` picks three problems a day: due reviews first, then new problems. It shows only the title,
difficulty and link, because recognising the pattern is part of the exercise.

1. Solve each problem in a separate file without opening the note.
2. Judge the file with the note's checks and record the result:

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
| `review.py today --sheet neetcode` | Limit picks to one sheet (`neetcode`, `grind`, `"top interview"`, `striver`, `"leetcode 75"`). |
| `review.py today --company google` | Limit picks to problems reported for one company. |
| `review.py today --topic monotonic-stack` | Limit picks to one folder or tag. |
| `review.py plan --by 2027-01-15` | Daily load needed to cover the remaining notes by a date. |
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
