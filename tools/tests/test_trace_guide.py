"""Guidance in the Dry Run section: the "What just happened" sentences (tools/site/trace_say.py), the label over
the written dry run (trace_page.label_written), and the "How to read this" key (trace-help.js, under Node.js)."""
import json
import shutil
import subprocess
import sys
import tomllib
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools"), str(REPO / "tools" / "site"), str(REPO / "tools" / "verify")]

import harness  # noqa: E402
import trace_code as tc  # noqa: E402
import trace_page  # noqa: E402
import trace_run as tr  # noqa: E402
import trace_say as ts  # noqa: E402

HELP_JS = REPO / "tools" / "site" / "assets" / "javascripts" / "trace-help.js"

WINDOW = '''class Solution:
    def longestOnes(self, nums, k):
        left = zeros = best = 0
        for right, value in enumerate(nums):
            zeros += value == 0
            while zeros > k:
                zeros -= nums[left] == 0
                left += 1
            best = max(best, right - left + 1)
        return best
'''

BRANCHES = '''class Solution:
    def sign(self, x):
        if x > 0:
            out = 1
        elif x < 0:
            out = -1
        else:
            out = 0
        return out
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


def say(code, **args):
    func = tc.solution_method(code)
    assert func is not None
    steps, returned, _ = tr.record(code, func.name, args)
    return ts.narrate(code, func, steps, returned)


class SayTest(unittest.TestCase):
    def test_one_sentence_per_player_state(self):
        out = say(WINDOW, nums=[0, 1, 0], k=0)
        self.assertIsNone(out[0])
        self.assertEqual(out[1], "Line 3 `left = zeros = best = 0`: left = 0, zeros = 0, best = 0.")
        self.assertEqual(out[2], "Line 4 starts the first pass of the loop: right = 0, value = 0.")
        self.assertEqual(out[3], "Line 5 `zeros += value == 0`: zeros 0 → 1.")
        self.assertEqual(out[4], "Line 6 checks `zeros > k` with zeros = 1, k = 0: True, so the loop body runs.")
        self.assertEqual(out[-1], "Line 10 returns 1. Done.")
        self.assertIn("Line 9 `best = max(best, right - left + 1)`: best stays 0.", out)
        self.assertIn("Line 4: nothing left to loop over, so the loop ends.", out)

    def test_if_elif_else_say_which_part_runs(self):
        self.assertIn("Line 3 checks `x > 0` with x = -2: False, so the elif below is checked.", say(BRANCHES, x=-2))
        self.assertIn("Line 5 checks `x < 0` with x = -2: True, so its block runs.", say(BRANCHES, x=-2))
        self.assertIn("Line 5 checks `x < 0` with x = 0: False, so the else block runs.", say(BRANCHES, x=0))

    def test_relinked_nodes_are_named(self):
        out = say(REVERSE, head=harness.build_list([1, 2]))
        self.assertIn("Line 6 `curr.next = prev`: node(1).next → None.", out)
        self.assertEqual(out[-1], "Line 8 returns [2, 1]. Done.")

    def test_a_real_note_carries_its_sentences(self):
        examples = json.loads(trace_page.EXAMPLES.read_text(encoding="utf-8"))
        data = tr.trace_note(next(REPO.glob("Sliding_Window/1004.*.md")), examples["1004"])
        assert data is not None
        self.assertEqual(len(data["say"]), len(data["steps"]) + 1)
        self.assertTrue(all(isinstance(s, str) and s.startswith("Line ") for s in data["say"][1:]))


class WrittenLabelTest(unittest.TestCase):
    def test_the_written_table_is_labelled_under_the_players(self):
        text = '## Dry Run\n\n<div class="nb-trace" data-trace="{}"></div>\n\n`a = 1`\n\n| x |\n|---|\n| 1 |\n\n## Next\n'
        lines = trace_page.label_written(text).split("\n")
        self.assertEqual(lines[3:5], ["", trace_page.WRITTEN])
        self.assertEqual(trace_page.label_written("## Dry Run\n\n`a = 1`\n\n| x |\n"), "## Dry Run\n\n`a = 1`\n\n| x |\n")
        no_table = '## Dry Run\n\n<div class="nb-calls" data-calls="{}"></div>\n\nprose\n'
        self.assertEqual(trace_page.label_written(no_table), no_table)

    def test_the_site_loads_the_key_before_the_player(self):
        config = tomllib.loads((REPO / "zensical.toml").read_text(encoding="utf-8"))["project"]
        scripts = config["extra_javascript"]
        self.assertLess(scripts.index("javascripts/trace-help.js"), scripts.index("javascripts/trace.js"))
        self.assertIn("stylesheets/trace-guide.css", config["extra_css"])
        for asset in ("javascripts/trace-help.js", "stylesheets/trace-guide.css"):
            self.assertTrue((REPO / "tools" / "site" / "assets" / asset).is_file(), asset)


@unittest.skipUnless(shutil.which("node"), "no Node.js on PATH")
class HelpTest(unittest.TestCase):
    def test_the_key_lists_only_what_this_player_draws(self):
        script = f"""const H = require({json.dumps(str(HELP_JS))});
const win = {{views: [{{kind: "array", name: "nums", pointers: ["left", "right"], cells: [], window: ["left", "right"]}}]}};
const range = {{views: [{{kind: "range", pair: ["lo", "hi"], mid: "mid"}}], quiz: [{{}}]}};
console.log(JSON.stringify([H.items(win).map(i => i[0]), H.items(range).map(i => i[0]), H.items(win)[2][1]]));"""
        done = subprocess.run(["node", "-e", script], capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        win, rng, tags = json.loads(done.stdout)
        self.assertIn("Shaded band", win)
        self.assertNotIn("Number line", win)
        self.assertIn("Number line", rng)
        self.assertIn("Quiz me", rng)
        self.assertNotIn("Coloured tags", rng)
        self.assertIn("left, right", tags)


if __name__ == "__main__":
    unittest.main()
