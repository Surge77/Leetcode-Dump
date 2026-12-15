"""Quiz mode: the questions tools/site/trace_quiz.py builds from a recorded run, the notes that get the player
for them, and the gating in tools/site/assets/javascripts/trace-quiz.js (run under Node.js when it is on PATH)."""
import ast
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools"), str(REPO / "tools" / "site"), str(REPO / "tools" / "verify")]

import harness  # noqa: E402
import trace_code as tc  # noqa: E402
import trace_page  # noqa: E402
import trace_quiz as tq  # noqa: E402
import trace_run as tr  # noqa: E402

QUIZ_JS = REPO / "tools" / "site" / "assets" / "javascripts" / "trace-quiz.js"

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

SEEN = '''class Solution:
    def containsDuplicate(self, nums):
        seen = set()
        for x in nums:
            if x in seen:
                return True
            seen.add(x)
        return False
'''

REVERSE = '''class Solution:
    def reverseList(self, head):
        prev, curr = None, head
        while curr:
            nxt = curr.next
            curr.next = prev
            prev, curr = curr, nxt
        return prev
'''


def quiz(code, args, name=None):
    func = tc.solution_method(code, name)
    assert func is not None
    steps, returned, _ = tr.record(code, func.name, args)
    return steps, returned, tq.questions(code, func, steps, returned)


def line_of(code, steps, q):
    return code.split("\n")[steps[q["at"]]["l"] - 1].strip()


class FormatTest(unittest.TestCase):
    def test_values_read_as_the_player_shows_them(self):
        nodes = {"0": [7, None]}
        cases = [(None, "None"), (True, "True"), ("ab", "'ab'"), (3.0, "3"), (2.5, "2.5"), ([1, [2, "x"]], "[1, [2, 'x']]"),
                 ({"r": "{1, 2}"}, "{1, 2}"), ({"n": 0}, "node(7)"), ({"n": 5}, "node")]
        for value, text in cases:
            self.assertEqual(tq.fmt(value, nodes), text)

    def test_options_sort_numbers_ascending_and_true_first(self):
        self.assertEqual(tq.ordered(["10", "9", "-1"], "9"), (["-1", "9", "10"], 1))
        self.assertEqual(tq.ordered(["False", "True"], "False"), (["True", "False"], 1))
        self.assertEqual(tq.ordered(["'b'", "'a'", "nan"], "nan")[0][-1], "nan")  # not a number to sort by


class QuestionsTest(unittest.TestCase):
    def test_every_answer_is_what_the_run_did_next(self):
        steps, returned, qs = quiz(WINDOW, {"nums": [0, 1, 1, 0, 0, 1, 0, 1], "k": 1})
        states = tq.states(steps)
        func = tc.solution_method(WINDOW)
        assert func is not None
        lines = tq.statements(func)
        self.assertTrue(qs)
        self.assertEqual([q["at"] for q in qs], sorted(q["at"] for q in qs))
        self.assertLessEqual(len(qs), tq.MAX_ASKED + 1)
        for q in qs:
            right = q["options"][q["answer"]]
            self.assertEqual(len(set(q["options"])), len(q["options"]))
            self.assertTrue(2 <= len(q["options"]) <= tq.MAX_OPTIONS)
            if q["kind"] == "branch":
                test = lines[steps[q["at"]]["l"]][0]
                assert isinstance(test, (ast.If, ast.While))
                body = test.body[0].lineno
                self.assertEqual(right == "True", steps[q["at"] + 1]["l"] == body)
            elif q["kind"] == "value":
                values, nodes = states[q["at"] + 1]
                self.assertEqual(right, tq.fmt(values[q["name"]], nodes))
            else:
                self.assertEqual((q, right), (qs[-1], str(returned)))

    def test_lines_that_give_their_answer_away_are_not_asked(self):
        steps, _, qs = quiz(WINDOW, {"nums": [0, 1, 1, 0, 0, 1, 0, 1, 0, 0, 1, 1, 0], "k": 2})
        asked = {line_of(WINDOW, steps, q) for q in qs}
        self.assertFalse(asked & {"n = len(nums)", "left = zeros = best = 0"})
        node = ast.parse("prev, curr = None, head").body[0]
        self.assertFalse(tq.worth_asking(node, "prev", {"head": 1}))  # the None half of a tuple
        self.assertFalse(tq.worth_asking(ast.parse("curr = root").body[0], "curr", {"root": 1}))
        self.assertTrue(tq.worth_asking(ast.parse("x += 1").body[0], "x", {}))

    def test_containers_changed_by_a_call_are_asked_about(self):
        _, _, qs = quiz(SEEN, {"nums": [3, 1, 4, 1, 5, 9, 2, 6, 5]})
        self.assertIn("seen", {q.get("name") for q in qs})
        self.assertEqual(qs[-1]["kind"], "return")
        self.assertEqual(qs[-1]["options"], ["True", "False"])

    def test_a_return_with_one_giveaway_option_is_dropped(self):
        _, returned, qs = quiz(REVERSE, {"head": harness.build_list([1, 2, 3])})
        self.assertEqual(returned, {"r": "[3, 2, 1]"})
        self.assertNotIn("return", {q["kind"] for q in qs})  # only None would be left to choose against

    def test_short_runs_get_no_quiz(self):
        self.assertEqual(tq.questions("", None, [{"l": 1, "v": {}}], None), [])


class NotesTest(unittest.TestCase):
    def setUp(self):
        self.examples = json.loads(trace_page.EXAMPLES.read_text(encoding="utf-8"))

    def test_an_animated_note_carries_its_quiz(self):
        data = tr.trace_note(next(REPO.glob("Sliding_Window/1004.*.md")), self.examples["1004"])
        assert data is not None
        self.assertTrue(data["views"])
        self.assertGreaterEqual(len(data["quiz"]), tr.MIN_QUIZ)
        self.assertEqual(data["quiz"][-1]["options"][data["quiz"][-1]["answer"]], "3")

    def test_a_note_with_nothing_to_draw_still_gets_the_player_for_its_quiz(self):
        data = tr.trace_note(next(REPO.glob("Arrays_and_Hashing/128.*.md")), self.examples["128"])
        assert data is not None
        self.assertEqual(data["views"], [])
        self.assertGreaterEqual(len(data["quiz"]), tr.MIN_QUIZ)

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


@unittest.skipUnless(shutil.which("node"), "no Node.js on PATH")
class PlayerTest(unittest.TestCase):
    def node(self, script):
        done = subprocess.run(["node", "-e", f"const Q = require({json.dumps(str(QUIZ_JS))});\n{script}"],
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def test_the_player_cannot_pass_a_question_until_it_is_answered(self):
        out = self.node("""
const qs = [{at: 3}, {at: 7}];
console.log(JSON.stringify([
  Q.clamp(qs, [], 0, 10), Q.clamp(qs, [], 3, 4), Q.clamp(qs, [1], 3, 4), Q.clamp(qs, [1], 4, 10),
  Q.clamp(qs, [], 5, 2), Q.questionAt(qs, 7), Q.questionAt(qs, 5)]));""")
        self.assertEqual(out, [3, 3, 4, 7, 2, 1, -1])

    def test_explanations_use_the_values_on_screen(self):
        out = self.node("""
const fmt = v => String(v);
const now = {line: 9, vars: {zeros: 2, k: 1}, nodes: {}}, next = {line: 10, vars: {zeros: 1, k: 1}, nodes: {}};
console.log(JSON.stringify([
  Q.explain({kind: "branch", loop: true, uses: ["zeros", "k"], options: ["True", "False"], answer: 0}, now, next, fmt),
  Q.explain({kind: "value", name: "zeros", options: ["1", "2"], answer: 0}, now, next, fmt),
  Q.explain({kind: "value", name: "fresh", options: ["1", "2"], answer: 1}, now, next, fmt),
  Q.prompt({kind: "value", name: "left"}, 11)]));""")
        self.assertEqual(out, [
            "zeros = 2, k = 1, so it is True: the loop body runs (line 10 is next).",
            "zeros was 2 and is now 1.", "fresh is now 2.", "After line 11 runs, what is left?"])


if __name__ == "__main__":
    unittest.main()
