"""Site-only page rewrites and navigation: tools/site/page_transforms.py, sql_page.py and nav.py."""
import json
import re
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools"), str(REPO / "tools" / "site")]

import build_site  # noqa: E402
import nav  # noqa: E402
import page_transforms as pt  # noqa: E402
import sql_page  # noqa: E402
from notebook import sql_problems as sp  # noqa: E402

NOTE = """---
difficulty: Medium
tags: [dp-1d]
---

# 198. House Robber

**Link:** [LeetCode 198](https://leetcode.com/problems/house-robber/)
**Status:** Needs review

## Bugs to Watch

> [!WARNING]
> * Update both values at once.
>
> Second paragraph.

```python
> [!TIP]
## not a heading
```

## Related

* 740. Delete and Earn: reduces to House Robber
* [213. House Robber II](213.House_Robber_II.md): circular street
"""


class MetaHeaderTest(unittest.TestCase):
    def test_link_and_status_lines_become_one_chip_row(self):
        out = pt.meta_header(NOTE)
        self.assertIn('<span class="nb-chip nb-chip--medium">Medium</span>', out)
        self.assertIn('<span class="nb-chip nb-chip--review">Needs review</span>', out)
        self.assertIn('<span class="nb-meta__item">[LeetCode 198](https://leetcode.com/problems/house-robber/)</span>', out)
        self.assertNotIn("**Status:**", out)
        self.assertLess(out.index("# 198. House Robber"), out.index('<div class="nb-meta" markdown>'))

    def test_theory_and_lecture_lines_keep_their_label(self):
        text = "# 1. X\n\n**Link:** [GFG](https://g)\n**Lecture:** [DP 3](https://y)\n**Theory:** [05](../a.md)\n"
        out = pt.meta_header(text)
        self.assertIn("Lecture: [DP 3](https://y)", out)
        self.assertIn("Theory: [05](../a.md)", out)
        self.assertNotIn("nb-chip--", out)  # no front matter, no status: no chips

    def test_blank_lines_between_meta_lines_are_allowed(self):
        text = "---\ndifficulty: Easy\n---\n\n# 141. X\n\n**Link:** [LeetCode 141](https://l)\n\n**Status:** Solved\n\n## A\n"
        out = pt.meta_header(text)
        self.assertIn('<span class="nb-chip nb-chip--solved">Solved</span>', out)
        self.assertNotIn("**Status:**", out)
        self.assertIn("</div>\n\n## A", out)

    def test_a_free_form_status_stays_visible(self):
        out = pt.meta_header("# Template\n\n**Status:** Memorise it before the exam.\n")
        self.assertIn('<span class="nb-meta__item">Status: Memorise it before the exam.</span>', out)

    def test_pages_without_meta_lines_are_unchanged(self):
        text = "# Title\n\nProse **Link:** inline.\n"
        self.assertEqual(pt.meta_header(text), text)


class BulletsAndCalloutsTest(unittest.TestCase):
    def test_problem_numbers_in_bullets_stay_text(self):
        out = pt.escape_numbered_bullets(NOTE + "\n```\n* 12. in code\n```\n1. a real list\n")
        self.assertIn("* 740\\. Delete and Earn", out)
        self.assertIn("* [213. House Robber II]", out)
        self.assertIn("* 12. in code", out)
        self.assertIn("1. a real list", out)

    def test_github_alerts_become_admonitions_of_the_same_kind(self):
        out = pt.github_alerts(NOTE)
        self.assertIn('!!! warning "Warning"\n\n    * Update both values at once.\n\n    Second paragraph.\n', out)
        self.assertNotIn("> [!WARNING]", out)
        self.assertIn("```python\n> [!TIP]\n## not a heading", out)  # alert markup inside code is code

    def test_fences_hide_headings(self):
        lines = ["## A", "```", "## B", "```", "~~~~", "```", "~~~~", "## C"]
        self.assertEqual(pt.headings(lines), [0, 7])


SQL_NOTE = """---
difficulty: Easy
order: any
kind: delete
table: Person
---

# 196. Delete Duplicate Emails

## Example

**Input**

`Person (id INT, email VARCHAR(255))`

| id | email |
| --- | --- |
| 1 | a<b@x \\| y |
| 2 | NULL |

**Output**

| id | email |
| --- | --- |
| 1 | a<b@x \\| y |

## Approach

Keep the smallest id.

## MySQL, SQL Server

```sql
DELETE p FROM Person p;
```

## PostgreSQL

```sql
DELETE FROM Person;
```

## Oracle

```sql
DELETE FROM Person
```

## Pandas

```python
def f(person):
    return None
```

## Traps

* x
"""


class SqlPageTest(unittest.TestCase):
    def test_dialects_become_linked_tabs_with_shared_notes(self):
        out = sql_page.solution_tabs(SQL_NOTE)
        self.assertEqual(re.findall(r'^=== "(.+)"$', out, re.M), list(sp.SOLUTIONS))
        self.assertEqual(out.count("## Solution"), 1)
        self.assertNotIn("## Oracle", out)
        self.assertIn('    <p class="nb-dialect-note">Same query as SQL Server.</p>', out)
        self.assertIn('    <p class="nb-dialect-note">Same query as MySQL.</p>', out)
        self.assertIn('=== "Pandas"\n\n    ```python\n    def f(person):\n        return None\n    ```', out)

    def test_prose_in_solution_sections_and_sections_between_them_survive(self):
        text = SQL_NOTE.replace("DELETE FROM Person\n```\n", "DELETE FROM Person\n```\n\nOracle needs no alias.\n")
        text = text.replace("## Pandas", "## Aside\n\nKept.\n\n## Pandas")
        out = sql_page.solution_tabs(text)
        self.assertIn('=== "Oracle"\n\n    ```sql\n    DELETE FROM Person\n    ```\n\n    Oracle needs no alias.', out)
        self.assertIn("## Aside\n\nKept.", out)
        self.assertLess(out.index("## Solution"), out.index("## Aside"))

    def test_examples_become_escaped_html_tables(self):
        out = sql_page.example_tables(SQL_NOTE)
        self.assertNotIn("**Input**", out)
        self.assertIn("<td>a&lt;b@x | y</td>", out)
        self.assertIn('<td class="nb-null">null</td>', out)
        self.assertIn('<code>Person</code> <span class="nb-example__schema">id INT, email VARCHAR(255)</span>', out)
        self.assertIn('<p class="nb-example__label">Person after the query</p>', out)
        self.assertNotIn("Example 1", out)  # a single example is not numbered

    def test_several_examples_are_numbered_and_arguments_shown(self):
        pair = "**Input**\n\n**Argument:** `2`\n\n`T (a INT)`\n\n| a |\n| --- |\n| 1 |\n\n**Output**\n\n| f(2) |\n| --- |\n| NULL |\n"
        body = f"### Example 1\n\n{pair}\n### Example 2\n\n{pair}"
        text = f"---\ndifficulty: Easy\norder: any\nkind: function\n---\n\n# 1. X\n\n## Example\n\n{body}\n## Approach\n"
        out = sql_page.example_tables(text)
        self.assertEqual(re.findall(r"Example (\d)</p>", out), ["1", "2"])
        self.assertIn("Argument <code>2</code>", out)

    def test_every_sql_note_keeps_its_queries(self):
        """The tabs show, per engine, exactly the query sql_check.py runs."""
        for path in sp.sql_paths():
            note, errors = sp.parse(path)
            self.assertEqual(errors, [], path.name)
            assert note is not None
            out = sql_page.transform(path.read_text(encoding="utf-8").replace("\r\n", "\n"))
            tabs = re.findall(r'^=== "([^"\n]+)"\n\n    ```\w+\n(.*?)^    ```$', out, re.M | re.S)
            shown = {name: re.sub(r"^    ", "", code, flags=re.M) for name, code in tabs}
            self.assertEqual(shown, dict(note.solutions), path.name)
            self.assertNotIn("**Input**", out, path.name)

    def test_an_example_section_out_of_format_is_left_as_written(self):
        text = SQL_NOTE.replace("**Output**", "Some prose.\n\n**Output**")
        self.assertEqual(sql_page.example_tables(text), text)

    def test_sql_notes_get_tags_for_the_tag_index(self):
        out = build_site.add_difficulty_tag(SQL_NOTE, ["sql"])
        self.assertTrue(out.startswith("---\ndifficulty: Easy\ntags: [sql, easy]\norder: any\n"), out[:80])


class NavTest(unittest.TestCase):
    def test_natural_order(self):
        names = ["1789.A.md", "180.B.md", "2.C.md", "README.md", "176.D.md", "DP10.E.md", "DP9.F.md"]
        ordered = sorted((Path(n) for n in names), key=nav.page_order)
        self.assertEqual([p.name for p in ordered],
                         ["README.md", "2.C.md", "176.D.md", "180.B.md", "1789.A.md", "DP9.F.md", "DP10.E.md"])

    def test_the_real_site_lists_every_page_once_in_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "site_src"
            build_site.stage(REPO, out)
            entries = nav.build_nav(out, REPO)
            pages = list(nav.nav_pages(entries))
            self.assertEqual(sorted(pages), sorted(p.relative_to(out).as_posix() for p in out.rglob("*.md")))
            folders = [next(iter(e)) for e in entries if isinstance(e, dict)]
            self.assertEqual(folders[:3], ["Arrays and Hashing", "Two Pointers", "Sliding Window"])
            dp = next(e["DP"] for e in entries if isinstance(e, dict) and "DP" in e)
            numbers = [int(Path(p).name.split(".")[0]) for p in dp[1:]]
            self.assertEqual((dp[0], numbers), ("DP/README.md", sorted(numbers)))
            sql = next(e["SQL Problems"] for e in entries if isinstance(e, dict) and "SQL Problems" in e)
            plan = json.loads((REPO / "tools" / "sql_plan.json").read_text(encoding="utf-8"))
            self.assertEqual([next(iter(e)) for e in sql[1:]], [s["name"] for s in plan["sections"]])

    def test_the_generated_config_is_valid_toml_with_the_nav(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            for rel in ("zensical.toml", "tools/taxonomy.json", "tools/sql_plan.json"):
                (repo / rel).parent.mkdir(parents=True, exist_ok=True)
                (repo / rel).write_text((REPO / rel).read_text(encoding="utf-8"), encoding="utf-8")
            out = repo / "site_src"
            for rel in ("index.md", "SHEETS.md", "DP/README.md", "DP/10.A.md", "DP/2.B.md",
                        "Interview_Prep/SQL/02_Joins.md"):
                (out / rel).parent.mkdir(parents=True, exist_ok=True)
                (out / rel).write_text("# x\n", encoding="utf-8")
            config = tomllib.loads(nav.write_config(out, repo).read_text(encoding="utf-8"))
            self.assertEqual(config["project"]["nav"], nav.build_nav(out, repo))
            self.assertEqual(config["project"]["nav"][2], {"DP": ["DP/README.md", "DP/2.B.md", "DP/10.A.md"]})
            self.assertEqual(config["project"]["site_name"], "LeetCode-Dump")

    def test_toml_values_escape_quotes_and_backslashes(self):
        value = ['a"b\\c', {"T é": ["x", {"U": []}]}]
        self.assertEqual(tomllib.loads(f"v = {nav.toml_value(value)}")["v"], value)


if __name__ == "__main__":
    unittest.main()
