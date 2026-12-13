"""The generated "At a glance" card (tools/notebook/glance.py)."""
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))

from notebook import glance, model  # noqa: E402

TEXT = """---
difficulty: Medium
tags: [dp-1d]
---

# 198. House Robber

**Link:** [LeetCode 198](https://leetcode.com/problems/house-robber/)

**Status:** Needs review

## Approach Ladder

| Step | Idea | Time | Space |
|---|---|---|---|
| Brute force | Recurse. | O(2ⁿ) | O(n) |
| Optimal | Two variables. | O(n) | O(1) |
"""


class CardTest(unittest.TestCase):
    def test_the_card_goes_under_the_header_and_regenerating_is_stable(self):
        once = glance.with_card(TEXT, [("Aim for", "O(n) time · O(1) space")])
        self.assertIn("**Status:** Needs review\n\n| At a glance | |\n| --- | --- |\n| **Aim for** |", once)
        self.assertEqual(glance.with_card(once, [("Aim for", "O(n) time · O(1) space")]), once)
        changed = glance.with_card(once, [("Aim for", "O(1) time · O(1) space")])
        self.assertEqual(changed.count(glance.CARD_HEAD), 1)
        self.assertEqual(glance.with_card(once, []), TEXT)

    def test_target_complexity_comes_from_the_last_ladder_row(self):
        self.assertEqual(glance.target_complexity(TEXT), "O(n) time · O(1) space")
        self.assertIsNone(glance.target_complexity(TEXT.replace("| Time | Space |", "| Cost | Memory |")))

    def test_engines_read_as_a_sentence(self):
        self.assertEqual(glance.engines(["MySQL, PostgreSQL, SQL Server, Oracle"]), "One query runs on all four")
        self.assertEqual(glance.engines(["MySQL, PostgreSQL, SQL Server", "Oracle"]),
                         "MySQL, PostgreSQL and SQL Server share one query; Oracle has its own")
        self.assertEqual(glance.engines(["MySQL, Oracle", "PostgreSQL, SQL Server"]),
                         "MySQL and Oracle share one query; PostgreSQL and SQL Server share another")
        self.assertEqual(glance.engines(["MySQL", "PostgreSQL", "SQL Server", "Oracle"]), "Each engine has its own query")

    def test_companies_list_recent_first_and_cap_the_names(self):
        data = glance.Data()
        data.companies = {f"C{i}": {"all": ["x"], "recent": ["x"] if i < 8 else []} for i in range(10)}
        self.assertEqual(data.asked_at("x"), "Recently: C0, C1, C2, C3, C4, C5 +2 · [10 companies in all](../COMPANIES.md)")
        self.assertIsNone(data.asked_at("unknown"))

    def test_every_dsa_note_gets_a_pattern_row(self):
        notes, errors = model.load_notes()
        self.assertEqual(errors, [])
        data = glance.Data()
        for note in notes[:40]:
            rows = dict(glance.dsa_rows(note, note.path.read_text(encoding="utf-8"), data))
            self.assertIn("Pattern", rows, note.path.name)


if __name__ == "__main__":
    unittest.main()
