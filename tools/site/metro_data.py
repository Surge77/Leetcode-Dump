"""The notes as metro map data (metro_page.py draws it; metro_layout.py does the geometry).

* A line per pattern folder, in tools/taxonomy.json's learning order, routed as metro_lines.json says.
* Its stations are the folder's notes, easiest first, as on the pattern page (notebook.pages.ease).
* A note bridges to another line when one of its tags belongs to that line's pattern (`tags_any`, weight 2
  each) or its `## Related` section links to a note on that line (weight 1 each). Where two routes cross,
  the strongest bridge becomes the interchange.
"""
import json
import re
import sys
from pathlib import Path

import metro_layout

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

LINES_FILE = Path(__file__).with_name("metro_lines.json")
RELATED_RE = re.compile(r"^## Related\n(.*?)(?=^## |\Z)", re.S | re.M)
NOTE_LINK_RE = re.compile(r"\]\((?:[^)]*/)?(\d+)\.[^/)]*\.md\)")


def specs():
    return json.loads(LINES_FILE.read_text(encoding="utf-8"))["lines"]


def cartouche():
    """Top-left corner, in map units, of the map's title box (an empty corner of the routes)."""
    return tuple(json.loads(LINES_FILE.read_text(encoding="utf-8"))["cartouche"])


def related(text):
    """Problem numbers the note's Related section links to (as notes)."""
    match = RELATED_RE.search(text)
    return [int(n) for n in NOTE_LINK_RE.findall(match.group(1))] if match else []


def bridges(notes, taxonomy):
    """{(line, other line): [(weight, note number)]} strongest first."""
    tag_lines: dict[str, set] = {}
    for folder, info in taxonomy["folders"].items():
        for tag in info["tags_any"]:
            tag_lines.setdefault(tag, set()).add(folder)
    folder_of = {n.number: n.folder for n in notes}
    out: dict[tuple, list] = {}
    for note in notes:
        weight: dict[str, int] = {}
        for tag in note.tags:
            for other in tag_lines.get(tag, ()):
                weight[other] = weight.get(other, 0) + 2
        for number in related(note.path.read_text(encoding="utf-8")):
            other = folder_of.get(number)
            if other:
                weight[other] = weight.get(other, 0) + 1
        for other, w in weight.items():
            if other != note.folder:
                out.setdefault((note.folder, other), []).append((w, note.number))
    return {k: sorted(v, key=lambda x: (-x[0], x[1])) for k, v in out.items()}


def build(notes, taxonomy, lines=None):
    """Everything metro_page.py draws: {"lines": [...], "stations": [...], "crossings": [...], "gaps": {...}}."""
    from notebook.pages import ease
    lines = lines if lines is not None else specs()
    by_number = {n.number: n for n in notes}
    folders = [f for f in taxonomy["folders"] if f in lines and any(n.folder == f for n in notes)]
    order = {f: [n.number for n in sorted((n for n in notes if n.folder == f), key=ease)] for f in folders}
    routes = {f: metro_layout.route(lines[f]["start"], lines[f]["legs"]) for f in folders}
    placed = metro_layout.place(routes, order, bridges(notes, taxonomy))
    code = {f: lines[f]["code"] for f in folders}
    out_lines = []
    for f in folders:
        mine = [by_number[k] for k in order[f]]
        out_lines.append({"folder": f, "code": code[f], "color": lines[f]["color"],
                          "name": taxonomy["folders"][f]["title"], "points": routes[f],
                          "total": len(mine), "solved": sum(n.status == "solved" for n in mine)})
    stations = []
    for line, number, xy, other in placed["stations"]:
        note = by_number[number]
        stations.append({"number": number, "title": note.title, "difficulty": note.difficulty,
                         "solved": note.status == "solved", "line": code[line], "folder": line,
                         "href": f"{note.path.parent.name}/{note.path.stem}/", "xy": xy,
                         "via": code[other] if other else None})
    crossings = [{"xy": xy, "lines": [code[a], code[b]], "owner": code[o] if o else None}
                 for xy, a, b, o, _ in placed["crossings"]]
    return {"lines": out_lines, "stations": stations, "crossings": crossings, "gaps": placed["gaps"],
            "cartouche": cartouche()}
