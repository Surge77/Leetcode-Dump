"""The pictures of trees, grids and graphs: how they are drawn, where they go, and that every note's is current."""
import random
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))

import pictures as cli  # noqa: E402
from notebook import pictures  # noqa: E402

NOTE = """## Problem Statement

* **Example:** `root = [1,2,3], k = 2` → `[1,null,3]`
* **Constraints:** `1 ≤ nodes ≤ 10`

## Recognition Signal

## Dry Run

`root = [4,5]`, `k = 1`

| step |
"""


def read_tree(lines):
    """The tree a drawing shows, read back from the arms and slashes: (value, left, right)."""
    grid = [line.ljust(max(map(len, lines))) for line in lines]

    def value_at(row, col):
        """The node on `row` whose value covers `col`."""
        for m in re.finditer(r"(_*)([^ _]+)(_*)", grid[row]):
            if m.start(2) <= col < m.end(2):
                left, right = m.group(1), m.group(3)
                return (int(m.group(2)), value_at(row + 2, m.start() - 1) if left else None,
                        value_at(row + 2, m.end()) if right else None)
        raise AssertionError(f"no value at row {row}, column {col}")

    return value_at(0, next(i for i, c in enumerate(grid[0]) if c not in " _"))


def plain(node):
    return node and (node[0], plain(node[1]), plain(node[2]))


class DrawTest(unittest.TestCase):
    def test_a_tree_and_its_one_sided_nodes(self):
        self.assertEqual(pictures.tree([3, 9, 20, None, None, 15, 7]),
                         [" _3____", "/      \\", "9     _20_", "     /    \\", "    15    7"])
        self.assertEqual(pictures.tree([1, None, 2]), ["1_", "  \\", "  2"])
        self.assertEqual(pictures.tree([]), ["(empty)"])

    def test_random_trees_can_be_read_back_from_the_drawing(self):
        rng = random.Random(5)
        for _ in range(500):
            values = [rng.randint(-99, 999)]
            values += [rng.choice([None, rng.randint(-99, 999)]) for _ in range(rng.randint(0, 14))]
            self.assertEqual(read_tree(pictures.tree(values)), plain(pictures.nest(values)), values)

    def test_two_trees_stand_side_by_side(self):
        self.assertEqual(pictures.side_by_side([("p", ["1"]), ("q", ["2", "3"])]), "p:     q:\n1      2\n       3")

    def test_a_grid_lines_up(self):
        self.assertEqual(pictures.grid([[1, -1], [10, 0]]), " 1 -1\n10  0")

    def test_a_graph_shows_direction_weight_and_lonely_nodes(self):
        lines = ["graph LR", '    n0(["0"])', '    n1(["1"])', '    n2(["2"])', "    n0 -->|5| n1"]
        self.assertEqual(pictures.graph([(0, 1, 5)], directed=True, nodes=range(3)), "\n".join(lines))
        self.assertIsNone(pictures.graph([(0, 1)]))  # one edge needs no picture

    def test_an_undirected_edge_is_drawn_once(self):
        self.assertEqual(pictures.neighbors([[1, 2], [0], [0]]), [(0, 1), (0, 2)])
        self.assertEqual(pictures.neighbors([[1], [0]], directed=True), [(0, 1), (1, 0)])


class PlaceTest(unittest.TestCase):
    def test_under_the_example_and_under_another_dry_run_input(self):
        text = pictures.with_pictures(NOTE, 9999)
        self.assertEqual(text.count(pictures.START), 2)
        self.assertLess(text.index("Constraints"), text.index(" _1_\n/   \\\n2   3"))
        self.assertLess(text.index("`root = [4,5]`, `k = 1`"), text.index(" _4\n/\n5"))
        self.assertEqual(pictures.with_pictures(text, 9999), text)

    def test_the_answer_is_drawn_when_it_is_a_tree(self):
        self.assertIn("root:     answer:\n _1_      1_", pictures.with_pictures(NOTE, 9999, returns_tree=True))

    def test_the_same_input_is_drawn_once(self):
        same = NOTE.replace("[4,5]", "[1,2,3]")
        self.assertEqual(pictures.with_pictures(same, 9999).count(pictures.START), 1)

    def test_a_note_without_a_picture_stays_as_it_is(self):
        text = NOTE.replace("root", "nums")
        self.assertEqual(pictures.with_pictures(text, 9999), text)


class NotesTest(unittest.TestCase):
    def test_every_picture_shows_the_input_next_to_it(self):
        old = [path.name for path, text, new in cli.drawn() if text != new]
        self.assertEqual(old, [], "run `python tools/pictures.py`")

    def test_every_grid_and_graph_that_has_a_spec_is_drawn(self):
        numbers = {int(path.name.split(".")[0]) for path, _, new in cli.drawn() if pictures.START in new}
        self.assertEqual(set(pictures.SPECS) - numbers, set())


if __name__ == "__main__":
    unittest.main()
