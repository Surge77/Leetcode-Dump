"""Brute force vs optimized: the grown inputs (tools/site/race_inputs.py), the measuring (race_run.py), the
worker pool (race_pool.py) and the box on the page (race_page.py)."""
import random
import re
import sys
import tempfile
import time
import tomllib
import unittest
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools"), str(REPO / "tools" / "site"), str(REPO / "tools" / "verify")]

import build_site  # noqa: E402
import race_inputs as ri  # noqa: E402
import race_page as rp  # noqa: E402
import race_pool  # noqa: E402
import race_run as rr  # noqa: E402

BRUTE = '''class Solution:
    def longestOnes(self, nums, k):
        best = 0
        for start in range(len(nums)):
            zeros = 0
            for end in range(start, len(nums)):
                zeros += nums[end] == 0
                if zeros > k:
                    break
                best = max(best, end - start + 1)
        return best
'''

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

NOTE = """# 1004. Max Consecutive Ones III

## Approach Ladder

| Step | Idea | Time | Space |
|---|---|---|---|
| Brute force | Every start. | O(n²) | O(1) |
| Optimal | Window. | O(n) | O(1) |

## Dry Run

`nums = [0,1,1,0,0,1,1,1,0,1]`, `k = 2`

## Code Snippet (Brute Force)

```python
{brute}```

## Code Snippet (Optimized)

```python
{best}```
"""


def grow(value, n, rng) -> Any:
    out = ri.grow(value, n, rng)
    assert out is not None
    return out


def write_note(folder, brute=BRUTE, best=WINDOW):
    path = Path(folder) / "1004.Max_Consecutive_Ones_III.md"
    path.write_text(NOTE.format(brute=brute, best=best), encoding="utf-8")
    return path


class InputsTest(unittest.TestCase):
    def test_integers_keep_what_the_example_shows(self):
        rng = random.Random(1)
        grown = grow([1, 3, 5, 7], 40, rng)
        self.assertEqual((len(grown), grown, len(set(grown))), (40, sorted(grown), 40))  # sorted, distinct
        self.assertEqual(sorted(grow([2, 0, 1], 12, rng)), list(range(12)))  # a permutation of 0..n-1
        self.assertEqual(sorted(grow([3, 1, 2], 9, rng)), list(range(1, 10)))  # of 1..n
        self.assertTrue(set(grow([0, 1, 1, 0], 50, rng)) <= {0, 1})  # the value range
        self.assertTrue(set(grow("abca", 30, rng)) <= set("abc"))
        self.assertTrue(set(grow(["eat", "tea"], 9, rng)) <= {"eat", "tea"})

    def test_grids_grow_both_ways_and_pairs_grow_in_number(self):
        rng = random.Random(2)
        grid = grow([["1", "0"], ["0", "1"]], 64, rng)
        self.assertEqual((len(grid), len(grid[0])), (8, 8))
        pairs = grow([[1, 3], [2, 6], [8, 10]], 20, rng)
        self.assertEqual(len(pairs), 20)
        self.assertTrue(all(a <= b for a, b in pairs) and pairs == sorted(pairs))
        self.assertEqual(ri.size_of({"grid": grid}), 64)
        self.assertEqual(ri.size_of({"intervals": pairs}), 20)

    def test_k_grows_with_the_input_and_other_numbers_stay(self):
        rng = random.Random(3)
        out: Any = ri.scaled({"nums": [0, 1, 1, 0], "k": 2, "target": 9}, 40, rng)
        assert out is not None
        self.assertEqual((len(out["nums"]), out["k"], out["target"]), (40, 20, 9))
        self.assertEqual(ri.scaled({"n": 3}, 16, rng), {"n": 16})  # a lone number is the size
        self.assertIsNone(ri.scaled({"n": 3}, 16, rng, "tiled"))
        self.assertIsNone(ri.scaled({"a": 1, "b": 2}, 16, rng))

    def test_tiled_repeats_the_example(self):
        self.assertEqual(ri.scaled({"nums": [2, 7, 11], "target": 9}, 7, random.Random(0), "tiled"),
                         {"nums": [2, 7, 11, 2, 7, 11, 2], "target": 9})


class MeasureTest(unittest.TestCase):
    def test_steps_count_helpers_and_recursion(self):
        code = '''class Solution:
    def f(self, n):
        def down(k):
            if k == 0:
                return 0
            return 1 + down(k - 1)
        return down(n)
'''
        lines, out = rr.count_lines(code, "f", {"n": 5})
        self.assertEqual(out, 5)
        self.assertEqual(lines, 2 + 6 * 2)  # `def down` and `return down(n)`, then 2 lines in each of 6 calls

    def test_a_run_past_the_step_limit_stops(self):
        with self.assertRaises(rr.TooLong):
            rr.count_lines(BRUTE, "longestOnes", {"nums": [1] * 100, "k": 0}, limit=50)

    def test_answers_agree_in_any_order(self):
        self.assertTrue(rr.agree([[1, 2], [0, 3]], [[0, 3], [1, 2]]))
        self.assertTrue(rr.agree({3, 1}, {1, 3}))
        self.assertFalse(rr.agree([1, 2], [1, 3]))

    def test_a_note_races_on_its_dry_run_input_then_on_grown_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            parts = list(rr.race_note(write_note(tmp), None, seed=1004))
        same = parts[0]["same"]
        self.assertEqual((same["source"], same["agree"]), ("dry run", True))
        self.assertGreater(same["brute"], same["optimized"])
        points: Any = parts[-1]["points"]
        self.assertTrue(rr.telling(points) and rr.consistent(points))
        b, o = rr.per_doubling(points, 3), rr.per_doubling(points, 4)
        assert b is not None and o is not None
        self.assertGreater(b, o)  # O(n^2) grows faster than O(n)
        self.assertTrue(all(n2 == 2 * n1 for (n1, *_), (n2, *_) in zip(points, points[1:])))

    def test_a_lucky_input_is_replaced_and_a_dip_is_never_charted(self):
        linear = ("class Solution:\n    def longestOnes(self, nums, k):\n        for i, v in enumerate(nums):\n"
                  "            if v == k:\n                return True\n        return False\n")
        note_text = NOTE.replace("`nums = [0,1,1,0,0,1,1,1,0,1]`, `k = 2`", "`nums = [-1,0,3,5,9,12]`, `k = 9`")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "704.Binary_Search.md"
            path.write_text(note_text.format(brute=linear, best=linear), encoding="utf-8")
            note = rr.Note(path, None)
            for seed in range(5):
                points: Any = list(rr.growth(note, "shaped", seed))[-1]
                drops = [a[1] / b[1] for b, a in zip(points, points[1:])]
                self.assertGreater(min(drops), 0.5, "an early hit on a bigger input is drawn again")
        self.assertFalse(rr.smooth([[4, 9, 9, 4e-6, 1e-6], [8, 9, 9, 1e-6, 1e-6]]))
        self.assertTrue(rr.smooth([[4, 9, 9, 4e-6, 1e-6], [8, None, 9, None, 1e-6]]))

    def test_a_chart_that_would_teach_the_opposite_is_not_kept(self):
        flat = [[n, 10, 10, 1e-6 * n, 1e-6 * n * n] for n in (4, 8, 16, 32)]
        self.assertFalse(rr.consistent(flat))
        self.assertFalse(rr.telling([[4, 1, 1, 1e-6, 1e-6], [8, 1, 1, 1e-6, 1e-6], [16, 1, 1, 1e-6, 1e-6]]))


class PoolTest(unittest.TestCase):
    def test_a_note_stuck_inside_a_builtin_is_killed_and_the_rest_still_run(self):
        stuck = '''import itertools


class Solution:
    def longestOnes(self, nums, k):
        return sum(itertools.repeat(1, 10 ** 15))
'''
        with tempfile.TemporaryDirectory() as tmp:
            good = write_note(tmp)
            bad_dir = Path(tmp, "bad")
            bad_dir.mkdir()
            bad = write_note(bad_dir, brute=stuck)
            start = time.monotonic()
            out = race_pool.run_all([("1", str(bad), None), ("2", str(good), None)], jobs=1, note_seconds=3)
        self.assertLess(time.monotonic() - start, 60)
        self.assertNotIn("1", out)
        self.assertIn("same", out["2"])


    def test_the_whole_run_stops_at_its_deadline(self):
        stuck = ('class Solution:\n    def longestOnes(self, nums, k):\n'
                 '        return sum(__import__("itertools").repeat(1, 10 ** 15))\n')
        with tempfile.TemporaryDirectory() as tmp:
            bad = write_note(tmp, brute=stuck)
            start = time.monotonic()
            out = race_pool.run_all([("1", str(bad), None), ("2", str(bad), None)], jobs=1, note_seconds=60,
                                    total_seconds=3)
        self.assertLess(time.monotonic() - start, 30)
        self.assertEqual(out, {})

    @unittest.skipUnless(sys.platform.startswith("linux"), "memory limits are set on Linux only")
    def test_a_worker_cannot_fill_the_memory(self):
        hog = 'class Solution:\n    def longestOnes(self, nums, k):\n        return len(bytearray(4 * 10 ** 9))\n'
        with tempfile.TemporaryDirectory() as tmp:
            bad = write_note(tmp, brute=hog)
            start = time.monotonic()
            out = race_pool.run_all([("1", str(bad), None)], jobs=1, note_seconds=60)
        self.assertLess(time.monotonic() - start, 30)  # MemoryError at once, not a 60 s kill
        self.assertNotIn("1", out)  # the brute force failed on the note's own input


class PageTest(unittest.TestCase):
    def test_hidden_loops_are_named_and_scalar_max_is_not_one(self):
        code = "class S:\n    def f(self, a, k):\n        b = max(a[0:k])\n        c = max(b, 1)\n" \
               "        return sum(x for x in a) + len(sorted(a))\n"
        self.assertEqual(rp.hidden_loops(code), ["max", "slice", "sorted"])
        self.assertEqual(rp.listing(["max", "slice", "sorted"]), "max(), slices like a[i:j] and sorted()")
        out = rp.widget({"same": {"input": "a = [1]", "source": "dry run", "brute": 2, "optimized": 1, "agree": True}},
                        codes=(code, "class S:\n    pass\n"))
        self.assertIn("Brute force uses max(), slices like a[i:j] and sorted(): each call is one step", out)

    def test_stated_complexities_come_from_the_ladder(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = write_note(tmp).read_text(encoding="utf-8")
        self.assertEqual(rp.stated(text), ("O(n²)", "O(n)"))
        self.assertIsNone(rp.stated("| Step | Idea | Time |\n| Optimal | x | O(n) |"))

    def test_a_slower_optimized_solution_is_explained(self):
        def why(brute_time, best_time, brute_space, names=()):
            ladder = (f"| Brute force | x | {brute_time} | {brute_space} |\n| Optimal | y | {best_time} | O(1) |")
            return rp.slower_why([[4, 1, 1, 1e-6, 1e-6], [8, 1, 1, 1e-6, 3e-6]], ladder, list(names))
        self.assertIn("saves is memory (O(1) instead of O(n))", why("O(n)", "O(n)", "O(n)"))
        self.assertIn("its sorted() runs in C", why("O(n log n)", "O(n)", "O(n)", ["slice", "sorted"]))
        self.assertIn("need not reach it", why("O(n²)", "O(n)", "O(n)"))
        self.assertEqual(rp.slower_why([[4, 1, 1, 3e-6, 1e-6]], "", []), "", "the usual case needs no excuse")
        squares = "def f(a):\n    a.sort()\n    return sorted(x * x for x in a)\n"
        self.assertEqual(rp.hidden_loops(squares), ["sort", "sorted"])

    def test_the_box_goes_at_the_end_of_the_approach_ladder(self):
        race = {"same": {"input": "nums = [1]", "source": "dry run", "brute": 30, "optimized": 10, "agree": True},
                "points": [[n, n * n, n, 1e-6 * n * n, 1e-6 * n] for n in (4, 8, 16, 32)], "mode": "shaped"}
        with tempfile.TemporaryDirectory() as tmp:
            text = write_note(tmp).read_text(encoding="utf-8")
        out = rp.inject(text, race, rp.solution_codes(text))
        lines = out.split("\n")
        box = lines.index('<div class="nb-race" data-search-exclude>')
        self.assertTrue(lines[box - 2].startswith("| Optimal"))
        self.assertEqual(lines[box - 1], "")
        end = lines.index("</div>", box)
        self.assertEqual(lines[end + 1], "")
        self.assertEqual(next(line for line in lines[end + 1:] if line), "## Dry Run")
        self.assertNotIn("", lines[box:end])  # one raw HTML block for Markdown
        html_box = "\n".join(lines[box:end + 1])
        self.assertIn("3.0× fewer steps", html_box)
        self.assertIn("brute force ×4.0 (like n²), optimized ×2.0 (like n)", html_box)
        self.assertIn("states O(n²) and O(n)", html_box)
        self.assertEqual(html_box.count("<circle"), 8)
        self.assertEqual(rp.inject(text, None), text)
        self.assertEqual(rp.inject("# 1. X\n\n## Dry Run\n", race), "# 1. X\n\n## Dry Run\n")

    def test_small_inputs_and_missing_charts_read_correctly(self):
        race = {"same": {"input": "n = 2", "source": "example", "brute": 5, "optimized": 9, "agree": True}}
        out = rp.widget(race)
        self.assertIn("brute force takes no more steps", out)
        self.assertIn("LeetCode's first example", out)
        self.assertNotIn("<svg", out)
        self.assertEqual(rp.seconds(0.0123), "12.3 ms")
        self.assertEqual(rp.seconds(4e-7), "400 ns")

    def test_render_adds_the_box_only_with_data(self):
        rel = Path("Sliding_Window/1004.Max_Consecutive_Ones_III.md")
        text = (REPO / rel).read_text(encoding="utf-8")
        race = {"same": {"input": "nums = [1]", "source": "dry run", "brute": 3, "optimized": 2, "agree": True}}
        self.assertNotIn("nb-race", build_site.render(text, rel, {rel}))
        self.assertEqual(len(re.findall(r'class="nb-race"', build_site.render(text, rel, {rel}, race=race))), 1)

    def test_the_site_loads_the_styles(self):
        config = tomllib.loads((REPO / "zensical.toml").read_text(encoding="utf-8"))["project"]
        self.assertIn("stylesheets/race.css", config["extra_css"])
        self.assertTrue((REPO / "tools" / "site" / "assets" / "stylesheets" / "race.css").is_file())


if __name__ == "__main__":
    unittest.main()
