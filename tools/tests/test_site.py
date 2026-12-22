"""Site staging (tools/site/build_site.py): link rewriting, home page, difficulty tags, diagrams."""
import re
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "site"))

import build_site  # noqa: E402

GH = build_site.GITHUB


class RewriteLinksTest(unittest.TestCase):
    def setUp(self):
        self.staged = {Path("README.md"), Path("DP/139.Word_Break.md"), Path("Interview_Prep/SQL.md")}

    def rewrite(self, text, rel):
        return build_site.rewrite_links(text, Path(rel), self.staged, REPO)

    def test_links_between_staged_pages_stay_relative(self):
        self.assertEqual(self.rewrite("[a](../DP/139.Word_Break.md)", "Trie/README.md"), "[a](../DP/139.Word_Break.md)")

    def test_github_emoji_anchors_lose_their_leading_dash(self):
        self.assertEqual(self.rewrite("[q](SQL.md#-quick-theory)", "Interview_Prep/README.md"), "[q](SQL.md#quick-theory)")

    def test_the_root_readme_becomes_the_home_page(self):
        self.assertEqual(self.rewrite("[home](../README.md#start)", "DP/README.md"), "[home](../index.md#start)")

    def test_files_outside_the_site_point_to_github(self):
        self.assertEqual(self.rewrite("[t](tools/review.py)", "README.md"), f"[t]({GH}/blob/master/tools/review.py)")
        self.assertEqual(self.rewrite("[d](tools)", "README.md"), f"[d]({GH}/tree/master/tools)")

    def test_the_sites_own_images_are_served_by_the_site(self):
        self.assertEqual(self.rewrite("![a](tools/site/assets/images/dry-run.gif)", "README.md"),
                         "![a](images/dry-run.gif)")
        self.assertEqual(self.rewrite("![a](../tools/site/assets/images/dry-run.gif)", "DP/README.md"),
                         "![a](../images/dry-run.gif)")
        self.assertTrue((REPO / "tools/site/assets/images/dry-run.gif").exists())

    def test_external_and_anchor_links_are_untouched(self):
        for text in ("[x](https://leetcode.com/problems/a/)", "[y](#local)"):
            self.assertEqual(self.rewrite(text, "README.md"), text)


class StageTest(unittest.TestCase):
    def test_difficulty_becomes_a_tag(self):
        text = "---\ndifficulty: Hard\ntags: [dp-1d, trie]\n---\n\n# 1. X\n"
        self.assertTrue(build_site.add_difficulty_tag(text).startswith("---\ndifficulty: Hard\ntags: [dp-1d, trie, hard]\n"))

    def test_an_unconfirmed_solved_note_shows_re_check(self):
        for line in ("**Status:** Solved", "**Status:**  Solved ", "**Status:** Solved\t"):
            text = f"---\ndifficulty: Easy\ntags: [dp-1d]\n---\n\n# 1. T\n\n{line}\n\n## Problem Statement\n\nx\n"
            page = build_site.render(text, Path("DP/1.T.md"), set(), recheck=True)
            self.assertIn("Re-check", page, repr(line))
            self.assertNotIn("Solved", page, repr(line))
            self.assertNotIn("Re-check", build_site.render(text, Path("DP/1.T.md"), set()))

    def test_stage_skips_tooling_and_renames_the_readme(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, out = Path(tmp) / "repo", Path(tmp) / "out"
            for rel, text in {"README.md": "# Home\n[n](DP/1.X.md)\n", "DP/1.X.md": "# 1. X\n",
                              "tools/notes.md": "# tool\n", "CLAUDE.md": "# private\n"}.items():
                (repo / rel).parent.mkdir(parents=True, exist_ok=True)
                (repo / rel).write_text(text, encoding="utf-8")
            self.assertEqual(build_site.stage(repo, out), 2)
            self.assertEqual(sorted(p.relative_to(out).as_posix() for p in out.rglob("*.md")), ["DP/1.X.md", "index.md"])
            self.assertIn("[n](DP/1.X.md)", (out / "index.md").read_text(encoding="utf-8"))


class MermaidTest(unittest.TestCase):
    """GitHub draws ```mermaid fences by itself; the site draws them only when superfences declares the fence."""

    FENCE = re.compile(r"```mermaid\r?\n.*?```", re.S)

    def setUp(self):
        self.sources = build_site.sources()
        self.pages = [p for p in self.sources if "```mermaid" in p.read_text(encoding="utf-8")]

    def test_the_diagram_pages_exist(self):
        names = {p.relative_to(REPO).as_posix() for p in self.pages}
        self.assertLessEqual({"Infosys_SP_DSE/README.md", "DP_Classics/README.md"}, names)

    def test_the_site_config_declares_the_mermaid_fence(self):
        config = tomllib.loads((REPO / "zensical.toml").read_text(encoding="utf-8"))
        fences = config["project"]["markdown_extensions"]["pymdownx"]["superfences"].get("custom_fences", [])
        mermaid = [f for f in fences if f.get("name") == "mermaid"]
        self.assertEqual(len(mermaid), 1, "pages use Mermaid but zensical.toml does not declare the fence")
        self.assertEqual(mermaid[0].get("class"), "mermaid")
        self.assertEqual(mermaid[0].get("format"), "pymdownx.superfences.fence_code_format")

    def test_staging_leaves_the_diagrams_untouched(self):
        staged = {p.relative_to(REPO) for p in self.sources}
        for page in self.pages:
            text = page.read_text(encoding="utf-8")
            out = build_site.rewrite_links(text, page.relative_to(REPO), staged, REPO)
            self.assertEqual(self.FENCE.findall(text), self.FENCE.findall(out), page)


if __name__ == "__main__":
    unittest.main()
