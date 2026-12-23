"""Reading a recorded run (tools/site/trace_values.py), and which notes get the player (trace_run.trace_note)."""
import ast
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools"), str(REPO / "tools" / "site"), str(REPO / "tools" / "verify")]

import harness  # noqa: E402
import trace_code as tc  # noqa: E402
import trace_page  # noqa: E402
import trace_run as tr  # noqa: E402
import trace_values as tv  # noqa: E402

WINDOW = '''class Solution:
    def longestOnes(self, nums, k):
        n = len(nums)
        left = zeros = best = 0
        for right in range(n):
            zeros += nums[right] == 0
            while zeros > k:
                zeros -= nums[left] == 0
                left += 1
            best = max(best, right - left + 1)
        return best
'''


class ValuesTest(unittest.TestCase):
    def test_values_read_as_the_player_shows_them(self):
        nodes = {"0": [7, None]}
        cases = [(None, "None"), (True, "True"), ("ab", "'ab'"), (3.0, "3"), (2.5, "2.5"), ([1, [2, "x"]], "[1, [2, 'x']]"),
                 ({"r": "{1, 2}"}, "{1, 2}"), ({"n": 0}, "node(7)"), ({"n": 5}, "node")]
        for value, text in cases:
            self.assertEqual(tv.fmt(value, nodes), text)

    def test_states_carry_unchanged_variables_forward(self):
        steps = [{"l": 1, "v": {"a": 1, "b": 2}}, {"l": 2, "v": {"a": 3}, "n": {"0": [7, None]}}]
        self.assertEqual(tv.states(steps), [({"a": 1, "b": 2}, {}), ({"a": 3, "b": 2}, {"0": [7, None]})])

    def test_statements_are_found_by_line_inside_loops_and_branches(self):
        func = tc.solution_method(WINDOW)
        assert func is not None
        lines = tv.statements(func)
        kinds = {WINDOW.split("\n")[k - 1].strip(): type(v[0]) for k, v in lines.items()}
        self.assertIs(kinds["while zeros > k:"], ast.While)
        self.assertIs(kinds["left += 1"], ast.AugAssign)
        self.assertIs(kinds["return best"], ast.Return)

    def test_the_variables_a_line_changes(self):
        cases = {"a, b = b, a": ["a", "b"], "count[ch] = 1": ["count"], "x += 1": ["x"], "seen.add(x)": ["seen"],
                 "heappush(heap, x)": ["heap"], "heapq.heappop(heap)": ["heap"], "print(x)": [], "self.x = 1": []}
        for code, names in cases.items():
            self.assertEqual(tv.target_names(ast.parse(code).body[0]), names, code)


class NotesTest(unittest.TestCase):
    def setUp(self):
        self.examples = json.loads(trace_page.EXAMPLES.read_text(encoding="utf-8"))

    def test_a_note_with_nothing_to_draw_still_gets_the_player(self):
        data = tr.trace_note(next(REPO.glob("Arrays_and_Hashing/128.*.md")), self.examples["128"])
        assert data is not None
        self.assertEqual(data["views"], [])
        self.assertGreaterEqual(len(data["steps"]), tr.MIN_PLAIN_STEPS)
        self.assertEqual(len(data["say"]), len(data["steps"]) + 1)

    def test_a_very_short_run_with_nothing_to_draw_does_not(self):
        note = "```python\nclass Solution:\n    def f(self, n):\n        a = n + 1\n        b = a * 2\n        return b\n```\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "note.md"
            entry = {"method": "f", "params": ["integer"], "examples": [{"args": [3], "expected": 8}]}
            path.write_text(note, encoding="utf-8")
            with mock.patch.object(tr.trace_code, "dry_run_input", return_value={"n": 3}):
                self.assertIsNone(tr.trace_note(path, entry))
                with mock.patch.object(tr, "MIN_PLAIN_STEPS", 3):
                    self.assertIsNotNone(tr.trace_note(path, entry))

    def test_tree_inputs_are_built_and_shown_by_value(self):
        data = tr.trace_note(next(REPO.glob("Trees/102.*.md")), self.examples["102"])
        assert data is not None
        self.assertIn("null", data["input"])
        self.assertIn("TreeNode(3)", json.dumps(data["steps"]))
        self.assertNotIn(" object at ", json.dumps(data))
        self.assertEqual(repr(harness.TreeNode(5)), "TreeNode(5)")

    def test_json_parameter_types(self):
        for t in ("integer[][]", "list<list<string>>", "list<integer>", "TreeNode", "ListNode"):
            self.assertTrue(tc.JSON_TYPES.match(t), t)
        for t in ("Node", "NestedInteger[]", "list<Node>"):
            self.assertFalse(tc.JSON_TYPES.match(t), t)


if __name__ == "__main__":
    unittest.main()
