"""Put a bug replay at the end of the Bugs to Watch section of every note listed in tools/bug_replay.json
(build_site.py). The data bug_run.py records goes into a `data-bugs` attribute (no extra request, not indexed by
the site search); tools/site/assets/javascripts/bug.js turns the box into the player.
"""
import html
import json
from pathlib import Path

from page_transforms import section_spans

import bug_run

DATA = Path(__file__).resolve().parents[1] / "bug_replay.json"


def widget(data):
    payload = html.escape(json.dumps(data, separators=(",", ":"), ensure_ascii=False), quote=True)
    return f'<div class="nb-bugs" data-bugs="{payload}"></div>'


def inject(text, data):
    """The page with the replay at the end of its Bugs to Watch section; unchanged without data or section."""
    if not data:
        return text
    lines = text.split("\n")
    for heading, start, end in section_spans(lines):
        if heading == "Bugs to Watch":
            while end > start and not lines[end - 1].strip():
                end -= 1
            return "\n".join(lines[:end] + ["", widget(data), ""] + lines[end:])
    return text


def all_bugs(repo, examples, data_path=DATA):
    """{note path relative to `repo`: {"bugs": [replay, ...]}} for every note with bugs in the data file."""
    import harness
    data = json.loads(Path(data_path).read_text(encoding="utf-8")) if Path(data_path).exists() else {}
    out = {}
    for number, bugs in data.items():
        path = harness.lc_path(int(number))
        replays = [bug_run.replay(path, examples.get(number), bug) for bug in bugs if "input" in bug]
        if replays:
            out[path.resolve().relative_to(repo)] = {"bugs": replays}
    return out
