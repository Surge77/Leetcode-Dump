"""Put a pointer animation under the `## Dry Run` heading of every note that has one (tools/site/build_site.py).

The data trace_run.py records goes into a `data-trace` attribute, so the page needs no extra request and the
site search does not index it; tools/site/assets/javascripts/trace.js turns the box into the player. Being
inside the Dry Run section, the box is blurred with the rest of it in practice mode (study.js).
"""
import html
import json
import sys
from pathlib import Path

from page_transforms import section_spans

import trace_run

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

EXAMPLES = TOOLS / "verify" / "official_examples.json"


def widget(data):
    payload = html.escape(json.dumps(data, separators=(",", ":"), ensure_ascii=False), quote=True)
    return f'<div class="nb-trace" data-trace="{payload}"></div>'


def inject(text, data):
    """The page with the animation box right under its Dry Run heading; unchanged without data or heading."""
    if not data:
        return text
    lines = text.split("\n")
    for heading, start, _ in section_spans(lines):
        if heading == "Dry Run":
            return "\n".join(lines[:start + 1] + ["", widget(data)] + lines[start + 1:])
    return text


WRITTEN = ('<p class="nb-written">Below, the dry run written out by hand as a table. '
           '<strong>Step through</strong> shows it one row at a time.</p>')


def label_written(text):
    """A line over the note's own dry run table when a player sits above it, so the two read as one section."""
    lines = text.split("\n")
    for heading, start, end in section_spans(lines):
        if heading != "Dry Run":
            continue
        players = ('<div class="nb-trace"', '<div class="nb-calls"')
        boxes = [k for k in range(start, end) if lines[k].startswith(players)]
        if boxes and any(line.startswith("|") for line in lines[boxes[-1]:end]):
            return "\n".join(lines[:boxes[-1] + 1] + ["", WRITTEN] + lines[boxes[-1] + 1:])
    return text


def all_traces(repo):
    """{note path relative to `repo`: animation data} for every LeetCode note that gets one."""
    from notebook.model import load_notes
    examples = json.loads(EXAMPLES.read_text(encoding="utf-8"))
    notes, _ = load_notes()
    out = {}
    for note in notes:
        data = trace_run.trace_note(note.path, examples.get(str(note.number)))
        if data:
            out[note.path.relative_to(repo)] = data
    return out
