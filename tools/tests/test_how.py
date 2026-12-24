"""Tests for notebook/how.py: the solutions of a note in words, from the simple one to the best one."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from notebook import how  # noqa: E402

WORDS = "walks through the whole solution in plain words and says what it keeps, what it does in each step, " * 2
TWO = f"**Two pointers** {WORDS}"
HEAP = f"The **heap** {WORDS}"
BEST = f"{how.OPTIMIZED} {WORDS}"


def issues(*paragraphs, middle=()):
    return how.issues("\n\n".join(paragraphs), list(middle))


class HowTest(unittest.TestCase):
    def test_one_solution_needs_a_full_first_paragraph(self):
        self.assertEqual(issues(WORDS, "Why it is right."), [])
        self.assertEqual(issues("Use a map.", WORDS), ["## How It Works must walk through the whole solution in words"])

    def test_the_simple_solution_comes_first(self):
        self.assertEqual(issues(TWO, "One more remark.", BEST, "Why it is right.", middle=["Two Pointers"]), [])
        self.assertEqual(issues(BEST, TWO, middle=["Two Pointers"]),
                         ["## How It Works must explain the solutions in the order of the code: "
                          "two pointers, optimized solution"])
        self.assertIn("order of the code", issues("A remark.", TWO, BEST, middle=["Two Pointers"])[0])

    def test_several_solutions_follow_the_order_of_the_code(self):
        self.assertEqual(issues(TWO, HEAP, BEST, middle=["Two Pointers", "Heap"]), [])
        self.assertEqual(len(issues(TWO, HEAP, BEST, middle=["Heap", "Two Pointers"])), 1)

    def test_every_solution_needs_its_own_paragraph(self):
        self.assertEqual(issues(TWO, WORDS, middle=["Two Pointers"]),
                         ["## How It Works has no paragraph that opens with **optimized solution**"])
        self.assertEqual(issues(TWO, BEST, middle=["Two Pointers", "Heap"]),
                         ["## How It Works has no paragraph that opens with **heap**"])

    def test_a_name_later_in_a_paragraph_does_not_count(self):
        self.assertEqual(how.opening_of(f"{WORDS} **Heap** is another way."), "")
        self.assertEqual(how.opening_of(HEAP), "heap")

    def test_a_short_paragraph_is_no_explanation(self):
        self.assertEqual(issues("**Two pointers** meet.", BEST, middle=["Two Pointers"]),
                         ["## How It Works: the paragraph of **two pointers** must walk through the whole solution"])


if __name__ == "__main__":
    unittest.main()
