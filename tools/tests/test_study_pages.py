"""Site study features added at staging time (tools/site/study_pages.py) and their wiring in build_site.py."""
import re
import sys
import tomllib
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools"), str(REPO / "tools" / "site")]

import build_site  # noqa: E402
import study_pages as sp  # noqa: E402
from notebook import model  # noqa: E402

NOTE = """# 1. X

## Code Snippet (Brute Force)

```python
a = 1
```

## Code Snippet (Optimized)

```python
b = 2
```

Prose after the code.

## Code, line by line

Text.
"""

PATTERN = """### A. Template

```python
dp = [0] * n  # (1)
for i in range(n):  # (2)
    pass
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | The **table** | Size n. |
| 2 | Fill it | In order. |

After.
"""


class SolutionTabsTest(unittest.TestCase):
    def test_consecutive_snippets_become_one_tabbed_section(self):
        out = sp.solution_tabs(NOTE)
        self.assertEqual(re.findall(r'^=== "(.+)"$', out, re.M), ["Brute Force", "Optimized"])
        self.assertEqual(out.count("## Solutions"), 1)
        self.assertIn('=== "Optimized"\n\n    ```python\n    b = 2\n    ```\n\n    Prose after the code.\n', out)
        self.assertIn("## Code, line by line", out)

    def test_a_single_snippet_is_left_alone(self):
        text = NOTE.replace("## Code Snippet (Optimized)", "## Other")
        self.assertEqual(sp.solution_tabs(text), text)


class AnnotationsTest(unittest.TestCase):
    def test_numbered_lines_become_annotations_and_the_table_folds_away(self):
        out = sp.code_annotations(PATTERN)
        self.assertIn("dp = [0] * n  # (1)!", out)
        self.assertIn("for i in range(n):  # (2)!", out)
        self.assertIn("```\n\n1.  **The table**<br>Size n.\n2.  **Fill it**<br>In order.\n", out)
        self.assertIn('??? info "Every numbered line, in one table"\n\n    | # | What it does |', out)
        self.assertIn("\nAfter.", out)

    def test_code_without_its_table_is_left_alone(self):
        text = PATTERN[:PATTERN.index("| # |")]
        self.assertEqual(sp.code_annotations(text), text)


class PageExtrasTest(unittest.TestCase):
    def test_dashboard_cards_follow_the_stats_block(self):
        text = "# Home\n<!-- generated:stats -->\nx\n<!-- /generated:stats -->\n\n## Contents\n"
        out = sp.dashboard(text, [("Arrays & Hashing", "Arrays_and_Hashing/README.md", 31, 12)])
        self.assertIn('<div class="grid cards nb-patterns" markdown>', out)
        self.assertIn("-   [**Arrays & Hashing**](Arrays_and_Hashing/README.md)", out)
        self.assertIn("31 notes · 12 solved", out)
        self.assertIn('style="width: 39%"', out)
        self.assertLess(out.index("nb-patterns"), out.index("## Contents"))

    def test_edit_link_and_glossary(self):
        out = sp.edit_link("# T\n", Path("DP/198.House_Robber.md"))
        self.assertIn('href="https://github.com/Surge77/Leetcode-Dump/edit/master/DP/198.House_Robber.md"', out)
        glossed = sp.glossary("Use a DSU here, not LISP.\n")
        self.assertIn("*[DSU]: Disjoint set union", glossed)
        self.assertNotIn("*[LIS]", glossed)
        self.assertEqual(sp.glossary("Nothing to define.\n"), "Nothing to define.\n")

    def test_generated_pages_get_no_edit_link(self):
        staged = {Path("INDEX.md"), Path("DP/1.X.md")}
        self.assertNotIn("nb-edit", build_site.render("# Index\n", Path("INDEX.md"), staged))
        self.assertIn("nb-edit", build_site.render("# 1. X\n", Path("DP/1.X.md"), staged))

    def test_the_config_loads_the_study_script_and_features(self):
        config = tomllib.loads((REPO / "zensical.toml").read_text(encoding="utf-8"))["project"]
        self.assertIn("javascripts/study.js", config["extra_javascript"])
        self.assertTrue((REPO / "tools" / "site" / "assets" / "javascripts" / "study.js").is_file())
        scripts = config["extra_javascript"]
        players = [s for s in scripts if s.startswith("javascripts/trace")]
        self.assertGreater(scripts.index("javascripts/visuals.js"), max(map(scripts.index, players)))  # folds them
        self.assertTrue((REPO / "tools" / "site" / "assets" / "javascripts" / "visuals.js").is_file())
        for feature in ("navigation.footer", "navigation.instant", "content.tooltips", "content.code.annotate"):
            self.assertIn(feature, config["theme"]["features"])

    def test_practice_mode_hides_every_section_that_gives_the_answer(self):
        """study.js hides sections by name, so each heading of a LeetCode note must be hidden or listed here as safe."""
        safe = {"Problem Statement", "Clarifying Questions", "Say It Out Loud", "Test Cases", "Related", "My Attempts",
                "Real-World Application Scenarios"}
        script = (REPO / "tools/site/assets/javascripts/study.js").read_text(encoding="utf-8")
        lists = re.findall(r"var ANSWER_(?:SECTIONS|STARTS) = \[(.*?)\];", script, re.S)
        sections, starts = (re.findall(r'"([^"]+)"', names) for names in lists)
        shown = {}
        for note in model.load_notes()[0]:
            text = re.sub(r"^```.*?^```$", "", note.path.read_text(encoding="utf-8"), flags=re.S | re.M)
            for heading in re.findall(r"^## (.+)$", text, re.M):
                if heading not in safe and heading not in sections and not heading.startswith(tuple(starts)):
                    shown.setdefault(heading, note.path.name)
        self.assertEqual(shown, {})


if __name__ == "__main__":
    unittest.main()
