"""The `## Code, line by line` section of a note: why each key line of its solutions is written that way.

Sections are written as JSON, one entry per note, and applied by this script, so bulk writing stays mechanical:

    {"3": {"base": {"page": "Sliding_Window", "block": null},  # or "DP03" / "GFG05" for a classics note
           "optimized": [["if last.get(c, -1) >= left:", "a copy before left is outside the window ..."], ...],
           "brute": [["for start in range(len(s)):", "every substring starts somewhere ..."]]}}

`base` names the pattern page (and lettered block) whose numbered template the solution builds on, in which case
only the lines that differ from it are explained; null means no template fits and every key line is explained.
An entry with an `idea` (a few sentences that walk through the whole solution in words) explains its solution in
full: every line of the optimized code needs a row, and `base` only names the pattern it uses.
Each row quotes part of one line of the note's optimized (last) or brute-force (first) python block, and a quote
that is not there is rejected, so a table can never drift from the code it explains.

    python tools/walkthrough.py manifest out.json DP Greedy    # what a writer needs for each note of those folders
    python tools/walkthrough.py validate rows.json             # report problems, write nothing
    python tools/walkthrough.py apply rows.json                # validate, then write the valid sections
    python tools/walkthrough.py check                          # validate every note that has a section
"""
import json
import re
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from notebook.model import REPO, note_paths, taxonomy  # noqa: E402

TITLE = "Code, line by line"
# Every pattern folder: each note must have the section.
REQUIRED_FOLDERS = tuple(taxonomy()["folders"])
# Non-LeetCode notes (DPnn / GFGnn): keyed by that prefix and number, and required to have the section too.
CLASSIC_FOLDERS = {"DP_Classics": "DP", "GFG_Classics": "GFG"}
# Pattern pages whose template is explained line by line, so a note may build on them.
TEMPLATE_PAGES = ("Arrays_and_Hashing", "Backtracking", "Binary_Search", "Bit_Manipulation", "DP", "DP_Advanced",
                  "DP_Grid_and_Strings", "DP_Knapsack", "Design", "Divide_and_Conquer", "Graph_Advanced",
                  "Graph_Shortest_Path", "Graphs", "Greedy", "Intervals", "Linked_List", "Math",
                  "Matrix_and_Simulation", "Prefix_Sum", "Range_Queries", "Sliding_Window", "Stack", "Strings",
                  "Top_K_Elements", "Trees", "Trie", "Two_Pointers")
ROWS = {"optimized": (2, 8), "brute": (1, 3)}
FULL_ROWS = {"optimized": (2, 32), "brute": (1, 6)}  # for an entry with an idea
DOCSTRING_RE = re.compile(r'^[ \t]*""".*?"""', re.S | re.M)
IDEA_RE = re.compile(r"^\*\*In words:\*\* (.+)$", re.M)
# Lines that need no row in a full explanation: imports, signatures, a bare else, comments, closing brackets.
PLAIN_LINE_RE = re.compile(r"(?:from|import|class|def|#)\b|#|@|else:|[\])}]+$")
HEADINGS = {"optimized": "**Optimized solution**", "brute": "**Brute force**"}
CODE_RE = re.compile(r"^([ \t]*)```python[ \t]*\n(.*?)^\1```", re.S | re.M)
SECTION_RE = re.compile(rf"^## {re.escape(TITLE)}\n.*?(?=^## |\Z)", re.S | re.M)
BASE_RE = re.compile(r"^(?:Builds on|Uses) the \[[^\]]+\]\((?:\.\./(\w+)/)?README\.md#template\)(?: \(block ([A-Z])\))?",
                     re.M)
ROW_RE = re.compile(r"^\| `(.+?)` \| (.+) \|$")
BLOCK_HEADING_RE = re.compile(r"^### ([A-Z])\. ", re.M)


def python_blocks(text):
    return [textwrap.dedent(body) for _, body in CODE_RE.findall(text)]


def squash(s):
    return " ".join(s.split())


def page_blocks(page):
    """Lettered template blocks of a pattern page (empty when it has a single template)."""
    text = (REPO / page / "README.md").read_text(encoding="utf-8")
    template = text[text.index("## Template"):text.index("## Pitfalls")]
    return BLOCK_HEADING_RE.findall(template)


def escape(cell):
    return cell.replace("|", "\\|")


def render(entry, folder):
    base = entry.get("base")
    if base:
        target = "README.md" if base["page"] == folder else f"../{base['page']}/README.md"
        title = taxonomy()["folders"][base["page"]]["title"]
        block = f" (block {base['block']})" if base.get("block") else ""
        link = f"the [{title} template]({target}#template){block}"
        lead = (f"Uses {link}. Every line is explained here." if entry.get("idea") else
                f"Builds on {link}; only the lines that differ from it are explained.")
    else:
        lead = "No pattern template fits this solution, so every key line is explained."
    parts = [f"## {TITLE}", ""] + ([f"**In words:** {entry['idea'].strip()}", ""] if entry.get("idea") else []) + [lead]
    for kind in ("optimized", "brute"):
        parts += ["", HEADINGS[kind], "", "| Line | Why it is written this way |", "|---|---|"]
        parts += [f"| `{escape(code.strip())}` | {escape(why.strip())} |" for code, why in entry[kind]]
    return "\n".join(parts) + "\n"


def parse(text, folder):
    """The note's section as {"base", "optimized", "brute"}, or None when it has none."""
    match = SECTION_RE.search(text)
    if not match:
        return None
    section = match.group(0)
    found = BASE_RE.search(section)
    base = {"page": found.group(1) or folder, "block": found.group(2)} if found else None
    entry: dict = {"base": base}
    idea = IDEA_RE.search(section)
    if idea:
        entry["idea"] = idea.group(1)
    for kind in ("optimized", "brute"):
        start = section.find(HEADINGS[kind])
        rows = []
        if start != -1:
            for line in section[start:].split("\n")[1:]:
                if line.startswith("**"):
                    break
                row = ROW_RE.match(line)
                if row:
                    rows.append([row.group(1).replace("\\|", "|"), row.group(2).replace("\\|", "|")])
        entry[kind] = rows
    return entry


def unexplained(code, rows):
    """The lines of a solution that no row quotes, for an entry that explains it in full."""
    quotes = [squash(quote) for quote, _ in rows]
    lines = [squash(line) for line in DOCSTRING_RE.sub("", code).splitlines()]
    return [line for line in lines
            if line and not PLAIN_LINE_RE.match(line) and not any(q in line for q in quotes if q)]


def problems(text, entry):
    """Everything wrong with `entry` as the section of a note with this text, as messages."""
    out = []
    blocks = python_blocks(text)
    if len(blocks) < 2:
        return ["needs a brute-force and an optimized python block"]
    code = {"optimized": blocks[-1], "brute": blocks[0]}
    full = "idea" in entry
    if full and len(entry["idea"].split()) < 25:
        out.append("the idea is too short: walk through the whole solution in words")
    if full and "\n" in entry["idea"].strip():
        out.append("the idea must be one paragraph")
    if full:
        out += [f"optimized: no row explains `{line}`" for line in unexplained(code["optimized"], entry["optimized"])]
    for kind, (low, high) in (FULL_ROWS if full else ROWS).items():
        rows = entry.get(kind) or []
        if not low <= len(rows) <= high:
            out.append(f"{kind}: {len(rows)} rows, expected {low}-{high}")
        lines = [squash(line) for line in code[kind].splitlines()]
        for quote, why in rows:
            q = squash(quote)
            if "`" in quote or not q or not any(q in line for line in lines):
                out.append(f"{kind}: `{quote}` is not part of one line of the {kind} code")
            if len(why.split()) < 4:
                out.append(f"{kind}: the explanation of `{quote}` is too short")
    base = entry.get("base")
    if base:
        if base.get("page") not in TEMPLATE_PAGES:
            out.append(f"base page {base.get('page')!r} has no line-by-line template")
        else:
            letters = page_blocks(base["page"])
            if (base.get("block") or None) not in (letters or [None]):
                out.append(f"base block {base.get('block')!r} is not one of {letters or 'none'} on {base['page']}")
    return out


def with_section(text, section):
    """The note text with its section replaced, or added before the Dry Run (at the end without one)."""
    if SECTION_RE.search(text):
        return SECTION_RE.sub(lambda _: section + "\n", text, count=1).rstrip("\n") + "\n"
    if "\n## Dry Run\n" in text:
        return text.replace("\n## Dry Run\n", "\n" + section + "\n## Dry Run\n", 1)
    return text.rstrip("\n") + "\n\n" + section


def classic_paths():
    return sorted(p for folder, prefix in CLASSIC_FOLDERS.items()
                  for p in (REPO / folder).glob(f"{prefix}[0-9]*.md"))


def all_paths():
    return list(note_paths()) + classic_paths()


def key_of(path):
    """'322' for a LeetCode note, 'DP03' or 'GFG05' for a classics note."""
    return path.name.split(".")[0]


def by_key():
    return {key_of(p): p for p in all_paths()}


def section_text(text, title):
    match = re.search(rf"^## {re.escape(title)}\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return match.group(1).strip() if match else ""


def manifest(folders):
    out = []
    for path in all_paths():
        folder = path.parent.name
        if folder not in folders:
            continue
        text = path.read_text(encoding="utf-8")
        blocks = python_blocks(text)
        out.append({"number": key_of(path), "title": text.split("\n# ", 1)[1].split("\n")[0],
                    "folder": folder, "approach_ladder": section_text(text, "Approach Ladder"),
                    "why_it_works": section_text(text, "Why It Works"), "brute": blocks[0], "optimized": blocks[-1]})
    return out


def apply(entries, write=True):
    """Write every valid entry (unless `write` is False); return {key: [problems]} for the invalid ones."""
    paths, skipped = by_key(), {}
    for key, entry in entries.items():
        path = paths.get(str(int(key)) if str(key).isdigit() else str(key))
        if path is None:
            skipped[key] = ["no such note"]
            continue
        text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
        issues = problems(text, entry)
        if issues:
            skipped[key] = issues
            continue
        if write:
            path.write_text(with_section(text, render(entry, path.parent.name)), encoding="utf-8", newline="\n")
    return skipped


def check():
    """{relative path: [problems]} over every note that has, or must have, a section."""
    out = {}
    for path in all_paths():
        text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
        entry = parse(text, path.parent.name)
        if entry is None:
            required = path.parent.name in REQUIRED_FOLDERS or path.parent.name in CLASSIC_FOLDERS
            issues = [f"missing ## {TITLE}"] if required else []
        else:
            issues = problems(text, entry)
        if issues:
            out[path.relative_to(REPO).as_posix()] = issues
    return out


def main(argv):
    if argv[:1] == ["manifest"] and len(argv) >= 3:
        Path(argv[1]).write_text(json.dumps(manifest(set(argv[2:])), indent=1), encoding="utf-8")
        return 0
    if argv[:1] in (["apply"], ["validate"]) and len(argv) == 2:
        report = apply(json.loads(Path(argv[1]).read_text(encoding="utf-8")), write=argv[0] == "apply")
    elif argv == ["check"]:
        report = check()
    else:
        print(__doc__)
        return 2
    for name, issues in report.items():
        print(f"{name}: " + "; ".join(issues))
    print("ok" if not report else f"{len(report)} notes with problems")
    return 1 if report else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
