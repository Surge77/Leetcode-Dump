"""The Practice page: trainer data and flowchart (tools/site/practice_data.py, flowchart.json), the page writer
(practice_page.py), and the logic in practice.js and flowchart.js (run under Node.js when it is on PATH)."""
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

import nav  # noqa: E402
import practice_data as pd  # noqa: E402
import practice_page  # noqa: E402
from notebook.model import taxonomy  # noqa: E402

JS = REPO / "tools" / "site" / "assets" / "javascripts"
FOLDERS = taxonomy()["folders"]


class TablesTest(unittest.TestCase):
    def test_every_pattern_has_confusable_patterns_and_keywords(self):
        self.assertEqual(set(pd.CONFUSABLE), set(FOLDERS))
        self.assertEqual(set(pd.KEYWORDS), set(FOLDERS))
        for folder, others in pd.CONFUSABLE.items():
            self.assertTrue(set(others) <= set(FOLDERS), folder)
            self.assertNotIn(folder, others)
            self.assertEqual(len(others), len(set(others)), folder)


class MarkdownTest(unittest.TestCase):
    def test_statements_become_safe_html(self):
        md = "Given `nums` and **k**, return <b>it</b>.\n\n* **Example:** `[1]` → `1`\n* item [link](x.md)"
        want = ("<p>Given <code>nums</code> and <strong>k</strong>, return &lt;b&gt;it&lt;/b&gt;.</p>"
                "<ul><li><strong>Example:</strong> <code>[1]</code> → <code>1</code></li><li>item link</li></ul>")
        self.assertEqual(pd.to_html(md), want)
        tip = pd.to_html("> [!TIP]\n> Sorted input → binary search.")
        self.assertEqual(tip, "<p>Sorted input → binary search.</p>")

    def test_signal_words_come_from_the_right_pattern_and_the_statement(self):
        statement = "Return the longest contiguous subarray with at most `k` zeros."
        words = pd.signal_words(statement, "Sliding_Window")
        self.assertEqual(words, ["contiguous", "subarray", "at most", "longest"])
        self.assertEqual(pd.signal_words(statement, "Trie"), [])


class TrainerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = practice_page.build()

    def test_every_note_is_a_question_whose_wrong_options_are_really_wrong(self):
        items = self.data["items"]
        self.assertGreaterEqual(len(items), 500)
        for item in items:
            self.assertNotIn(item["p"], item["x"])
            self.assertFalse(set(item["x"]) & set(item["a"]), item["n"])
            self.assertTrue((REPO / (item["u"].rstrip("/") + ".md")).is_file(), item["u"])
            self.assertTrue(item["s"].startswith("<p>") and item["g"], item["n"])
            self.assertNotIn(item["t"], item["s"].replace("&#x27;", "'"), item["n"])  # the title stays hidden

    def test_a_tagged_technique_is_an_also_fits_not_a_wrong_option(self):
        item = next(i for i in self.data["items"] if i["n"] == 451)  # in Strings, tagged hashing and bucket sort
        self.assertIn("Arrays_and_Hashing", item["a"])
        self.assertNotIn("Arrays_and_Hashing", item["x"])


class FlowchartTest(unittest.TestCase):
    def test_every_answer_leads_somewhere_and_every_question_is_reachable(self):
        tree = json.loads(pd.FLOWCHART.read_text(encoding="utf-8"))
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
        flow = practice_page.build()["flow"]
        for folder, info in flow["patterns"].items():
            self.assertEqual(len(info["examples"]), pd.EXAMPLES, folder)
            self.assertTrue(all(e["u"].startswith(folder + "/") for e in info["examples"]), folder)
        self.assertEqual(flow["patterns"]["Sliding_Window"]["examples"][0]["n"], 3)  # on every sheet


class FlowContentTest(unittest.TestCase):
    def test_static_range_minimums_do_not_go_to_prefix_sums(self):
        tree = json.loads(pd.FLOWCHART.read_text(encoding="utf-8"))
        answers = tree["nodes"]["ranges"]["answers"]
        minimum = next(a for a in answers if "minimums" in a["label"] and "never changes" in a["label"])
        self.assertNotIn("Prefix_Sum", minimum["patterns"])
        shortest = next(a for a in tree["nodes"]["contiguous"]["answers"] if a["label"].startswith("The shortest"))
        self.assertIn("while it still does", shortest["say"])


class PageTest(unittest.TestCase):
    def test_the_page_and_its_data_are_written_and_listed_after_today(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = practice_page.write(tmp)
            text = page.read_text(encoding="utf-8")
            self.assertIn('<div class="nb-quizp" data-src="../practice.json"></div>', text)
            self.assertIn('<div class="nb-flow"', text)
            self.assertIn("items", json.loads((Path(tmp) / "practice.json").read_text(encoding="utf-8")))
        self.assertIn('"practice.md"', (REPO / "tools" / "site" / "nav.py").read_text(encoding="utf-8"))
        self.assertTrue(hasattr(nav, "write_config"))

    def test_the_site_loads_the_scripts_and_no_longer_the_metro_map(self):
        config = tomllib.loads((REPO / "zensical.toml").read_text(encoding="utf-8"))["project"]
        scripts = config["extra_javascript"]
        self.assertLess(scripts.index("javascripts/practice.js"), scripts.index("javascripts/flowchart.js"))
        self.assertIn("stylesheets/practice.css", config["extra_css"])
        self.assertFalse([s for s in scripts + config["extra_css"] if "metro" in s])
        for asset in ("javascripts/practice.js", "javascripts/flowchart.js", "stylesheets/practice.css"):
            self.assertTrue((REPO / "tools" / "site" / "assets" / asset).is_file(), asset)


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

    def test_trainer_options_and_picks(self):
        out = self.node(f"""const P = require({json.dumps(str(JS / "practice.js"))});
let seed = 1; const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const item = {{n: 1, p: "A", x: ["B", "C", "D"], a: ["E"], d: "Easy"}};
const all = ["A", "B", "C", "D", "E", "F", "G"];
const opts = []; for (let i = 0; i < 50; i++) opts.push(P.options(item, all, rand));
const items = [{{n: 1, d: "Easy"}}, {{n: 2, d: "Hard"}}, {{n: 3, d: "Hard"}}];
let state = P.fresh(); state = P.record(state, {{n: 2, p: "A"}}, false);
const missed = P.pick(items, "missed", state, [], rand).n;
state = P.record(state, {{n: 2, p: "A"}}, true);
const valid = o => o.length === 4 && new Set(o).size === 4 && o.includes("A") && !o.includes("E");
console.log(JSON.stringify([opts.every(valid),
  missed, P.pick(items, "missed", state, [], rand), P.pick(items, "Hard", P.fresh(), [2], rand).n, state.byPattern.A,
  state.streak]));""")
        self.assertEqual(out, [True, 2, None, 3, [1, 1], 1])  # every option set valid; missed, then retried


if __name__ == "__main__":
    unittest.main()
