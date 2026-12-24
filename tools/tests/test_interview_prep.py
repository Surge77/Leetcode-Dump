"""Runnable examples must actually run (each block carries its own asserts): Interview_Prep pages, concept notes
and the template on every pattern page (<Folder>/README.md). Concept notes must follow their format."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))

import new_note  # noqa: E402
from notebook import concepts  # noqa: E402
from notebook.model import taxonomy  # noqa: E402

PREP = REPO / "Interview_Prep"
BLOCK_RE = re.compile(r"^```python\n(.*?)^```", re.S | re.M)
JAVA_RE = re.compile(r"^```java\n(.*?)^```", re.S | re.M)
JS_RE = re.compile(r"^```javascript\n(.*?)^```", re.S | re.M)
JAVA_TIMEOUT = 60
MARKER_RE = re.compile(r"#\s*\((\d+)\)")
ROW_NUMBER_RE = re.compile(r"^\|\s*(\d+)\s*\|")


def first_table_numbers(text):
    """The numbers in the first column of the first markdown table in `text`."""
    lines = text.lstrip("\n").split("\n")
    table = []
    for line in lines[lines.index(next(ln for ln in lines if ln.startswith("|"))):]:
        if not line.startswith("|"):
            break
        table.append(line)
    return [int(m.group(1)) for m in map(ROW_NUMBER_RE.match, table) if m]


def runnable_pages():
    """Pages whose python blocks must run: two single pages plus every concept note that has any."""
    pages = [PREP / "Language_Internals.md", PREP / "Complexity.md"]
    return pages + [p for p in concepts.concept_paths() if BLOCK_RE.search(p.read_text(encoding="utf-8"))]


def run_java(code, workdir):
    """Compile and run one self-contained `class Main` block with assertions on; return (ok, output)."""
    if not re.search(r"\bclass Main\b", code):
        return False, "a java block must define class Main with a main method"
    source = Path(workdir) / "Main.java"
    source.write_text(code, encoding="utf-8")
    for cmd in (["javac", "-d", str(workdir), str(source)], ["java", "-ea", "-cp", str(workdir), "Main"]):
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=JAVA_TIMEOUT)
        if done.returncode:
            return False, done.stdout + done.stderr
    return True, ""


def run_js(code, workdir):
    """Run one self-contained Node.js block (CommonJS; asserts with node:assert); return (ok, output)."""
    source = Path(workdir) / "block.js"
    source.write_text(code, encoding="utf-8")
    done = subprocess.run(["node", str(source)], capture_output=True, text=True, timeout=JAVA_TIMEOUT)
    return done.returncode == 0, done.stdout + done.stderr


class PatternTemplatesTest(unittest.TestCase):
    def test_every_pattern_page_has_a_template_that_runs(self):
        folders = json.loads((REPO / "tools" / "taxonomy.json").read_text(encoding="utf-8"))["folders"]
        for folder in folders:
            with self.subTest(folder=folder):
                blocks = BLOCK_RE.findall((REPO / folder / "README.md").read_text(encoding="utf-8"))
                self.assertTrue(blocks, f"{folder}/README.md has no template")
                for code in blocks:
                    exec(compile(code, f"{folder}/README.md", "exec"), {"__name__": f"pattern_{folder}"})

    def test_numbered_template_lines_are_each_explained(self):
        """A `# (k)` marker in a template block needs row k in the first table after the block, and vice versa."""
        for folder in taxonomy()["folders"]:
            text = (REPO / folder / "README.md").read_text(encoding="utf-8")
            self.assertIn("Trace", text, f"{folder}/README.md has no trace")
            annotated = 0
            for block in BLOCK_RE.finditer(text):
                markers = [int(k) for k in MARKER_RE.findall(block.group(1))]
                if not markers:
                    continue
                annotated += 1
                with self.subTest(folder=folder, block=annotated):
                    self.assertEqual(markers, list(range(1, len(markers) + 1)), "markers must run 1, 2, 3, ...")
                    self.assertEqual(first_table_numbers(text[block.end():]), markers)
            self.assertTrue(annotated, f"{folder}/README.md has no numbered template")

    def test_first_table_numbers_reads_only_the_first_table(self):
        self.assertEqual(first_table_numbers("\n| # | a |\n|---|---|\n| 1 | x |\n| 2 | y |\n\n| 9 | z |\n"), [1, 2])


class RunnableExamplesTest(unittest.TestCase):
    def test_every_python_block_runs(self):
        for page in runnable_pages():
            name = page.relative_to(PREP).as_posix()
            blocks = BLOCK_RE.findall(page.read_text(encoding="utf-8"))
            self.assertTrue(blocks, f"{name} has no python blocks")
            for i, code in enumerate(blocks):
                with self.subTest(page=name, block=i):
                    exec(compile(code, f"{name} block {i}", "exec"), {"__name__": f"prep_{i}"})

    @unittest.skipUnless(shutil.which("javac"), "no JDK on PATH")
    def test_every_java_block_in_a_concept_note_runs(self):
        for page in concepts.concept_paths():
            for i, code in enumerate(JAVA_RE.findall(page.read_text(encoding="utf-8"))):
                with self.subTest(page=page.name, block=i), tempfile.TemporaryDirectory() as tmp:
                    ok, out = run_java(code, tmp)
                    self.assertTrue(ok, out)

    @unittest.skipUnless(shutil.which("node"), "no Node.js on PATH")
    def test_every_javascript_block_in_a_concept_note_runs(self):
        for page in concepts.concept_paths():
            for i, code in enumerate(JS_RE.findall(page.read_text(encoding="utf-8"))):
                with self.subTest(page=page.name, block=i), tempfile.TemporaryDirectory() as tmp:
                    ok, out = run_js(code, tmp)
                    self.assertTrue(ok, out)

    @unittest.skipUnless(shutil.which("node"), "no Node.js on PATH")
    def test_the_js_runner_catches_a_failed_assert(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(run_js("const assert = require('node:assert'); assert.strictEqual(1 + 1, 2);", tmp)[0])
        with tempfile.TemporaryDirectory() as tmp:
            ok, out = run_js("const assert = require('node:assert'); assert.strictEqual(1 + 1, 3);", tmp)
            self.assertFalse(ok)
            self.assertIn("AssertionError", out)

    @unittest.skipUnless(shutil.which("javac"), "no JDK on PATH")
    def test_the_java_runner_catches_a_failed_assert(self):
        passing = "class Main { public static void main(String[] a) { assert 1 + 1 == 2; } }"
        failing = "class Main { public static void main(String[] a) { assert 1 + 1 == 3 : \"math\"; } }"
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run_java(passing, tmp), (True, ""))
        with tempfile.TemporaryDirectory() as tmp:
            ok, out = run_java(failing, tmp)
            self.assertFalse(ok)
            self.assertIn("AssertionError", out)
        self.assertFalse(run_java("class Other {}", ".")[0])


OUTLINE = """# Deadlocks

**Subject:** Operating Systems · **Asked by:** service

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Not written yet.

## Interview Questions

### Q: State the four conditions.

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [Operating Systems index](README.md)

## Sources

Galvin, ch. 8.
"""


def written(questions=3):
    qs = "\n\n".join(f"### Q: Question {i}?\n\nAn answer." for i in range(questions))
    text = OUTLINE.replace("Not written yet.", "Written.")
    return re.sub(r"### Q: State the four conditions\.\n\nNot answered yet\.", qs, text)


class ConceptLintTest(unittest.TestCase):
    def test_the_repo_concept_notes_are_well_formed(self):
        self.assertEqual(concepts.concept_errors(), [])
        self.assertGreater(len(concepts.concept_paths()), 50)

    def test_a_note_needs_questions_and_no_placeholders(self):
        self.assertEqual(concepts.note_errors("x.md", written()), [])
        errors = concepts.note_errors("x.md", written(questions=2))
        self.assertTrue(any("at least 3" in e for e in errors), errors)
        for text in (OUTLINE, written() + "\nNot answered yet.\n"):
            errors = concepts.note_errors("x.md", text)
            self.assertTrue(any("placeholder" in e for e in errors), errors)

    def test_no_page_carries_a_progress_label(self):
        for page in concepts.concept_paths() + sorted(PREP.glob("*/README.md")):
            with self.subTest(page=page.name):
                text = page.read_text(encoding="utf-8")
                self.assertIsNone(re.search(r"\*\*Status:?\*\*:? |\| (Status|Draft|Stub|Reviewed) \|", text))

    def test_format_errors_are_reported(self):
        self.assertTrue(any("missing section(s) Gotchas" in e
                            for e in concepts.note_errors("x.md", OUTLINE.replace("## Gotchas", "## Traps"))))
        swapped = OUTLINE.replace("## Core Idea", "## TMP").replace("## One-Minute Answer", "## Core Idea")
        swapped = swapped.replace("## TMP", "## One-Minute Answer")
        self.assertTrue(any("order" in e for e in concepts.note_errors("x.md", swapped)))
        self.assertTrue(any("Asked by" in e for e in concepts.note_errors("x.md", written().replace("service", "me"))))
        self.assertTrue(any("emoji" in e for e in concepts.note_errors("x.md", OUTLINE + "✅\n")))
        unnamed = OUTLINE.replace("**Subject:**", "S:")
        self.assertTrue(any("Subject" in e for e in concepts.note_errors("x.md", unnamed)))

    def test_the_readme_must_list_every_note(self):
        with tempfile.TemporaryDirectory(dir=REPO) as tmp:
            folder = Path(tmp)
            note = folder / "07_Deadlocks.md"
            note.write_text(OUTLINE, encoding="utf-8")
            readme = folder / "README.md"
            readme.write_text("| 07 | [Deadlocks](07_Deadlocks.md) | service |\n", encoding="utf-8")
            self.assertEqual(concepts.readme_errors(folder, [note]), [])
            self.assertIn("does not list", concepts.readme_errors(folder, [folder / "08_X.md"])[0])
            note.unlink()
            self.assertIn("does not exist", concepts.readme_errors(folder, [])[0])

    def test_misnamed_files_are_reported_not_skipped(self):
        with tempfile.TemporaryDirectory(dir=REPO) as tmp:
            folder = Path(tmp)
            for name in ("README.md", "01_Fine.md", "3_Topic.md", "04.Dotted.md"):
                (folder / name).write_text(OUTLINE, encoding="utf-8")
            errors = concepts.misnamed(folder)
            self.assertEqual([e.split(":")[0].rsplit("/", 1)[1] for e in errors], ["04.Dotted.md", "3_Topic.md"])


class ConceptScaffoldTest(unittest.TestCase):
    def test_creates_an_outline_and_lists_it_in_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            folder = repo / "Interview_Prep" / "OS"
            folder.mkdir(parents=True)
            (folder / "README.md").write_text(
                "# Operating Systems\n\n| # | Topic | Asked by |\n|---|---|---|\n"
                "| 01 | [A](01_A.md) | both |\n| 03 | [C](03_C.md) | both |\n", encoding="utf-8")
            note = new_note.scaffold_concept("OS", 2, "Processes & Threads!", "service", repo=repo)
            self.assertEqual(note.name, "02_Processes_Threads.md")
            text = note.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("# Processes & Threads!\n\n**Subject:** Operating Systems · "
                                            "**Asked by:** service\n"), text)
            self.assertTrue(all("placeholder" in e or "at least" in e for e in concepts.note_errors("n.md", text)))
            rows = [line for line in (folder / "README.md").read_text(encoding="utf-8").split("\n")
                    if line.startswith("| 0")]
            self.assertEqual([r[2:4] for r in rows], ["01", "02", "03"])
            with self.assertRaises(SystemExit):
                new_note.scaffold_concept("OS", 2, "Again", repo=repo)
            with self.assertRaises(SystemExit):
                new_note.scaffold_concept("Biology", 1, "Cells", repo=repo)
            for nn, title in ((100, "Too Far"), (0, "Zero"), (4, "!!!")):
                with self.assertRaises(SystemExit):
                    new_note.scaffold_concept("OS", nn, title, repo=repo)
            self.assertFalse(list(folder.glob("04_*.md")), "a rejected title must not leave a file behind")

    def test_a_readme_without_a_table_leaves_no_note_behind(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "Interview_Prep" / "OS"
            folder.mkdir(parents=True)
            (folder / "README.md").write_text("# Operating Systems\n\nNo table yet.\n", encoding="utf-8")
            with self.assertRaises(SystemExit):
                new_note.scaffold_concept("OS", 1, "Kernel", repo=Path(tmp))
            self.assertEqual([p.name for p in folder.iterdir()], ["README.md"])


if __name__ == "__main__":
    unittest.main()
