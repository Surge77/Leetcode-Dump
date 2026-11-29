"""tools/verify/note_cases.py and tests_note_cases.py: a note's Test Cases bullets become checks."""
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools"), str(REPO / "tools" / "verify")]

import note_cases as nc  # noqa: E402
import tests_note_cases as runner  # noqa: E402
from harness import lc  # noqa: E402


class ParseTest(unittest.TestCase):
    def test_positional_and_named_arguments(self):
        c = nc.parse("Negatives: `[-3,4,3,90]`, `target = 0` → `[0,2]`", 2)
        assert c is not None
        self.assertEqual((c.positional, c.named, c.expected, c.count), ([[-3, 4, 3, 90]], {"target": 0}, [0, 2], False))
        self.assertEqual(nc.bind(c, ["nums", "target"]), [[-3, 4, 3, 90], 0])

    def test_a_named_argument_written_first_binds_by_name(self):
        c = nc.parse("`k = 0`: `[1,0,1,1]` → 2", 2)
        assert c is not None
        self.assertEqual(nc.bind(c, ["nums", "k"]), [[1, 0, 1, 1], 0])
        self.assertIsNone(nc.bind(c, ["nums", "m"]), "an unknown name is not a check")

    def test_bare_expected_values_and_counts(self):
        self.assertEqual(nc.parse('`"aaaa"`, `["a"]` → true', 2).expected, True)  # type: ignore[union-attr]
        c = nc.parse("`[1,2,3]` → 6 permutations", 1)
        assert c is not None
        self.assertEqual((c.expected, c.count), (6, True))

    def test_ambiguous_or_prose_bullets_are_skipped(self):
        for bullet in ("`[1,2,1,3,5,6,4]` → 1 or 5", '`"aaaa"` → 4 + 3 + 2 + 1 = 10', "Skewed chain of 10^4 nodes → 10^4",
                       "`[1]` → `[1]` and `[2]` → `[2]`", "`8` at (0,0) → `x = 1`", "no arrow `[1]`"):
            self.assertIsNone(nc.parse(bullet, 1), bullet)

    def test_literals_must_fit_the_parameter_types(self):
        self.assertTrue(nc.fits([1], "integer[]") and nc.fits(3, "integer") and nc.fits("a", "string"))
        self.assertFalse(nc.fits(8, "character[][]") or nc.fits("1", "integer") or nc.fits(True, "integer"))

    def test_reads_only_the_test_cases_section(self):
        text = "## Dry Run\n\n* `[9]` → 9\n\n## Test Cases\n\n* `[1]` → 1\n* prose\n\n## Bugs to Watch\n\n* x\n"
        self.assertEqual(nc.bullets(text), ["`[1]` → 1", "prose"])


class RunnerTest(unittest.TestCase):
    def setUp(self):
        self.entry = runner.DATA["1"]
        self.ns = lc(1)
        self.names = runner.names_of(self.ns, self.entry)

    def test_a_true_bullet_passes_and_a_wrong_expectation_fails(self):
        good = nc.parse("`[3,3]`, `target = 6` → `[0,1]`", 2)
        bad = nc.parse("`[3,3]`, `target = 6` → `[0,0]`", 2)
        self.assertIsNone(runner.check("1", self.entry, good, self.ns, self.names))
        message = runner.check("1", self.entry, bad, self.ns, self.names)
        self.assertIsNotNone(message)
        self.assertIn("expected [0, 0], got [0, 1]", message or "")

    def test_every_note_case_is_registered_for_the_attempt_judge(self):
        import harness
        self.assertIn("1-notes", harness.CASES)

    def test_a_check_key_cannot_be_registered_twice(self):
        import harness
        with self.assertRaises(ValueError):
            harness.case("1-notes")(lambda h: None)


if __name__ == "__main__":
    unittest.main()
