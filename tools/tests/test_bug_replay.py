"""Bug replay: the bugs in tools/bug_replay.json, the partial runs they need (tools/site/trace_run.py), the replay
data (tools/site/bug_run.py) and where bug_page.py puts the player."""
import json
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools"), str(REPO / "tools" / "site"), str(REPO / "tools" / "verify")]

import bug_page  # noqa: E402
import bug_replay  # noqa: E402
import bug_run  # noqa: E402
import build_site  # noqa: E402
import trace_run as tr  # noqa: E402

SEARCH = '''class Solution:
    def search(self, nums, target):
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if nums[mid] == target:
                return mid
            if nums[mid] < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return -1
'''

HELPER_LOOP = '''class Solution:
    def f(self, n):
        def spin():
            while True:
                pass
        return spin()
'''


class DataTest(unittest.TestCase):
    def test_every_bug_applies_and_goes_wrong_on_its_input(self):
        data = bug_replay.load()
        examples = json.loads(bug_replay.EXAMPLES.read_text(encoding="utf-8"))
        self.assertGreaterEqual(sum(map(len, data.values())), 40)
        self.assertEqual(bug_replay.check_all(data, examples, fill=False), [])

    def test_the_file_is_sorted_by_note_number(self):
        keys = list(bug_replay.load())
        self.assertEqual(keys, sorted(keys, key=int))


class VariantTest(unittest.TestCase):
    def test_one_line_found_once_that_still_parses(self):
        self.assertIn("while lo < hi:", bug_run.variant(SEARCH, "while lo <= hi:", "while lo < hi:"))
        with self.assertRaises(bug_run.BadBug):
            bug_run.variant(SEARCH, "mid", "m")  # not once
        with self.assertRaises(bug_run.BadBug):
            bug_run.variant(SEARCH, "hi = mid - 1\n", "hi = mid\n")
        with self.assertRaises(bug_run.BadBug):
            bug_run.variant(SEARCH, "while lo <= hi:", "while lo <= hi")
        self.assertEqual(bug_run.changed_line(SEARCH, "while lo <= hi:"), 4)


class PartialRunTest(unittest.TestCase):
    def test_a_loop_that_never_ends_and_a_crash_keep_their_steps(self):
        stuck = SEARCH.replace("hi = mid - 1", "hi = mid")
        steps, end, _ = tr.record(stuck, "search", {"nums": [1, 3], "target": 2}, max_steps=50, partial=True)
        assert end is not None
        self.assertEqual((len(steps), end["stop"]), (50, "loop"))
        steps, end, _ = tr.record(SEARCH.replace("len(nums) - 1", "len(nums)"), "search",
                                  {"nums": [1, 3], "target": 9}, partial=True)
        assert end is not None
        self.assertEqual(end["stop"], "error")
        self.assertIn("IndexError", end["r"])
        self.assertTrue(steps)
        _, end, _ = tr.record(HELPER_LOOP, "f", {"n": 1}, max_steps=20, partial=True)
        assert end is not None
        self.assertEqual(end["stop"], "loop")  # stopped inside the helper too
        with self.assertRaises(IndexError):
            tr.record(SEARCH.replace("len(nums) - 1", "len(nums)"), "search", {"nums": [1, 3], "target": 9})

    def test_the_split_is_the_first_step_that_differs(self):
        a = [{"l": 1, "v": {"x": 1}}, {"l": 2, "v": {}}, {"l": 3, "v": {"x": 2}}]
        b = [{"l": 1, "v": {"x": 1}}, {"l": 2, "v": {}}, {"l": 4, "v": {}}]
        self.assertEqual(bug_run.split_at(a, b), 2)
        self.assertEqual(bug_run.split_at(a, a[:2]), 2)


class SameTest(unittest.TestCase):
    def test_flat_lists_keep_their_order_and_groups_do_not(self):
        self.assertFalse(bug_run.same([0, 1], [1, 0]))  # a coordinate: [1, 0] is another cell
        self.assertTrue(bug_run.same([[1, 2], [0, 3]], [[0, 3], [1, 2]]))
        self.assertFalse(bug_run.same(3, {"r": "never finishes", "stop": "loop"}))

    def test_a_bug_that_differs_only_in_the_answer_splits_at_the_end(self):
        examples = json.loads(bug_replay.EXAMPLES.read_text(encoding="utf-8"))
        path = next(REPO.glob("Binary_Search/2300.*.md"))
        data = bug_run.replay(path, examples["2300"], bug_replay.load()["2300"][0])
        good, bad = data["runs"]
        self.assertEqual(data["split"], len(good["steps"]))
        self.assertNotEqual(good["end"], bad["end"])
        js = (REPO / "tools/site/assets/javascripts/bug.js").read_text(encoding="utf-8")
        self.assertIn("They differ only in the answer", js)


class ReplayTest(unittest.TestCase):
    def test_a_real_replay(self):
        examples = json.loads(bug_replay.EXAMPLES.read_text(encoding="utf-8"))
        bug = bug_replay.load()["704"][1]
        data = bug_run.replay(next(REPO.glob("Binary_Search/704.*.md")), examples["704"], bug)
        good, bad = data["runs"]
        self.assertEqual((good["label"], bad["label"]), ("Correct", "With the bug"))
        self.assertTrue(bad["end"].startswith("never finishes"))
        self.assertIn("hi = mid", bad["code"][data["line"] - 1])
        self.assertLess(data["split"], len(good["steps"]))
        self.assertTrue(data["watch"].startswith("Always move past"))

    def test_the_bullet_text_loses_its_markup(self):
        text = "## Bugs to Watch\n\n> [!WARNING]\n> * Loop on `lo <= hi`; else bad.\n"
        self.assertEqual(bug_run.bullet(text, "Loop on"), "Loop on `lo <= hi`; else bad.")
        with self.assertRaises(bug_run.BadBug):
            bug_run.bullet(text, "missing")


class PageTest(unittest.TestCase):
    def test_the_replay_goes_at_the_end_of_bugs_to_watch(self):
        text = "# 1. X\n\n## Bugs to Watch\n\n> * a\n\n## Related\n"
        lines = bug_page.inject(text, {"bugs": []}).split("\n")
        at = next(k for k, line in enumerate(lines) if line.startswith('<div class="nb-bugs"'))
        self.assertEqual((lines[at - 2], lines[at - 1]), ("> * a", ""))
        self.assertEqual(next(line for line in lines[at + 1:] if line), "## Related")
        self.assertEqual(bug_page.inject(text, None), text)
        self.assertEqual(bug_page.inject("# 1. X\n", {"bugs": []}), "# 1. X\n")

    def test_render_and_assets(self):
        rel = Path("Binary_Search/704.Binary_Search.md")
        text = (REPO / rel).read_text(encoding="utf-8")
        self.assertIn('class="nb-bugs"', build_site.render(text, rel, {rel}, bugs={"bugs": []}))
        config = tomllib.loads((REPO / "zensical.toml").read_text(encoding="utf-8"))["project"]
        scripts = config["extra_javascript"]
        self.assertLess(scripts.index("javascripts/trace-draw.js"), scripts.index("javascripts/bug.js"))
        self.assertLess(scripts.index("javascripts/bug.js"), scripts.index("javascripts/visuals.js"))
        self.assertIn("stylesheets/bug.css", config["extra_css"])
        self.assertIn(".nb-bugs", (REPO / "tools/site/assets/javascripts/visuals.js").read_text(encoding="utf-8"))

    def test_all_bugs_reads_the_data_file(self):
        examples = json.loads(bug_replay.EXAMPLES.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "bugs.json"
            data.write_text(json.dumps({"704": bug_replay.load()["704"]}), encoding="utf-8")
            out = bug_page.all_bugs(REPO, examples, data)
        self.assertEqual(list(out), [Path("Binary_Search/704.Binary_Search.md")])
        self.assertEqual(len(out[Path("Binary_Search/704.Binary_Search.md")]["bugs"]), 2)


if __name__ == "__main__":
    unittest.main()
