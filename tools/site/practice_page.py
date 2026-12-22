"""The site's Practice page (practice.md, site only): "Which pattern?" and "Which algorithm?".

build_site.py calls write(); the page and its data (practice.json, from practice_data.py) go into site_src/ and are
never committed. The boxes are filled by tools/site/assets/javascripts/practice.js (the trainer) and flowchart.js
(the flowchart and the constraints calculator); the data is fetched once, so the page itself stays small and the
statements stay out of the site search.
"""
import json
from pathlib import Path

import practice_data

PAGE = "practice.md"
DATA = "practice.json"
TOOLS = Path(__file__).resolve().parents[1]

TEXT = """---
description: "Train spotting which algorithm a problem needs: hidden titles, a flowchart, a constraints calculator."
search:
  exclude: true
---

# Practice

Knowing a pattern and spotting when a new problem needs it are two different skills. These two tools train the
second one, before any code is written.

## Which pattern?

A problem statement with its title and pattern hidden: pick the pattern it needs. After each answer you see the
note's recognition signal, the words in the statement that gave it away, and a link to the full note. Your
accuracy per pattern is kept in this browser, and **Missed before** brings back the ones you got wrong.

<div class="nb-quizp" data-src="../{data}"></div>

## Which algorithm?

Stuck on a new problem? Answer a few questions about it and the flowchart suggests the pattern to try, with
example notes to compare against. Then check the constraints: the size of the input says how fast the solution
must be.

<div class="nb-flow" data-src="../{data}"></div>

### Check the constraints

<div class="nb-budget"></div>
"""


def link(note):
    """A note's page, relative to the site root."""
    return note.path.relative_to(TOOLS.parent).with_suffix("").as_posix() + "/"


def build():
    from notebook.model import load_notes, taxonomy
    notes, _ = load_notes()
    folders = taxonomy()["folders"]
    sheets = json.loads((TOOLS / "sheets.json").read_text(encoding="utf-8"))
    return {"items": practice_data.trainer(notes, folders, link), "patterns": practice_data.patterns(folders),
            "flow": practice_data.flowchart(notes, folders, link, sheets)}


def write(out):
    out = Path(out)
    (out / PAGE).write_text(TEXT.format(data=DATA), encoding="utf-8", newline="\n")
    (out / DATA).write_text(json.dumps(build(), separators=(",", ":"), ensure_ascii=False), encoding="utf-8",
                            newline="\n")
    return out / PAGE
