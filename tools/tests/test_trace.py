"""Pointer animations: what tools/site/trace_code.py reads from a solution, what trace_run.py records, and
where trace_page.py puts the player."""
import ast
import html
import json
import re
import sys
import tomllib
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools"), str(REPO / "tools" / "site")]

import build_site  # noqa: E402
import trace_code as tc  # noqa: E402
import trace_page  # noqa: E402
import trace_run as tr  # noqa: E402

WINDOW = '''from typing import List


class Solution:
    def longestOnes(self, nums: List[int], k: int) -> int:
        n = len(nums)
        left = zeros = best = 0
        for right, value in enumerate(nums):
            zeros += value == 0
            while zeros > k:
                zeros -= nums[left] == 0
                left += 1
            best = max(best, right - left + 1)
        return best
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

ANSWER = '''class Solution:
    def minSpeed(self, piles, h):
        lo, hi = 1, max(piles)
        while lo < hi:
            mid = (lo + hi) // 2
            if sum((p + mid - 1) // mid for p in piles) <= h:
                hi = mid
            else:
                lo = mid + 1
        return lo
'''


def method(code, name=None):
    func = tc.solution_method(code, name)
    assert func is not None
    return func


class ReadCodeTest(unittest.TestCase):
    def test_index_and_enumerate_names_are_pointers_but_lengths_and_annotations_are_not(self):
        found, cells = tc.pointers(method(WINDOW))
        self.assertEqual(found, {"nums": ["right", "left"]})
        self.assertEqual(cells, {})

    def test_offsets_grids_and_lo_hi_partners(self):
        code = '''class Solution:
    def f(self, word: str, grid, nums):
        lo, hi = 0, len(nums) - 1
        x = nums[hi] + nums[lo + 1]
        for i, ch in enumerate(word, 1):
            x += word[i - 1] == ch
        for r in range(len(grid)):
            x += grid[r][r - 1]
        return x
'''
        found, cells = tc.pointers(method(code))
        self.assertEqual(found["nums"], ["hi", "lo"])  # lo only as lo + 1, so the bare partner of hi wins
        self.assertEqual(found["word"], ["i - 1"])  # enumerate(word, 1) counts from 1: no bare i
        self.assertEqual(cells, {"grid": [["r", "r - 1"]]})  # the column keeps its offset

    def test_grid_cells_keep_their_offsets_and_hi_set_to_len_is_an_open_end(self):
        code = '''class Solution:
    def f(self, mat, nums):
        lo, hi = 0, len(nums)
        right = len(nums) - 1
        mid, j = 1, 0
        return mat[mid - 1][j] + mat[mid][j] + nums[lo] + nums[right]
'''
        func = method(code)
        _, cells = tc.pointers(func)
        self.assertEqual(cells, {"mat": [["mid", "j"], ["mid - 1", "j"]]})  # the bare cell first
        self.assertEqual(tc.open_ends(func), {"hi"})

    def test_the_midpoint_of_a_pair(self):
        self.assertEqual(tc.midpoint(method(ANSWER), "lo", "hi"), "mid")

    def test_dry_run_input_must_name_every_parameter(self):
        text = "## Dry Run\n\n`nums = [0,1,1]`, `k = 1`\n\n| a |\n"
        self.assertEqual(tc.dry_run_input(text, ["nums", "k"]), {"nums": [0, 1, 1], "k": 1})
        self.assertIsNone(tc.dry_run_input(text, ["nums", "k", "extra"]))
        self.assertIsNone(tc.dry_run_input("## Dry Run\n\nprose only\n", ["nums"]))

    def test_example_input_needs_plain_json_parameters(self):
        entry = {"kind": "function", "cases": [{"input": ["[1,2]", '"ab"']}], "params": ["integer[]", "string"]}
        self.assertEqual(tc.example_input(entry, ["a", "s"]), {"a": [1, 2], "s": "ab"})
        self.assertIsNone(tc.example_input({**entry, "params": ["Node", "string"]}, ["a", "s"]))  # a graph node


class RecordTest(unittest.TestCase):
    def test_steps_hold_only_what_changed_and_the_return_value(self):
        steps, returned, nodes = tr.record(WINDOW, "longestOnes", {"nums": [0, 1, 1, 0, 0, 1], "k": 1})
        self.assertEqual(returned, 3)
        self.assertFalse(nodes)
        self.assertEqual(steps[0]["v"], {"nums": [0, 1, 1, 0, 0, 1], "k": 1})
        self.assertTrue(all(set(s) <= {"l", "v"} for s in steps))
        lines = WINDOW.split("\n")
        self.assertIn("for right", lines[steps[2]["l"] - 1])
        self.assertNotIn("nums", steps[1]["v"])  # unchanged since step 0

    def test_a_run_past_the_step_limit_is_refused(self):
        with self.assertRaises(tr.TooLong):
            tr.record(WINDOW, "longestOnes", {"nums": [1] * 50, "k": 0}, max_steps=20)

    def test_linked_list_nodes_get_stable_numbers_and_their_changes(self):
        sys.path.insert(0, str(REPO / "tools" / "verify"))
        import harness
        steps, returned, nodes = tr.record(REVERSE, "reverseList", {"head": harness.build_list([1, 2, 3])})
        self.assertTrue(nodes)
        self.assertEqual(steps[0]["n"], {"0": [1, 1], "1": [2, 2], "2": [3, None]})
        flips = [s["n"] for s in steps[1:] if "n" in s]
        self.assertEqual(flips[0], {"0": [1, None]})
        self.assertEqual(returned, {"r": "[3, 2, 1]"})

    def test_plain_values_are_json_safe(self):
        rec = tr.Recorder()
        self.assertEqual(rec.plain(float("inf")), {"r": "inf"})
        self.assertEqual(rec.plain((1, 2)), [1, 2])
        self.assertEqual(rec.plain([[1, 2], [3, 4]]), [[1, 2], [3, 4]])
        self.assertEqual(rec.plain({"a": 1}), {"r": "{'a': 1}"})
        json.dumps([rec.plain(v) for v in (None, True, 2.5, "s" * 100, set(range(100)))], allow_nan=False)


class ViewsTest(unittest.TestCase):
    def test_window_pointers_come_first_and_bound_a_window(self):
        steps, _, _ = tr.record(WINDOW, "longestOnes", {"nums": [0, 1, 1], "k": 1})
        self.assertEqual(tr.views_for(method(WINDOW), steps, False), [
            {"kind": "array", "name": "nums", "pointers": ["left", "right"], "cells": [], "window": ["left", "right"]}])

    def test_a_half_open_search_is_marked_open(self):
        code = '''class Solution:
    def searchInsert(self, nums, target):
        lo, hi = 0, len(nums)
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] < target:
                lo = mid + 1
            else:
                hi = mid
        return lo
'''
        steps, returned, _ = tr.record(code, "searchInsert", {"nums": [1, 3, 5, 6], "target": 2})
        self.assertEqual(returned, 1)
        view = tr.views_for(method(code), steps, False)[0]
        self.assertEqual((view["window"], view.get("open")), (["lo", "hi"], True))

    def test_binary_search_on_the_answer_gets_a_number_line(self):
        steps, returned, _ = tr.record(ANSWER, "minSpeed", {"piles": [3, 6, 7, 11], "h": 8})
        self.assertEqual(returned, 4)
        self.assertEqual(tr.views_for(method(ANSWER), steps, False),
                         [{"kind": "range", "pair": ["lo", "hi"], "mid": "mid"}])

    def test_a_real_note_from_its_dry_run(self):
        path = next(REPO.glob("Sliding_Window/1004.*.md"))
        examples = json.loads(trace_page.EXAMPLES.read_text(encoding="utf-8"))
        data = tr.trace_note(path, examples["1004"])
        assert data is not None
        self.assertEqual(data["source"], "dry run")
        self.assertEqual(data["input"], "nums = [0, 1, 1, 0, 0, 1], k = 1")
        self.assertEqual(data["returned"], 3)
        self.assertEqual(data["views"][0]["window"], ["left", "right"])
        ast.parse("\n".join(data["code"]))

    def test_a_solution_that_changes_its_input_shows_the_input_it_was_given(self):
        path = next(REPO.glob("Graphs/200.*.md"))
        examples = json.loads(trace_page.EXAMPLES.read_text(encoding="utf-8"))
        data = tr.trace_note(path, examples["200"])
        assert data is not None
        self.assertIn('"1"', data["input"])
        self.assertEqual(data["steps"][0]["v"]["grid"], json.loads(data["input"].split(" = ", 1)[1]))


class PageTest(unittest.TestCase):
    def test_the_player_goes_right_under_the_dry_run_heading(self):
        text = "# 1. X\n\n## Dry Run\n\n`a = 1`\n\n## Test Cases\n"
        data = {"input": "a = 1", "note": "it's <b> & \"quoted\""}
        out = trace_page.inject(text, data)
        lines = out.split("\n")
        at = lines.index("## Dry Run")
        self.assertEqual(lines[at + 1], "")
        box = re.fullmatch(r'<div class="nb-trace" data-trace="([^"]*)"></div>', lines[at + 2])
        assert box is not None
        self.assertEqual(json.loads(html.unescape(box.group(1))), data)
        self.assertEqual(trace_page.inject(text, None), text)
        self.assertEqual(trace_page.inject("# 1. X\n\n## Approach\n", data), "# 1. X\n\n## Approach\n")

    def test_render_adds_the_player_only_with_data(self):
        rel = Path("Sliding_Window/1004.Max_Consecutive_Ones_III.md")
        text = (REPO / rel).read_text(encoding="utf-8")
        self.assertNotIn("nb-trace", build_site.render(text, rel, {rel}))
        self.assertIn('<div class="nb-trace" data-trace=', build_site.render(text, rel, {rel}, trace={"a": 1}))

    def test_the_site_loads_the_player_after_its_views(self):
        config = tomllib.loads((REPO / "zensical.toml").read_text(encoding="utf-8"))["project"]
        scripts = config["extra_javascript"]
        order = ["javascripts/trace-draw.js", "javascripts/trace-nodes.js", "javascripts/trace-quiz.js",
                 "javascripts/trace.js"]
        self.assertEqual([s for s in scripts if s in order], order)
        styles = ["stylesheets/trace.css", "stylesheets/trace-nodes.css", "stylesheets/trace-quiz.css"]
        self.assertEqual([s for s in config["extra_css"] if s in styles], styles)
        for asset in order + styles:
            self.assertTrue((REPO / "tools" / "site" / "assets" / asset).is_file(), asset)


if __name__ == "__main__":
    unittest.main()
