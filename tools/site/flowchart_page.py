"""The site's "Which algorithm?" page (site only): a flowchart from a problem's shape to the pattern to try, and a
calculator from the input size to the running time to aim for.

build_site.py calls write(); the page and its data go into site_src/ and are never committed. The flowchart is
tools/site/flowchart.json, a tree of questions: each answer leads to another question or to pattern folders. Every
folder named there gets EXAMPLES example notes, the ones on the most sheets first, then the easier ones. The boxes
are filled by tools/site/assets/javascripts/flowchart.js.
"""
import json
from pathlib import Path

PAGE = "which-algorithm.md"
DATA = "which-algorithm.json"
TOOLS = Path(__file__).resolve().parents[1]
FLOWCHART = Path(__file__).resolve().parent / "flowchart.json"
EXAMPLES = 3

TEXT = """---
description: "A flowchart from a problem's shape to the algorithm it needs, and a constraints calculator."
search:
  exclude: true
---

# Which algorithm?

Answer a few questions about a problem and the flowchart suggests the pattern to try, with example notes to compare
against. Then check the constraints: the size of the input says how fast the solution must be.

<div class="nb-flow" data-src="../{data}"></div>

## Check the constraints

<div class="nb-budget"></div>
"""


def link(note):
    """A note's page, relative to the site root."""
    return note.path.relative_to(TOOLS.parent).with_suffix("").as_posix() + "/"


def sheet_counts(sheets):
    """{problem number: how many sheets list it} from tools/sheets.json."""
    counts: dict[int, int] = {}
    for sheet in sheets.values():
        for number in {n for topic in sheet.get("topics", []) for n in topic.get("problems", [])}:
            counts[number] = counts.get(number, 0) + 1
    return counts


def examples(notes, folder, counts):
    rank = {"Easy": 0, "Medium": 1, "Hard": 2}
    mine = sorted((n for n in notes if n.folder == folder),
                  key=lambda n: (-counts.get(n.number, 0), rank.get(n.difficulty, 3), n.number))
    return [{"n": n.number, "t": n.title, "d": n.difficulty, "u": link(n)} for n in mine[:EXAMPLES]]


def build():
    """The flowchart with every pattern it names: title, cue and example notes."""
    from notebook.model import load_notes, taxonomy
    notes, _ = load_notes()
    folders = taxonomy()["folders"]
    counts = sheet_counts(json.loads((TOOLS / "sheets.json").read_text(encoding="utf-8")))
    tree = json.loads(FLOWCHART.read_text(encoding="utf-8"))
    named = sorted({f for node in tree["nodes"].values() for a in node["answers"] for f in a.get("patterns", [])})
    tree["patterns"] = {f: {"title": folders[f]["title"], "cue": folders[f].get("summary", ""), "u": f"{f}/",
                            "examples": examples(notes, f, counts)} for f in named}
    return tree


def write(out):
    out = Path(out)
    (out / PAGE).write_text(TEXT.format(data=DATA), encoding="utf-8", newline="\n")
    (out / DATA).write_text(json.dumps(build(), separators=(",", ":"), ensure_ascii=False), encoding="utf-8",
                            newline="\n")
    return out / PAGE
