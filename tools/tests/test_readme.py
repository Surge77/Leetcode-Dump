"""The README's generated numbers (tools/notebook/render.py)."""
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))

import build_index  # noqa: E402


class GeneratedReadmeTest(unittest.TestCase):
    def test_stats_block_reflects_the_notes(self):
        notes = build_index.checked_notes()
        block = build_index.render_stats(notes)
        self.assertIn(f"| LeetCode notes | {len(notes)} (", block)
        readme = f"intro\n{build_index.STATS_START}\nstale\n{build_index.STATS_END}\noutro"
        self.assertEqual(build_index.with_stats(readme, notes), f"intro\n{block}\noutro")


if __name__ == "__main__":
    unittest.main()
