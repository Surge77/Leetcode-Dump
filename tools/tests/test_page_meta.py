"""Page descriptions, search trimming, the bundled assets and the template overrides (tools/site/page_meta.py,
nav.bundle, tools/site/theme/)."""
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools"), str(REPO / "tools" / "site")]

import build_site  # noqa: E402
import nav  # noqa: E402
import page_meta as pm  # noqa: E402

NOTE = """---
difficulty: Easy
tags: [binary-search]
---

# 704. Binary Search

**Link:** [LeetCode 704](https://leetcode.com/problems/binary-search/)

**Status:** Needs review

## Problem Statement

Given a **sorted** array `nums` and a [target](x.md),
return its index. Return `-1` when it is absent.

* a list item

## Dry Run

### Steps

| a | b |
|---|---|

## Bugs to Watch

Off by one.

```python
## Dry Run
```
"""


class DescribeTest(unittest.TestCase):
    def test_a_note_is_described_by_its_title_difficulty_and_statement(self):
        self.assertEqual(pm.describe(NOTE), "Binary Search (LeetCode 704, easy): Given a sorted array nums and a target, "
                                            "return its index. Return -1 when it is absent.")

    def test_other_pages_use_their_first_paragraph(self):
        self.assertEqual(pm.describe("# Sheets\n\n[![x](y)](z)\n\n* item\n\nEvery *sheet*,\nlisted.\n\nMore.\n"),
                         "Every sheet, listed.")
        self.assertEqual(pm.describe("# Only a title\n"), "")

    def test_long_text_is_cut_at_a_sentence_or_a_word(self):
        self.assertEqual(pm.clip("One two three four. Five six seven", 25), "One two three four.")
        self.assertEqual(pm.clip("alpha beta, gamma delta", 14), "alpha beta…")
        self.assertEqual(pm.clip("short", 14), "short")

    def test_front_matter_is_extended_or_created(self):
        self.assertIn('tags: [binary-search]\ndescription: "a \\"b\\""\n---\n', pm.add_front_matter(NOTE, description='a "b"'))
        self.assertEqual(pm.add_front_matter("# T\n", description="x"), '---\ndescription: "x"\n---\n\n# T\n')
        self.assertEqual(pm.add_front_matter("# T\n", description=""), "# T\n")

    def test_every_note_has_its_own_description(self):
        from build_index import note_paths
        seen = [pm.describe(p.read_text(encoding="utf-8")) for p in note_paths()]
        self.assertTrue(all(40 < len(d) <= pm.LIMIT for d in seen))
        self.assertEqual(len(set(seen)), len(seen))


class SearchTest(unittest.TestCase):
    def test_answer_sections_and_their_subsections_leave_the_index(self):
        out = pm.trim_search(NOTE)
        self.assertIn("## Dry Run { data-search-exclude }\n\n### Steps { data-search-exclude }", out)
        self.assertIn("## Problem Statement\n", out)
        self.assertIn("## Bugs to Watch\n", out)
        self.assertIn("```python\n## Dry Run\n```", out)

    def test_tables_of_list_pages_leave_the_index(self):
        text = "# Tags\n\nIntro.\n\n| # | Problem |\n|---|---|\n| 1 | X |\n\nAfter.\n\n| a |\n|---|"
        out = pm.trim_search(text, tables=True)
        self.assertEqual(out.count("<div data-search-exclude markdown>\n\n| "), 2)
        self.assertEqual(out.count("|\n\n</div>"), 2)
        self.assertNotIn("<div", pm.trim_search(text))

    def test_render_adds_both(self):
        rel = Path("Binary_Search/704.Binary_Search.md")
        out = build_site.render(NOTE, rel, {rel})
        self.assertIn('description: "Binary Search (LeetCode 704, easy)', out)
        self.assertIn("## Dry Run { data-search-exclude }", out)


class AssetsTest(unittest.TestCase):
    def test_scripts_and_styles_are_joined_in_order(self):
        base = '[project]\nextra_css = ["s/a.css",\n  "s/b.css"]\nextra_javascript = ["j/a.js"]\nx = 1\n'
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            for folder in ("s", "j", "stylesheets", "javascripts"):
                (out / folder).mkdir()
            (out / "s" / "a.css").write_text("a{}\n", encoding="utf-8")
            (out / "s" / "b.css").write_text("b{}\n", encoding="utf-8")
            project = tomllib.loads(nav.bundle(base, out))["project"]
            self.assertEqual(project["extra_css"], ["stylesheets/site.css"])
            self.assertEqual((out / "stylesheets" / "site.css").read_text(encoding="utf-8"), "a{}\nb{}\n")
            self.assertEqual(project["extra_javascript"], ["j/a.js"], "a missing file is left for the build to report")
            self.assertEqual(project["x"], 1)

    def test_every_script_is_wrapped_so_joining_is_safe(self):
        for path in (build_site.ASSETS / "javascripts").glob("*.js"):
            text = path.read_text(encoding="utf-8").rstrip()
            self.assertRegex(text, r"\}\)\((this)?\);$", path.name)

    def test_the_theme_overrides_are_configured(self):
        theme = tomllib.loads((REPO / "zensical.toml").read_text(encoding="utf-8"))["project"]["theme"]
        folder = REPO / theme["custom_dir"]
        main = (folder / "main.html").read_text(encoding="utf-8")
        for wanted in ("og:title", "og:description", "og:image", "images/social.png", "search\\.json"):
            self.assertIn(wanted, main)
        self.assertNotIn('data-md-component="source"', (folder / "partials" / "source.html").read_text(encoding="utf-8"))
        self.assertTrue((build_site.ASSETS / "images" / "social.png").is_file())


if __name__ == "__main__":
    unittest.main()
