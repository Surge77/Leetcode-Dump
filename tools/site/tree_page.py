"""Put a call tree under the `## Dry Run` heading of every note whose solutions recurse (build_site.py).

The data tree_run.py records goes into a `data-calls` attribute (no extra request, not indexed by the site
search); tools/site/assets/javascripts/trace-tree.js turns the box into the player. It goes in before the
pointer animation is added, so on a note with both the animation comes first.
"""
import html
import json

from page_transforms import section_spans

import tree_run


def widget(data):
    payload = html.escape(json.dumps(data, separators=(",", ":"), ensure_ascii=False), quote=True)
    return f'<div class="nb-calls" data-calls="{payload}"></div>'


def inject(text, data):
    """The page with the call tree right under its Dry Run heading; unchanged without data or heading."""
    if not data:
        return text
    lines = text.split("\n")
    for heading, start, _ in section_spans(lines):
        if heading == "Dry Run":
            return "\n".join(lines[:start + 1] + ["", widget(data)] + lines[start + 1:])
    return text


def all_trees(repo, examples):
    """{note path relative to `repo`: call tree data} for every LeetCode note whose solutions recurse."""
    from notebook.model import load_notes
    notes, _ = load_notes()
    out = {}
    for note in notes:
        data = tree_run.tree_note(note.path, examples.get(str(note.number)))
        if data:
            out[note.path.relative_to(repo)] = data
    return out
