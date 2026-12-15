"""The site's metro map: geometry (tools/site/metro_layout.py), the real map's invariants (metro_data.py and
metro_lines.json), and the page (metro_page.py)."""
import math
import re
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools"), str(REPO / "tools" / "site")]

import metro_data  # noqa: E402
import metro_layout as ml  # noqa: E402
import metro_page  # noqa: E402
import nav  # noqa: E402
from notebook.model import load_notes, taxonomy  # noqa: E402
from notebook.pages import ease  # noqa: E402

MIN_GAP = 1.6  # map units between neighbouring stations (a station is about 0.7 across)


class GeometryTest(unittest.TestCase):
    def test_routes_move_in_compass_steps(self):
        self.assertEqual(ml.route([0, 0], [["E", 4], ["SE", 2], ["N", 1]]), [(0, 0), (4, 0), (6, 2), (6, 1)])
        self.assertAlmostEqual(ml.length(ml.route([0, 0], [["NE", 3]])), 3 * math.sqrt(2))

    def test_crossing_parallel_and_overlap(self):
        self.assertEqual(ml.intersect((0, 0), (4, 0), (2, -2), (2, 2)), (0.5, 0.5))
        self.assertIsNone(ml.intersect((0, 0), (4, 0), (0, 1), (4, 1)))
        self.assertIsNone(ml.intersect((0, 0), (4, 0), (5, 0), (8, 0)))  # collinear, apart
        with self.assertRaises(ValueError):
            ml.intersect((0, 0), (4, 0), (2, 0), (6, 0))

    def test_anchored_slots_land_on_their_crossings(self):
        pos, index = ml.slot_positions(9, 16.0, [5.0, 12.0])
        self.assertEqual((pos[0], pos[-1]), (0.0, 16.0))
        self.assertEqual([pos[k] for k in index], [5.0, 12.0])
        self.assertTrue(all(b > a for a, b in zip(pos, pos[1:])))

    def test_an_interchange_puts_the_bridging_note_on_the_crossing(self):
        routes = {"A": ml.route([0, 0], [["E", 20]]), "B": ml.route([10, -10], [["S", 20]])}
        order = {"A": [1, 2, 3, 4, 5], "B": [6, 7, 8]}
        placed = ml.place(routes, order, {("A", "B"): [(1, 2), (3, 5)], ("B", "A"): [(2, 7)]})
        on_cross = [s for s in placed["stations"] if math.dist(s[2], (10, 0)) < 1e-9]
        self.assertEqual(on_cross, [("A", 5, (10.0, 0.0), "B")])  # weight 3 beats 2; B passes through
        self.assertEqual(sorted(s[1] for s in placed["stations"]), list(range(1, 9)))
        self.assertEqual(placed["crossings"], [((10.0, 0.0), "A", "B", "A", 5)])

    def test_a_crossing_without_a_bridge_is_left_empty(self):
        routes = {"A": ml.route([0, 0], [["E", 20]]), "B": ml.route([10, -10], [["S", 20]])}
        placed = ml.place(routes, {"A": [1, 2, 3], "B": [4, 5]}, {})
        self.assertFalse(any(math.dist(s[2], (10, 0)) < 0.5 for s in placed["stations"]))
        self.assertEqual(len(placed["stations"]), 5)


class RealMapTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.notes, _ = load_notes()
        cls.model = metro_data.build(cls.notes, taxonomy())
        cls.routes = {line["folder"]: line["points"] for line in cls.model["lines"]}

    def test_every_pattern_folder_has_a_route(self):
        missing = set(taxonomy()["folders"]) - set(metro_data.specs())
        self.assertFalse(missing, f"add a route for {missing} to tools/site/metro_lines.json")
        codes = [spec["code"] for spec in metro_data.specs().values()]
        self.assertEqual(len(codes), len(set(codes)))

    def test_every_note_is_exactly_one_station(self):
        self.assertEqual(sorted(st["number"] for st in self.model["stations"]), sorted(n.number for n in self.notes))

    def test_stations_run_easiest_first_apart_from_interchanges(self):
        by_number = {n.number: n for n in self.notes}
        for line in self.model["lines"]:
            mine = [st for st in self.model["stations"] if st["folder"] == line["folder"] and not st["via"]]
            mine.sort(key=lambda st: ml.arc_of(line["points"], st["xy"]))
            self.assertEqual([st["number"] for st in mine],
                             [n.number for n in sorted((by_number[st["number"]] for st in mine), key=ease)],
                             line["folder"])

    def test_stations_are_spaced_and_off_other_lines(self):
        for line, gap in self.model["gaps"].items():
            self.assertGreaterEqual(gap, MIN_GAP, f"{line}: stations too close; lengthen its route")
        code = {line["code"]: line["folder"] for line in self.model["lines"]}
        stations = [(code[st["line"]], st["number"], st["xy"], st["via"]) for st in self.model["stations"]]
        crossings = [c["xy"] for c in self.model["crossings"]]
        self.assertGreaterEqual(ml.clearance(self.routes, stations, crossings), 1.0)

    def test_badges_and_title_box_are_clear(self):
        self.assertEqual(ml.badge_clashes(self.routes), [])
        x, y = self.model["cartouche"]
        w, h = metro_page.CARTOUCHE
        for line, points in self.routes.items():
            for a, b, _ in ml.segments(points):
                self.assertFalse(ml._box_segment((x + w / 2, y + h / 2), w / 2, h / 2, a, b), line)
            for cx, cy in ml.termini(points):
                self.assertFalse(x - 3 < cx < x + w + 3 and y - 2 < cy < y + h + 2, f"badge of {line}")

    def test_most_crossings_are_interchanges(self):
        self.assertGreaterEqual(sum(1 for c in self.model["crossings"] if c["owner"]), 30)


class PageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        notes, _ = load_notes()
        cls.model = metro_data.build(notes, taxonomy())
        cls.page = metro_page.render(cls.model)

    def test_a_full_width_page_with_a_link_per_station(self):
        self.assertTrue(self.page.startswith("---\nhide:\n  - navigation\n  - toc\n---\n"))
        links = re.findall(r'<a class="mm-st[^"]*" xlink:href="\.\./([^"]+)/"', self.page)
        self.assertEqual(len(links), len(self.model["stations"]))
        for link in links:
            self.assertTrue((REPO / f"{link}.md").is_file(), link)
        self.assertNotIn(' href="', self.page.split("<svg", 1)[1].split("</svg>", 1)[0])

    def test_badge_text_reads_on_its_colour(self):
        self.assertTrue(metro_page.light("#FFD100"))
        self.assertFalse(metro_page.light("#0054A6"))

    def test_the_legend_has_a_key_per_line(self):
        self.assertEqual(self.page.count('class="nb-metro__key"'), len(self.model["lines"]))

    def test_the_page_follows_today_in_the_nav_and_loads_its_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            for name in ("index.md", "today.md", "metro.md", "SHEETS.md"):
                (out / name).write_text("# x\n", encoding="utf-8")
            self.assertEqual(nav.build_nav(out, REPO)[:4], ["index.md", "today.md", "metro.md", "SHEETS.md"])
        config = tomllib.loads((REPO / "zensical.toml").read_text(encoding="utf-8"))["project"]
        self.assertIn("stylesheets/metro.css", config["extra_css"])
        self.assertIn("javascripts/metro.js", config["extra_javascript"])
        for asset in ("stylesheets/metro.css", "javascripts/metro.js"):
            self.assertTrue((REPO / "tools" / "site" / "assets" / asset).is_file(), asset)


if __name__ == "__main__":
    unittest.main()
