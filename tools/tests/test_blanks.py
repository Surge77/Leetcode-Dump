"""The blanks drill: which expressions get blanked, the round trip back to the solution, and the CLI."""
import io
import random
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))

import build_index  # noqa: E402
import review  # noqa: E402
from drill import attempt, blanks  # noqa: E402

CODE = '''class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        last = {}
        left = best = 0
        for right, c in enumerate(s):
            if last.get(c, -1) >= left:  # only a copy inside the window forces a shrink
                left = last[c] + 1
            last[c] = right
            best = max(best, right - left + 1)
        return best

    def slow_version(self, s: str) -> int:
        return len(set(s)) * 2
'''


def answers_of(code, k=10, seed=0):
    return [a["answer"] for a in blanks.make(code, random.Random(seed), k)[1]]


class CandidatesTest(unittest.TestCase):
    def test_conditions_updates_in_loops_and_returns_are_blanked(self):
        self.assertEqual(sorted(answers_of(CODE)),
                         sorted(["last.get(c, -1) >= left", "last[c] + 1", "max(best, right - left + 1)"]))

    def test_setup_constants_names_and_plain_iterables_are_not(self):
        found = answers_of(CODE)
        for boring in ("{}", "0", "right", "best", "enumerate(s)"):
            self.assertNotIn(boring, found)

    def test_unused_snake_case_alternatives_are_skipped_but_called_helpers_are_not(self):
        self.assertNotIn("len(set(s)) * 2", answers_of(CODE))
        helper = ("class Solution:\n    def f(self, n):\n        return self.go_up(n)\n\n"
                  "    def go_up(self, n):\n        return n + 1\n")
        self.assertIn("n + 1", answers_of(helper))

    def test_loop_ranges_with_arithmetic_are_blanked(self):
        code = "def f(t, x):\n    for s in range(t, x - 1, -1):\n        print(s)\n"
        self.assertEqual(answers_of(code), ["range(t, x - 1, -1)"])

    def test_commented_lines_win_when_blanks_are_scarce(self):
        for seed in range(10):
            self.assertEqual(answers_of(CODE, k=1, seed=seed), ["last.get(c, -1) >= left"])

    def test_non_ascii_before_the_expression_keeps_offsets_right(self):
        code = "def f(x):\n    return {'é': x + 1}['é']\n"
        self.assertEqual(answers_of(code), ["{'é': x + 1}['é']"])


class MakeTest(unittest.TestCase):
    def test_blanks_are_numbered_in_line_order_and_fill_restores_the_code(self):
        blanked, answers = blanks.make(CODE, random.Random(1), 3)
        self.assertEqual([a["blank"] for a in answers], ["__1__", "__2__", "__3__"])
        self.assertEqual([a["row"] for a in answers], sorted(a["row"] for a in answers))
        self.assertIn("if __1__:  # only a copy inside the window forces a shrink", blanked, "comment kept as hint")
        self.assertEqual(blanks.fill(blanked, answers), CODE)

    def test_every_note_can_be_blanked_and_restored(self):
        harness = attempt.load_harness()
        empty = []
        for path in build_index.note_paths():
            code = harness.blocks_of(path)[-1]
            blanked, answers = blanks.make(code, random.Random(0))
            with self.subTest(note=path.name):
                compile(blanked, path.name, "exec")
                self.assertEqual(blanks.fill(blanked, answers), code)
            if not answers:
                empty.append(path.name)
        self.assertLessEqual(len(empty), 5, f"notes with nothing to blank: {empty}")


class DrillTest(unittest.TestCase):
    def test_the_blanked_file_is_rejected_and_reveal_points_at_each_blank(self):
        note = next(p for p in build_index.note_paths() if p.name.startswith("3."))
        code = attempt.load_harness().blocks_of(note)[-1]
        blanked, answers = blanks.make(code, random.Random(2))
        self.assertFalse(attempt.check(3, blanked, timing=False).passed)
        with tempfile.TemporaryDirectory() as tmp:
            target = blanks.write_drill(Path(tmp), 3, "Longest Substring", blanked, answers)
            lines = target.read_text(encoding="utf-8").splitlines()
            for entry in blanks.reveal(Path(tmp), 3).splitlines():
                name, row = entry.split()[0], int(entry.split("line ")[1].split(")")[0])
                self.assertIn(name, lines[row - 1])

    def test_reveal_without_a_drill_explains_what_to_run(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(SystemExit) as caught:
            blanks.reveal(Path(tmp), 3)
        self.assertIn("review.py blanks 3", str(caught.exception))


class HelpTest(unittest.TestCase):
    def test_help_prints_on_a_cp1252_console(self):
        """`review.py --help` contains arrows; it crashed on Windows before stdout was switched to UTF-8."""
        console = io.TextIOWrapper(io.BytesIO(), encoding="cp1252")
        with redirect_stdout(console), self.assertRaises(SystemExit) as caught:
            review.main(["--help"])
        self.assertEqual(caught.exception.code, 0)
        console.flush()
        self.assertIn("blanks", console.buffer.getvalue().decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
