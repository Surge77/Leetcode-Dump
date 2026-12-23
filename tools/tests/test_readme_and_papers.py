"""The README's generated numbers (tools/notebook/render.py) and the random mock papers (tools/judge/paper.py)."""
import random
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
sys.path.insert(0, str(REPO / "tools" / "judge"))

import build_index  # noqa: E402
import paper  # noqa: E402


class GeneratedReadmeTest(unittest.TestCase):
    def test_stats_block_reflects_the_notes(self):
        notes = build_index.checked_notes()
        block = build_index.render_stats(notes)
        self.assertIn(f"| LeetCode notes | {len(notes)} (", block)
        readme = f"intro\n{build_index.STATS_START}\nstale\n{build_index.STATS_END}\noutro"
        self.assertEqual(build_index.with_stats(readme, notes), f"intro\n{block}\noutro")


class PaperTest(unittest.TestCase):
    def test_held_out_mocks_only_appear_in_the_final_paper(self):
        keys = [f"M{t}Q{q}" for t in range(1, 11) for q in (1, 2, 3)]
        normal, final = paper.pool(keys, False), paper.pool(keys, True)
        self.assertFalse({k.split("Q")[0] for k in normal} & paper.HOLDOUT)
        self.assertEqual({k.split("Q")[0] for k in final}, paper.HOLDOUT)
        self.assertEqual(len(paper.pick(final, random.Random(0))), 3)


if __name__ == "__main__":
    unittest.main()
