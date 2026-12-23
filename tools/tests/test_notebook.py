"""Note format v2: front matter + tags, link maintenance, generated pages, scaffolder, companies."""
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))

import new_note  # noqa: E402
import refresh_companies  # noqa: E402
from build_index import checked_notes  # noqa: E402
from notebook import links, model, order, pages, render  # noqa: E402

NOTES = checked_notes()
BY_NUMBER = {n.number: n for n in NOTES}


class FrontMatterTest(unittest.TestCase):
    def test_parses_fields_and_lists(self):
        fields, rest = model.front_matter("---\ndifficulty: Hard\ntags: [dp-1d, trie]\n---\n# 1. X\n")
        self.assertEqual(fields, {"difficulty": "Hard", "tags": ["dp-1d", "trie"]})
        self.assertEqual(rest, "# 1. X\n")

    def test_missing_or_malformed_front_matter_is_an_error(self):
        with self.assertRaises(ValueError):
            model.front_matter("# 1. X\n")
        with self.assertRaises(ValueError):
            model.front_matter("---\nnot a field\n---\n")

    def test_tag_rules(self):
        self.assertEqual(model.check_tags(["dp-1d"], "DP"), [])
        self.assertIn("unknown tags", model.check_tags(["dp-1d", "made-up"], "DP")[0])
        self.assertIn("need one of", model.check_tags(["trie"], "DP")[0])
        self.assertIn("needs 1-4 tags", model.check_tags([], "DP")[0])
        self.assertIn("not in tools/taxonomy.json", " ".join(model.check_tags(["dp-1d"], "Nowhere")))

    def test_a_note_missing_a_template_section_is_an_error(self):
        text = BY_NUMBER[139].path.read_text(encoding="utf-8").replace("## Dry Run\n", "## Trace\n")
        with tempfile.TemporaryDirectory(dir=REPO) as tmp:
            path = Path(tmp) / "139.Word_Break.md"
            path.write_text(text, encoding="utf-8")
            note, errors = model.parse(path)
        self.assertIsNone(note)
        self.assertTrue(any("missing the section '## Dry Run'" in e for e in errors), errors)

    GOOD = ("## Problem Statement\n\n## How It Works\n\n## Code Snippet (Brute Force)\n\n```python\n## Related\n```\n\n"
            "## Code Snippet (Trie)\n\n```python\n```\n\n## Code Snippet (Optimized)\n\n```python\n```\n\n"
            "## Code, line by line\n\n## Dry Run\n\n## Related\n")

    def assert_order_error(self, text, message):
        errors = order.order_errors(text)
        self.assertTrue(errors and message in errors[0], errors)

    def test_sections_out_of_order_or_repeated_are_an_error(self):
        self.assertEqual(order.order_errors(self.GOOD), [])
        moved = self.GOOD.replace("## Dry Run\n\n", "").replace("## How It Works", "## Dry Run\n\n## How It Works")
        self.assert_order_error(moved, "'## How It Works' must come before '## Dry Run'")
        self.assert_order_error(self.GOOD + "\n## Related\n", "'## Related' must come before '## Related'")

    def test_a_section_that_notes_do_not_have_is_an_error(self):
        self.assert_order_error(self.GOOD + "\n## Key Takeaways\n", "'## Key Takeaways' is not a section of a note")

    def test_the_brute_force_is_first_and_the_explained_solution_is_the_last_python_block(self):
        no_brute = self.GOOD.replace("(Brute Force)", "(Naive)")
        self.assert_order_error(no_brute, "the first solution must be '## Code Snippet (Brute Force)'")
        late = self.GOOD.replace("(Trie)", "(Other)").replace("(Optimized)", "(Trie)").replace("(Other)", "(Optimized)")
        self.assert_order_error(late, "the last python block must be the one under '## Code Snippet (Optimized)'")
        java = self.GOOD.replace("## Code, line", "## Code Snippet (Java)\n\n```java\n```\n\n## Code, line")
        self.assertEqual(order.order_errors(java), [], "Java may follow the optimized Python")

    def test_the_template_and_every_note_follow_the_order(self):
        paths = [REPO / "LeetcodeTemplates" / "ActiveTemplate.md", *REPO.glob("DP_Classics/DP*.md"),
                 *REPO.glob("GFG_Classics/GFG*.md"), *(n.path for n in NOTES)]
        self.assertGreater(len(paths), 550)
        for path in paths:
            self.assertEqual(order.order_errors(path.read_text(encoding="utf-8")), [], path.name)

    def test_a_bullet_starting_with_an_unescaped_number_is_an_error(self):
        text = BY_NUMBER[139].path.read_text(encoding="utf-8") + "\n* 740. Delete and Earn\n\n```\n* 5. in code\n```\n"
        with tempfile.TemporaryDirectory(dir=REPO) as tmp:
            path = Path(tmp) / "139.Word_Break.md"
            path.write_text(text, encoding="utf-8")
            note, errors = model.parse(path)
            self.assertIsNone(note)
            self.assertTrue(any("'740. ' (1 in all)" in e and "740\\. " in e for e in errors), errors)
            path.write_text(text.replace("* 740. ", "* 740\\. "), encoding="utf-8")
            self.assertFalse([e for e in model.parse(path)[1] if "bullet" in e])

    def test_emoji_in_a_note_is_an_error(self):
        text = BY_NUMBER[139].path.read_text(encoding="utf-8").replace("## Dry Run\n", "## \U0001F539 Dry Run\n")
        with tempfile.TemporaryDirectory(dir=REPO) as tmp:
            path = Path(tmp) / "139.Word_Break.md"
            path.write_text(text, encoding="utf-8")
            note, errors = model.parse(path)
        self.assertIsNone(note)
        self.assertTrue(any("emoji" in e and "plain text" in e for e in errors), errors)

    def test_every_note_parses_with_a_slug_and_tags(self):
        self.assertGreater(len(NOTES), 400)
        self.assertTrue(all(n.slug and n.tags for n in NOTES))
        self.assertEqual(BY_NUMBER[139].slug, "word-break")


class NamingTest(unittest.TestCase):
    """File name, title and link line must agree with each other and with LeetCode."""

    def errors_for(self, name, edit=lambda text: text):
        text = edit(BY_NUMBER[139].path.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=REPO) as tmp:
            path = Path(tmp) / name
            path.write_text(text, encoding="utf-8")
            return model.parse(path)[1]

    def test_leetcode_slugs_drop_punctuation(self):
        self.assertEqual(model.leetcode_slug("Pow(x, n)"), "powx-n")
        self.assertEqual(model.leetcode_slug("Two Sum II - Input Array Is Sorted"), "two-sum-ii-input-array-is-sorted")
        self.assertEqual(model.leetcode_slug("Pascal's Triangle"), "pascals-triangle")

    def test_file_names_spell_the_title_with_its_case(self):
        self.assertEqual(model.title_letters("Powx_n"), model.title_letters("Pow(x, n)"))
        self.assertFalse(any("file name" in e for e in self.errors_for("139.Word_Break.md")))
        self.assertTrue(any("file name does not spell" in e for e in self.errors_for("139.Word_break.md")))

    def test_the_title_must_be_leetcodes(self):
        errors = self.errors_for("139.Word_Breaks.md", lambda t: t.replace("# 139. Word Break\n", "# 139. Word Breaks\n"))
        self.assertTrue(any("does not match the problem 'word-break'" in e for e in errors), errors)

    def test_the_link_line_has_one_form(self):
        loose = "**Link:** [Leetcode - Word Break](https://leetcode.com/problems/word-break/description/?envType=x)"
        errors = self.errors_for("139.Word_Break.md", lambda t: t.replace(
            "**Link:** [LeetCode 139](https://leetcode.com/problems/word-break/)", loose))
        self.assertTrue(any("link line must read" in e for e in errors), errors)


class LinksTest(unittest.TestCase):
    def setUp(self):
        self.index = links.note_index()
        self.dp_dir = REPO / "DP"

    def test_stale_paths_are_repointed(self):
        text = "see [139](../Somewhere_Old/139.Word_Break.md#why) and [ext](https://x.y/1.md)"
        fixed = links.fix_note_links(text, self.dp_dir, self.index)
        self.assertEqual(fixed, "see [139](139.Word_Break.md#why) and [ext](https://x.y/1.md)")

    def test_in_repo_mentions_become_links_and_keep_the_remark(self):
        text = "* 139. Word Break (prefix DP) (in this repo)\n* 99999. Unknown (in this repo)\n* 140\\. Word Break II (in this repo)\n"
        out = links.link_mentions(text, REPO / "Trie", self.index, {139: "Word Break", 140: "Word Break II"})
        self.assertIn("* [139. Word Break](../DP/139.Word_Break.md) (prefix DP)", out)
        self.assertIn("* [140. Word Break II](", out)
        self.assertIn("99999. Unknown (in this repo)", out, "unknown numbers are left alone")

    def test_leetcode_links_point_at_the_note_once_it_exists(self):
        text = ("* [139. Word Break](https://leetcode.com/problems/word-break/): prefix DP\n"
                "* [99999. Unknown](https://leetcode.com/problems/unknown/)\n"
                "**Link:** [LeetCode 139](https://leetcode.com/problems/word-break/)\n")
        out = links.link_leetcode_to_notes(text, REPO / "Trie", self.index)
        self.assertIn("* [139. Word Break](../DP/139.Word_Break.md): prefix DP", out)
        self.assertIn("[99999. Unknown](https://leetcode.com/problems/unknown/)", out)
        self.assertIn("**Link:** [LeetCode 139](https://leetcode.com/problems/word-break/)", out)

    def test_paths_with_parentheses_are_encoded(self):
        number = next(n for n, (p, _) in self.index.items() if "(" in p.name)
        link = links.rel_link(self.index[number][0], REPO)
        self.assertNotIn("(", link)
        self.assertEqual(links.number_of(link), number)

    def test_the_repo_has_no_stale_links(self):
        self.assertEqual(list(links.updated_files()), [])


class PagesTest(unittest.TestCase):
    def test_ladder_orders_by_difficulty_and_lists_cross_folder_tags(self):
        block = pages.ladder("Stack", NOTES)
        rows = [ln for ln in block.splitlines() if ln.startswith("| ") and ln[2].isdigit()]
        difficulties = [r.split(" | ")[2] for r in rows if "Same pattern" not in r]
        self.assertEqual(difficulties[0], "Easy")
        self.assertIn("Same pattern, filed elsewhere", block)

    def test_page_keeps_hand_written_prose(self):
        current = "# Stack\n\nMy own notes.\n\n<!-- generated:ladder -->\nold\n<!-- /generated:ladder -->\n\nAfter.\n"
        text = pages.page_text("Stack", NOTES, current)
        self.assertTrue(text.startswith("# Stack\n\nMy own notes.\n\n"))
        self.assertTrue(text.endswith("\n\nAfter.\n"))
        self.assertNotIn("\nold\n", text)

    def test_tags_page_lists_every_used_tag(self):
        text = render.render_tags(NOTES)
        for tag in {t for n in NOTES for t in n.tags}:
            self.assertIn(f"\n## {tag}\n", text)

    def test_sheet_membership_lists_each_sheet_once(self):
        membership = render.sheet_membership()
        for number, tags in membership.items():
            self.assertEqual(len(tags), len(set(tags)), (number, tags))
        self.assertEqual(membership[78].count("A2Z"), 1)  # listed under two A2Z topics

    def test_the_lists_do_not_track_progress(self):
        for text in (render.render_index(NOTES), render.render_sheets(NOTES), render.render_tags(NOTES),
                     pages.render_companies(NOTES), pages.ladder("Stack", NOTES), render.render_stats(NOTES)):
            self.assertNotRegex(text or "", r"\| (Status|Solved|Progress) \||Re-check|to review")


class ScaffoldTest(unittest.TestCase):
    def test_creates_a_well_formed_note_and_a_failing_stub(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, verify = Path(tmp), Path(tmp) / "verify"
            verify.mkdir()
            note, tests = new_note.scaffold(99999, "Pow(x, n) Again", "Medium", "Math", ["math"], repo=repo,
                                            verify_dir=verify)
            self.assertEqual(note.name, "99999.Pow(x_n)_Again.md")
            fields, body = model.front_matter(note.read_text(encoding="utf-8"))
            self.assertEqual(fields, {"difficulty": "Medium", "tags": ["math"]})
            self.assertTrue(body.lstrip("\n").startswith("# 99999. Pow(x, n) Again\n"))
            self.assertIn("problems/powx-n-again/", body, "LeetCode's slug for the title (--slug overrides it)")
            self.assertIn("raise NotImplementedError", tests.read_text(encoding="utf-8"))
            with self.assertRaises(SystemExit):
                new_note.scaffold(99999, "Again", "Medium", "Math", ["math"], repo=repo, verify_dir=verify)
            with self.assertRaises(SystemExit):
                new_note.scaffold(99998, "Bad", "Medium", "Math", ["trie"], repo=repo, verify_dir=verify)


class CompaniesRefreshTest(unittest.TestCase):
    def test_reads_lists_most_frequent_first(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "Google"
            folder.mkdir()
            header = "Difficulty,Title,Frequency,Acceptance Rate,Link,Topics\n"
            (folder / "5. All.csv").write_text(header + "EASY,Two Sum,50.0,0.5,https://leetcode.com/problems/two-sum,x\n"
                                               "HARD,Word Ladder,90.0,0.3,https://leetcode.com/problems/word-ladder,y\n",
                                               encoding="utf-8")
            (folder / "3. Six Months.csv").write_text(header, encoding="utf-8")
            self.assertEqual(refresh_companies.slugs(folder / "5. All.csv", 10),
                             [("word-ladder", "Word Ladder", "Hard"), ("two-sum", "Two Sum", "Easy")])
            self.assertEqual(refresh_companies.slugs(folder / "missing.csv", 10), [])


if __name__ == "__main__":
    unittest.main()
