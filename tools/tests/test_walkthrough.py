"""The `## Code, line by line` section: rendering, parsing, validation, placement, and the repo-wide check."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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
ENTRY = {"optimized": [["seen = {}", "A map from value to index, so one lookup replaces a scan."],
                       ["for i, x in enumerate(nums):", "One pass, with index and value together."],
                       ["if x | 1 == 3:", "The bitwise or sets the lowest bit, so both 2 and 3 match."],
                       ["return i", "The first match is the answer, so stop here."],
                       ["return -1", "Reaching the end means there was no match."]],
         "brute": [["for i in range(len(nums)):", "Try every index, because nothing is known about the order."]]}
HOW = ("Walk through the list once and keep the index of each value. For every number, test whether it is one of the "
       "two wanted values. The first match is the answer, so nothing after it is read.")
EXPLAINED = NOTE.replace("## Code Snippet (Brute Force)", f"## How It Works\n\n{HOW}\n\n## Code Snippet (Brute Force)")


class RenderParseTest(unittest.TestCase):
    def test_round_trip_keeps_pipes(self):
        text = wt.with_section(NOTE, wt.render(ENTRY))
        self.assertIn(r"`if x \| 1 == 3:`", text, "a pipe inside a table cell is escaped")
        self.assertEqual(wt.parse(text), ENTRY)

    def test_the_section_starts_with_the_table_of_the_brute_force(self):
        self.assertTrue(wt.render(ENTRY).startswith("## Code, line by line\n\n**Brute force**\n\n| Line |"))

    def test_a_note_without_the_section_parses_to_none(self):
        self.assertIsNone(wt.parse(NOTE))


class PlacementTest(unittest.TestCase):
    def test_added_at_the_end_and_replaced_in_place(self):
        once = wt.with_section(NOTE, wt.render(ENTRY))
        self.assertTrue(once.startswith(NOTE + "\n## Code, line by line\n"))
        changed = dict(ENTRY, optimized=ENTRY["optimized"][:2])
        twice = wt.with_section(once, wt.render(changed))
        self.assertEqual(twice.count("## Code, line by line"), 1)
        self.assertTrue(twice.endswith(" |\n"), "one newline at the end of the file")
        self.assertEqual(wt.parse(twice), changed)

    def test_added_before_the_dry_run(self):
        out = wt.with_section(NOTE + "\n## Dry Run\n\ntrace\n", wt.render(ENTRY))
        self.assertLess(out.index("## Code, line by line"), out.index("## Dry Run"))
        self.assertTrue(out.endswith(" |\n\n## Dry Run\n\ntrace\n"))


class ProblemsTest(unittest.TestCase):
    def problems(self, **changes):
        return wt.problems(NOTE, dict(ENTRY, **changes))

    def test_a_valid_entry_has_no_problems(self):
        self.assertEqual(self.problems(), [])

    def test_a_quote_must_be_part_of_one_line_of_the_right_block(self):
        bad = [*ENTRY["optimized"],
               ["for i in range(len(nums)):", "This line is only in the brute force block."],
               ["return i return -1", "Two lines glued together are not one line."]]
        found = self.problems(optimized=bad)
        self.assertEqual(len(found), 2, found)
        self.assertIn("`for i in range(len(nums)):`", found[0])
        self.assertIn("`return i return -1`", found[1])

    def test_whitespace_differences_in_a_quote_are_fine(self):
        self.assertEqual(self.problems(brute=[["for i in  range(len(nums)):", "Spacing does not matter here."]]), [])

    def test_row_counts_and_short_explanations(self):
        self.assertIn("optimized: 1 rows, expected 2-40", self.problems(optimized=ENTRY["optimized"][:1]))
        self.assertIn("brute: 0 rows, expected 1-6", self.problems(brute=[]))
        short = self.problems(brute=[["for i in range(len(nums)):", "every index"]])
        self.assertTrue(any("too short" in p for p in short))

    def test_every_line_of_the_optimized_code_needs_a_row(self):
        self.assertEqual(self.problems(optimized=ENTRY["optimized"][:-1]), ["optimized: no row explains `return -1`"])

    def test_a_docstring_needs_no_row(self):
        note = NOTE.replace("        seen = {}", '        """Find the value.\n\n        Returns its index."""\n        seen = {}')
        self.assertIn("Returns its index", note)
        self.assertEqual(wt.problems(note, ENTRY), [])

    def test_forty_rows_are_the_limit(self):
        row = ENTRY["optimized"][-1]
        fits = [*ENTRY["optimized"], *[row] * (40 - len(ENTRY["optimized"]))]
        self.assertEqual(self.problems(optimized=fits), [])
        self.assertIn("optimized: 41 rows, expected 2-40", self.problems(optimized=[*fits, row]))


MIDDLE = NOTE.replace("## Code Snippet (Optimized)", """## Code Snippet (Two Pointers)

```python
class Solution:
    def f(self, nums):
        left = 0
        return left
```

## Code Snippet (Optimized)""")
MIDDLE_ROWS = [["left = 0", "The first index is where the search begins."],
               ["return left", "The pointer stands on the answer now."]]


class OtherSolutionTest(unittest.TestCase):
    """A solution between the brute force and the optimized one has its own table."""
    ENTRY = {**ENTRY, "other": {"Two Pointers": MIDDLE_ROWS}}

    def problems(self, rows, name="Two Pointers"):
        return wt.problems(MIDDLE, {**ENTRY, "other": {name: rows}})

    def test_round_trip_between_the_other_two_tables(self):
        text = wt.with_section(MIDDLE, wt.render(self.ENTRY))
        self.assertEqual(wt.parse(text), self.ENTRY)
        places = [text.index(f"**{name}**") for name in ("Brute force", "Two Pointers", "Optimized solution")]
        self.assertEqual(places, sorted(places))

    def test_it_is_known_by_its_heading(self):
        self.assertEqual(wt.middle_names(MIDDLE), ["Two Pointers"])
        self.assertEqual(wt.middle_names(NOTE), [])
        self.assertEqual(wt.middle_names("no code"), [])

    def test_every_line_needs_a_row_from_its_own_block(self):
        self.assertEqual(self.problems(MIDDLE_ROWS), [])
        self.assertEqual(self.problems(MIDDLE_ROWS * 2), [])
        self.assertIn("Two Pointers: no row explains `return left`", self.problems(MIDDLE_ROWS[:1]))
        stray = [*MIDDLE_ROWS, ["seen = {}", "This line is only in the optimized block."]]
        self.assertEqual(self.problems(stray), ["Two Pointers: `seen = {}` is not part of one line of the Two Pointers code"])

    def test_apply_keeps_a_table_the_entry_does_not_mention(self):
        with tempfile.TemporaryDirectory() as folder:
            note = Path(folder) / "9.Example.md"
            note.write_text(wt.with_section(MIDDLE, wt.render(self.ENTRY)), encoding="utf-8")
            brute = [["left = 0", "This line is not in the brute force."]]
            with mock.patch.object(wt, "by_key", return_value={"9": note}):
                self.assertEqual(wt.apply({"9": ENTRY}), {})
                self.assertEqual(wt.parse(note.read_text(encoding="utf-8")), self.ENTRY)
                self.assertIn("9", wt.apply({"9": {**ENTRY, "brute": brute}}))  # a wrong entry writes nothing
            self.assertEqual(wt.parse(note.read_text(encoding="utf-8")), self.ENTRY)

    def test_the_name_must_be_a_solution_of_the_note(self):
        self.assertEqual(self.problems(MIDDLE_ROWS, "Heap"),
                         ["Heap: the note has no python block under '## Code Snippet (Heap)'"])
        self.assertEqual(self.problems(MIDDLE_ROWS, "Brute force"),
                         ["Brute force: this name belongs to another table, rename the solution"])


class SectionIssuesTest(unittest.TestCase):
    """What `check` asks of every note: the solution in words before the code, then line by line."""
    WORDS = "## How It Works must walk through the whole solution in words"

    def issues(self, note):
        return wt.section_issues(wt.with_section(note, wt.render(ENTRY)))

    def test_words_and_lines_are_both_needed(self):
        self.assertEqual(self.issues(EXPLAINED), [])
        self.assertEqual(self.issues(NOTE), [self.WORDS])
        self.assertEqual(wt.section_issues(EXPLAINED), ["missing ## Code, line by line"])

    def test_the_first_paragraph_alone_must_walk_through_the_solution(self):
        self.assertEqual(self.issues(EXPLAINED.replace(HOW, f"Use a map.\n\n{HOW}")), [self.WORDS])
        self.assertEqual(self.issues(EXPLAINED.replace(HOW, f"{HOW}\n\nWhy it is right.")), [])

    def test_a_solution_in_between_needs_words_and_a_table(self):
        note = MIDDLE.replace("## Code Snippet (Brute Force)", "## How It Works\n\n**Two pointers.** "
                              f"{HOW}\n\n**Optimized solution.** {HOW}\n\n## Code Snippet (Brute Force)")
        full = wt.with_section(note, wt.render({**ENTRY, "other": {"Two Pointers": MIDDLE_ROWS}}))
        self.assertNotEqual(note, MIDDLE)
        self.assertEqual(self.issues(note)[0], "Two Pointers: no table under ## Code, line by line")
        self.assertIn("## How It Works has no paragraph that opens with **two pointers**",
                      wt.section_issues(full.replace("**Two pointers.**", "It")))

    def test_the_tables_stand_in_the_order_of_the_code(self):
        good = wt.with_section(EXPLAINED, wt.render(ENTRY))
        swapped = good.replace("**Brute force**", "**X**").replace("**Optimized solution**", "**Brute force**")
        swapped = swapped.replace("**X**", "**Optimized solution**")
        self.assertIn("## Code, line by line: the tables must stand in the order of the code", wt.section_issues(swapped))


class RepoTest(unittest.TestCase):
    def test_every_note_has_a_valid_section(self):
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
        entry = {"optimized": [], "brute": []}
        report = wt.apply({"DP99": entry, "0322": entry, "DP03": entry}, write=False)
        self.assertEqual(report["DP99"], ["no such note"])
        self.assertNotIn("no such note", report["0322"], "a zero-padded number still finds note 322")
        self.assertNotIn("no such note", report["DP03"])


if __name__ == "__main__":
    unittest.main()
