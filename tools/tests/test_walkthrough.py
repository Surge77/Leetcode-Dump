"""The `## Code, line by line` section: rendering, parsing, validation, placement, and the repo-wide check."""
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))

import walkthrough as wt  # noqa: E402

NOTE = """# 9. Example

## Code Snippet (Brute Force)

```python
class Solution:
    def f(self, nums):
        for i in range(len(nums)):
            if nums[i] | 1 == 3:
                return i
        return -1
```

## Code Snippet (Optimized)

```python
class Solution:
    def f(self, nums):
        seen = {}  # value -> index
        for i, x in enumerate(nums):
            if x | 1 == 3:
                return i
        return -1
```
"""
ENTRY = {"base": {"page": "Sliding_Window", "block": None},
         "optimized": [["seen = {}", "A map from value to index, so one lookup replaces a scan."],
                       ["if x | 1 == 3:", "The bitwise or sets the lowest bit, so both 2 and 3 match."]],
         "brute": [["for i in range(len(nums)):", "Try every index, because nothing is known about the order."]]}

FULL = dict(ENTRY, idea="Walk the list once and keep the index of each value. " * 3 + "Stop at the first match.",
            optimized=ENTRY["optimized"] + [["for i, x in enumerate(nums):", "One pass, with index and value together."],
                                            ["return i", "The first match is the answer, so stop here."],
                                            ["return -1", "Reaching the end means there was no match."]])


class RenderParseTest(unittest.TestCase):
    def test_round_trip_keeps_pipes_and_base(self):
        text = wt.with_section(NOTE, wt.render(ENTRY, "Sliding_Window"))
        self.assertIn(r"`if x \| 1 == 3:`", text, "a pipe inside a table cell is escaped")
        self.assertEqual(wt.parse(text, "Sliding_Window"), ENTRY)

    def test_a_base_in_another_folder_links_up_a_level_and_names_the_block(self):
        entry = dict(ENTRY, base={"page": "Greedy", "block": "B"})
        section = wt.render(entry, "Arrays_and_Hashing")
        self.assertIn("](../Greedy/README.md#template) (block B)", section)
        parsed = wt.parse(section, "Arrays_and_Hashing")
        assert parsed is not None
        self.assertEqual(parsed["base"], {"page": "Greedy", "block": "B"})

    def test_no_base_says_every_line_is_explained(self):
        section = wt.render(dict(ENTRY, base=None), "DP")
        self.assertIn("every key line is explained", section)
        parsed = wt.parse(section, "DP")
        assert parsed is not None
        self.assertIsNone(parsed["base"])

    def test_a_full_explanation_round_trips_and_keeps_its_pattern(self):
        section = wt.render(FULL, "Sliding_Window")
        self.assertIn("Every line is explained here.", section)
        self.assertNotIn("only the lines that differ", section)
        self.assertEqual(wt.parse(section, "Sliding_Window"), FULL)

    def test_a_note_without_the_section_parses_to_none(self):
        self.assertIsNone(wt.parse(NOTE, "DP"))


class PlacementTest(unittest.TestCase):
    def test_added_at_the_end_and_replaced_in_place(self):
        once = wt.with_section(NOTE, wt.render(ENTRY, "Sliding_Window"))
        self.assertTrue(once.startswith(NOTE + "\n## Code, line by line\n"))
        changed = dict(ENTRY, base=None)
        twice = wt.with_section(once, wt.render(changed, "Sliding_Window"))
        self.assertEqual(twice.count("## Code, line by line"), 1)
        self.assertTrue(twice.endswith(" |\n"), "one newline at the end of the file")
        self.assertEqual(wt.parse(twice, "Sliding_Window"), changed)

    def test_added_before_the_dry_run(self):
        out = wt.with_section(NOTE + "\n## Dry Run\n\ntrace\n", wt.render(ENTRY, "Sliding_Window"))
        self.assertLess(out.index("## Code, line by line"), out.index("## Dry Run"))
        self.assertTrue(out.endswith(" |\n\n## Dry Run\n\ntrace\n"))


class ProblemsTest(unittest.TestCase):
    def problems(self, **changes):
        return wt.problems(NOTE, dict(ENTRY, **changes))

    def test_a_valid_entry_has_no_problems(self):
        self.assertEqual(self.problems(), [])

    def test_a_quote_must_be_part_of_one_line_of_the_right_block(self):
        bad = [["seen = {}", "A map from value to index, so one lookup replaces a scan."],
               ["for i in range(len(nums)):", "This line is only in the brute force block."],
               ["return i return -1", "Two lines glued together are not one line."]]
        found = self.problems(optimized=bad)
        self.assertTrue(any("`for i in range(len(nums)):`" in p for p in found))
        self.assertTrue(any("`return i return -1`" in p for p in found))
        self.assertFalse(any("`seen = {}`" in p for p in found))

    def test_whitespace_differences_in_a_quote_are_fine(self):
        self.assertEqual(self.problems(brute=[["for i in  range(len(nums)):", "Spacing does not matter here."]]), [])

    def test_row_counts_and_short_explanations(self):
        self.assertIn("optimized: 1 rows, expected 2-8", self.problems(optimized=ENTRY["optimized"][:1]))
        self.assertIn("brute: 0 rows, expected 1-3", self.problems(brute=[]))
        short = self.problems(brute=[["for i in range(len(nums)):", "every index"]])
        self.assertTrue(any("too short" in p for p in short))

    def test_a_full_explanation_covers_every_line_of_the_optimized_code(self):
        self.assertEqual(wt.problems(NOTE, FULL), [])
        missing = wt.problems(NOTE, dict(FULL, optimized=FULL["optimized"][:-1]))
        self.assertEqual(missing, ["optimized: no row explains `return -1`"])
        self.assertIn("too short", wt.problems(NOTE, dict(FULL, idea="A map."))[0])

    def test_a_docstring_needs_no_row(self):
        note = NOTE.replace("        seen = {}", '        """Find the value.\n\n        Returns its index."""\n        seen = {}')
        self.assertIn("Returns its index", note)
        self.assertEqual(wt.problems(note, FULL), [])

    def test_a_full_explanation_may_have_forty_rows(self):
        row = ["return -1", "Reaching the end means there was no match."]
        fits = [*FULL["optimized"], *[row] * (40 - len(FULL["optimized"]))]
        self.assertEqual(wt.problems(NOTE, dict(FULL, optimized=fits)), [])
        self.assertIn("optimized: 41 rows, expected 2-40", wt.problems(NOTE, dict(FULL, optimized=[*fits, row])))

    def test_every_note_must_explain_its_solution_in_full(self):
        def issues(entry):
            return wt.section_issues(wt.with_section(NOTE, wt.render(entry, "Sliding_Window")), "Sliding_Window")
        self.assertEqual(issues(FULL), [])
        self.assertEqual(issues(ENTRY), ["no **In words:** paragraph"])
        self.assertEqual(wt.section_issues(NOTE, "Sliding_Window"), ["missing ## Code, line by line"])

    def test_the_base_must_be_a_numbered_template_and_a_real_block(self):
        self.assertTrue(self.problems(base={"page": "Trees", "block": None}))
        self.assertTrue(self.problems(base={"page": "Greedy", "block": "Z"}))
        self.assertTrue(self.problems(base={"page": "Greedy", "block": None}), "Greedy has lettered blocks")
        self.assertTrue(self.problems(base={"page": "Sliding_Window", "block": "A"}), "it has a single template")
        self.assertEqual(self.problems(base={"page": "Greedy", "block": "B"}), [])


class RepoTest(unittest.TestCase):
    def test_every_template_page_exists(self):
        for page in wt.TEMPLATE_PAGES:
            self.assertTrue((REPO / page / "README.md").exists(), page)

    def test_every_required_note_has_a_valid_section(self):
        self.assertEqual(wt.check(), {})


class ClassicsTest(unittest.TestCase):
    """DP_Classics and GFG_Classics notes have no LeetCode number: they are keyed DPnn / GFGnn."""

    def test_classics_are_keyed_by_prefix_and_number(self):
        keys = wt.by_key()
        self.assertEqual(keys["DP03"].parent.name, "DP_Classics")
        self.assertEqual(keys["GFG05"].parent.name, "GFG_Classics")
        self.assertEqual(keys["322"].name.split(".")[0], "322")
        self.assertEqual({e["number"][:2] for e in wt.manifest({"DP_Classics"})}, {"DP"})

    def test_apply_finds_numbers_and_classic_keys(self):
        entry = {"base": None, "optimized": [], "brute": []}
        report = wt.apply({"DP99": entry, "0322": entry, "DP03": entry}, write=False)
        self.assertEqual(report["DP99"], ["no such note"])
        self.assertNotIn("no such note", report["0322"], "a zero-padded number still finds note 322")
        self.assertNotIn("no such note", report["DP03"])


if __name__ == "__main__":
    unittest.main()
