"""Call trees: what tools/site/tree_run.py records from a recursive solution, where tree_page.py puts the player,
and the replay state in tools/site/assets/javascripts/trace-tree.js (run under Node.js when it is on PATH)."""
import json
import shutil
import subprocess
import sys
import tomllib
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools"), str(REPO / "tools" / "site"), str(REPO / "tools" / "verify")]

import build_site  # noqa: E402
import trace_page  # noqa: E402
import tree_page  # noqa: E402
import tree_run as tr  # noqa: E402

TREE_JS = REPO / "tools" / "site" / "assets" / "javascripts" / "trace-tree.js"

FIB = '''class Solution:
    def fib(self, n):
        if n < 2:
            return n
        return self.fib(n - 1) + self.fib(n - 2)
'''

CACHED = '''from functools import cache
from typing import List


class Solution:
    def climbStairs(self, n: int) -> int:
        @cache
        def ways(i):
            if i <= 1:
                return 1
            return ways(i - 1) + ways(i - 2)
        return ways(n)
'''

MEMO = '''class Solution:
    def climbStairs(self, n):
        memo = {}

        def ways(i):
            if i in memo:
                return memo[i]
            memo[i] = 1 if i <= 1 else ways(i - 1) + ways(i - 2)
            return memo[i]
        return ways(n)
'''

SUBSETS = '''class Solution:
    def subsets(self, nums):
        out, path = [], []

        def go(i):
            if i == len(nums):
                out.append(path[:])
                return
            go(i + 1)
            path.append(nums[i])
            go(i + 1)
            path.pop()
        go(0)
        return out
'''


def record(code, method, **args):
    calls = tr.record(code, method, args)
    assert calls is not None
    return calls


class FindTest(unittest.TestCase):
    def test_functions_that_call_themselves(self):
        self.assertEqual(tr.recursive_functions(FIB), [("fib", 2, False)])
        self.assertEqual(tr.recursive_functions(CACHED), [("ways", 7, False)])  # the decorator's line
        self.assertEqual(tr.recursive_functions(MEMO), [("ways", 5, True)])
        self.assertEqual(tr.recursive_functions("class Solution:\n    def f(self, n):\n        return n\n"), [])


class RecordTest(unittest.TestCase):
    def test_plain_recursion_marks_the_work_done_again(self):
        calls = record(FIB, "fib", n=5)
        self.assertEqual((len(calls.nodes), calls.returned_value, calls.cut), (15, 5, False))
        self.assertEqual(len(calls.events), 30)
        self.assertEqual(calls.nodes[0]["args"], {"n": "5"})
        self.assertEqual(calls.nodes[0]["ret"], "5")
        self.assertEqual(sum(bool(n.get("repeat")) for n in calls.nodes), 9)
        self.assertFalse(any(n.get("hit") for n in calls.nodes))

    def test_functools_cache_hits_are_recorded_and_the_real_cache_is_back_after(self):
        import functools
        real = functools.cache
        calls = record(CACHED, "climbStairs", n=5)
        hits = [n for n in calls.nodes if n.get("hit")]
        self.assertEqual([h["args"] for h in hits], [{"i": "1"}, {"i": "2"}, {"i": "3"}])
        self.assertEqual([e[0] for e in calls.events].count("h"), 3)
        self.assertEqual(calls.returned_value, 8)
        self.assertIs(functools.cache, real)

    def test_an_explicit_memo_lookup_is_a_hit(self):
        calls = record(MEMO, "climbStairs", n=4)
        self.assertEqual(sum(bool(n.get("hit")) for n in calls.nodes), 2)

    def test_backtracking_with_state_outside_the_arguments_has_no_repeats(self):
        calls = record(SUBSETS, "subsets", nums=[1, 2])
        self.assertEqual(len(calls.nodes), 7)
        self.assertFalse(any(n.get("repeat") or n.get("hit") for n in calls.nodes))

    def test_drawing_stops_after_max_calls(self):
        with mock.patch.object(tr, "MAX_CALLS", 10):
            calls = record(FIB, "fib", n=10)
        self.assertTrue(calls.cut)
        self.assertEqual(len(calls.nodes), 10)

    def test_layout_and_varying_arguments(self):
        nodes = [{"id": 0, "parent": None, "args": {"a": "1", "k": "9"}},
                 {"id": 1, "parent": 0, "args": {"a": "2", "k": "9"}},
                 {"id": 2, "parent": 0, "args": {"a": "3", "k": "9"}}]
        self.assertEqual(tr.layout(nodes), 2)
        self.assertEqual([(n["x"], n["depth"]) for n in nodes], [(0.5, 0), (0, 1), (1, 1)])
        tr.varying(nodes)
        self.assertEqual([n["args"] for n in nodes], ["a=1", "a=2", "a=3"])


class NotesTest(unittest.TestCase):
    def setUp(self):
        self.examples = json.loads(trace_page.EXAMPLES.read_text(encoding="utf-8"))

    def test_a_tiny_example_is_retried_with_a_bigger_number(self):
        data = tr.tree_note(next(REPO.glob("DP/70.*.md")), self.examples["70"])
        assert data is not None
        self.assertEqual(data["source"], "bigger")
        self.assertGreaterEqual(sum(len(t["nodes"]) for t in data["trees"]), tr.SMALL_TREE)

    def test_a_note_without_recursion_gets_none(self):
        self.assertIsNone(tr.tree_note(next(REPO.glob("Sliding_Window/1004.*.md")), self.examples["1004"]))


class PageTest(unittest.TestCase):
    def test_the_call_tree_sits_under_the_pointer_animation(self):
        rel = Path("Math/509.Fibonacci_Number.md")
        text = (REPO / rel).read_text(encoding="utf-8")
        out = build_site.render(text, rel, {rel}, trace={"a": 1}, calls={"b": 2})
        self.assertLess(out.index('class="nb-trace"'), out.index('class="nb-calls"'))
        self.assertNotIn("nb-calls", build_site.render(text, rel, {rel}))
        self.assertEqual(tree_page.inject("# 1. X\n", {"b": 2}), "# 1. X\n")

    def test_the_site_loads_the_player(self):
        config = tomllib.loads((REPO / "zensical.toml").read_text(encoding="utf-8"))["project"]
        self.assertIn("javascripts/trace-tree.js", config["extra_javascript"])
        self.assertIn("stylesheets/trace-tree.css", config["extra_css"])
        for asset in ("javascripts/trace-tree.js", "stylesheets/trace-tree.css"):
            self.assertTrue((REPO / "tools" / "site" / "assets" / asset).is_file(), asset)


@unittest.skipUnless(shutil.which("node"), "no Node.js on PATH")
class PlayerTest(unittest.TestCase):
    def test_replay_state_and_words(self):
        script = f"""const T = require({json.dumps(str(TREE_JS))});
const tree = {{name: "fib", nodes: [{{parent: null, args: "n=2", ret: "1"}}, {{parent: 0, args: "n=1", ret: "1"}},
  {{parent: 0, args: "n=0", ret: "0", hit: true}}]}};
const ev = [["c", 0], ["c", 1], ["r", 1], ["h", 2], ["r", 0]];
const s = T.stateAt(ev, 2), t = T.stateAt(ev, 4);
console.log(JSON.stringify([s.open, Object.keys(s.done), t.open, Object.keys(t.done).sort(), t.last,
  T.describe(tree, ev, 2), T.describe(tree, ev, 3), T.describe(tree, ev, 4)]));"""
        done = subprocess.run(["node", "-e", script], capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(json.loads(done.stdout), [
            [0, 1], [], [0], ["1", "2"], 2, "Call fib(n=1), from fib(n=2).", "fib(n=1) returns 1.",
            "fib(n=0) is in the memo: 0 at once, no calls below it."])


if __name__ == "__main__":
    unittest.main()
