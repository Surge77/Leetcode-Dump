"""The site's "Which algorithm?" page: the flowchart (tools/site/flowchart.json), the page writer (flowchart_page.py)
and the calculator in flowchart.js (run under Node.js when it is on PATH)."""
import json
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools"), str(REPO / "tools" / "site"), str(REPO / "tools" / "verify")]

import flowchart_page  # noqa: E402
import nav  # noqa: E402
from notebook.model import taxonomy  # noqa: E402

JS = REPO / "tools" / "site" / "assets" / "javascripts"
FOLDERS = taxonomy()["folders"]


class FlowchartTest(unittest.TestCase):
    def test_every_answer_leads_somewhere_and_every_question_is_reachable(self):
        tree = json.loads(flowchart_page.FLOWCHART.read_text(encoding="utf-8"))
        nodes, seen, todo = tree["nodes"], set(), [tree["start"]]
        while todo:
            node = todo.pop()
            if node in seen:
                continue
            seen.add(node)
            for answer in nodes[node]["answers"]:
                self.assertEqual(("next" in answer) + ("patterns" in answer), 1, answer["label"])
                if "next" in answer:
                    self.assertIn(answer["next"], nodes)
                    todo.append(answer["next"])
                else:
                    self.assertTrue(set(answer["patterns"]) <= set(FOLDERS), answer["label"])
                    self.assertTrue(answer["say"], answer["label"])
        self.assertEqual(seen, set(nodes))

    def test_named_patterns_get_examples_from_their_own_folder(self):
        flow = flowchart_page.build()
        for folder, info in flow["patterns"].items():
            self.assertEqual(len(info["examples"]), flowchart_page.EXAMPLES, folder)
            self.assertTrue(all(e["u"].startswith(folder + "/") for e in info["examples"]), folder)
        self.assertEqual(flow["patterns"]["Sliding_Window"]["examples"][0]["n"], 3)  # on every sheet

    def test_a_problem_listed_twice_on_one_sheet_counts_once(self):
        sheets = {"A": {"topics": [{"problems": [1, 2]}, {"problems": [1]}]}, "B": {"topics": [{"problems": [1]}]}}
        self.assertEqual(flowchart_page.sheet_counts(sheets), {1: 2, 2: 1})


class FlowContentTest(unittest.TestCase):
    def test_static_range_minimums_do_not_go_to_prefix_sums(self):
        tree = json.loads(flowchart_page.FLOWCHART.read_text(encoding="utf-8"))
        answers = tree["nodes"]["ranges"]["answers"]
        minimum = next(a for a in answers if "minimums" in a["label"] and "never changes" in a["label"])
        self.assertNotIn("Prefix_Sum", minimum["patterns"])
        shortest = next(a for a in tree["nodes"]["contiguous"]["answers"] if a["label"].startswith("The shortest"))
        self.assertIn("while it still does", shortest["say"])


class PageTest(unittest.TestCase):
    def test_the_page_and_its_data_are_written_and_listed_after_the_home_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / "index.md").write_text("# Home\n", encoding="utf-8")
            (out / "INDEX-list.md").write_text("# List\n", encoding="utf-8")
            text = flowchart_page.write(out).read_text(encoding="utf-8")
            self.assertIn('<div class="nb-flow" data-src="../which-algorithm.json"></div>', text)
            self.assertIn('<div class="nb-budget"></div>', text)
            self.assertIn("nodes", json.loads((out / "which-algorithm.json").read_text(encoding="utf-8")))
            self.assertEqual(nav.build_nav(out, REPO)[:2], ["index.md", "which-algorithm.md"])

    def test_every_script_and_style_the_site_loads_exists_and_none_is_left_out(self):
        config = tomllib.loads((REPO / "zensical.toml").read_text(encoding="utf-8"))["project"]
        assets = REPO / "tools" / "site" / "assets"
        found = {p.relative_to(assets).as_posix() for p in assets.rglob("*") if p.suffix in (".js", ".css")}
        self.assertEqual(found, set(config["extra_javascript"] + config["extra_css"]))


@unittest.skipUnless(shutil.which("node"), "no Node.js on PATH")
class ScriptTest(unittest.TestCase):
    def node(self, script):
        done = subprocess.run(["node", "-e", script], capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def test_constraints_calculator(self):
        out = self.node(f"""const F = require({json.dumps(str(JS / "flowchart.js"))});
console.log(JSON.stringify([F.parseSize("10^5"), F.parseSize("10⁵"), F.parseSize("2×10^5"), F.parseSize("1e9"),
  F.parseSize("100,000"), F.parseSize("abc"), F.parseSize("0×10^5") || "NaN", F.parseSize("10^309") || "NaN",
  F.aim(1e5).fast.name, F.aim(20).fast.name, F.aim(1e4).fast.name,
  F.aim(1e4).python.name, F.aim(1e12).fast.name]));""")
        self.assertEqual(out[:5], [1e5, 1e5, 2e5, 1e9, 1e5])
        self.assertIsNone(out[5])  # NaN
        self.assertEqual(out[6:8], ["NaN", "NaN"])  # zero and overflow are not sizes either
        self.assertEqual(out[8:], ["O(n log n)", "O(2ⁿ)", "O(n²)", "O(n log n)", "O(√n)"])


if __name__ == "__main__":
    unittest.main()
