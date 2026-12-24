"""The `## Code, line by line` section of a note: why each line of its solutions is written that way.

Sections are written as JSON, one entry per note, and applied by this script, so bulk writing stays mechanical:

    {"3": {"optimized": [["if last.get(c, -1) >= left:", "a copy before left is outside the window ..."], ...],
           "brute": [["for start in range(len(s)):", "every substring starts somewhere ..."]]}}

Each row quotes part of one line of the note's optimized (last) or brute-force (first) python block, and a quote
that is not there is rejected, so a table can never drift from the code it explains. Every line of the optimized code
needs a row. The solution as a whole is explained in the note's `## How It Works` section, before the code.

A solution between the two, such as `## Code Snippet (Quicksort)`, needs a table as well: "other": {"Quicksort": rows}.
It follows the rules of the optimized one. `apply` keeps the tables an entry does not mention. The tables stand in the
order of the code: brute force, the solutions in between, optimized.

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

from notebook import how  # noqa: E402
from notebook.model import REPO, note_paths  # noqa: E402

TITLE = "Code, line by line"
# Non-LeetCode notes (DPnn / GFGnn): keyed by that prefix and number.
CLASSIC_FOLDERS = {"DP_Classics": "DP", "GFG_Classics": "GFG"}
ROWS = {"optimized": (2, 40), "brute": (1, 6)}
EVERY_LINE = ROWS["optimized"]  # the limits of a table that explains every line
DOCSTRING_RE = re.compile(r'^[ \t]*""".*?"""', re.S | re.M)
# Lines that need no row: imports, signatures, a bare else, comments, closing brackets.
PLAIN_LINE_RE = re.compile(r"(?:from|import|class|def|#)\b|#|@|else:|[\])}]+$")
HEADINGS = {"optimized": "**Optimized solution**", "brute": "**Brute force**"}
CODE_RE = re.compile(r"^([ \t]*)```python[ \t]*\n(.*?)^\1```", re.S | re.M)
SECTION_RE = re.compile(rf"^## {re.escape(TITLE)}\n.*?(?=^## |\Z)", re.S | re.M)
ROW_RE = re.compile(r"^\| `(.+?)` \| (.+) \|$")
TABLE_RE = re.compile(r"^\*\*(.+)\*\*$", re.M)  # the name above each table
SNIPPET_RE = re.compile(r"^## Code Snippet \(([^\n]+)\)\n(.*?)(?=^## |\Z)", re.S | re.M)


def python_blocks(text):
    return [textwrap.dedent(body) for _, body in CODE_RE.findall(text)]


def named_blocks(text):
    """{name: last python block} of the `## Code Snippet (name)` sections."""
    blocks = {name: python_blocks(body) for name, body in SNIPPET_RE.findall(text)}
    return {name: found[-1] for name, found in blocks.items() if found}


def middle_names(text):
    """The names of the solutions between the first and the last python block, in the order of the code."""
    blocks = python_blocks(text)
    return [name for name, code in named_blocks(text).items() if code not in (blocks[0], blocks[-1])] if blocks else []


def squash(s):
    return " ".join(s.split())


def escape(cell):
    return cell.replace("|", "\\|")


def render(entry):
    parts = [f"## {TITLE}"]
    others = [(f"**{name}**", rows) for name, rows in entry.get("other", {}).items()]
    for heading, rows in [(HEADINGS["brute"], entry["brute"]), *others, (HEADINGS["optimized"], entry["optimized"])]:
        parts += ["", heading, "", "| Line | Why it is written this way |", "|---|---|"]
        parts += [f"| `{escape(code.strip())}` | {escape(why.strip())} |" for code, why in rows]
    return "\n".join(parts) + "\n"


def parse(text):
    """The note's section as {"optimized", "brute"} and "other" if it has more tables, or None without a section."""
    match = SECTION_RE.search(text)
    if not match:
        return None
    section = match.group(0)
    pieces = TABLE_RE.split(section)  # [before the first table, name, table, name, table, ...]
    tables = {name: table_rows(table) for name, table in zip(pieces[1::2], pieces[2::2])}
    entry = {kind: tables.pop(heading.strip("*"), []) for kind, heading in HEADINGS.items()}
    return {**entry, "other": tables} if tables else entry


def parse_order(text):
    """The names above the tables of the section, from top to bottom."""
    match = SECTION_RE.search(text)
    return TABLE_RE.findall(match.group(0)) if match else []


def table_rows(table):
    rows = filter(None, map(ROW_RE.match, table.split("\n")))
    return [[cell.replace("\\|", "|") for cell in row.groups()] for row in rows]


def unexplained(code, rows):
    """The lines of a solution that no row quotes."""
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
    out += table_problems("optimized", blocks[-1], entry.get("optimized") or [], EVERY_LINE)
    out += table_problems("brute", blocks[0], entry.get("brute") or [], ROWS["brute"])
    named = named_blocks(text)
    for name, rows in entry.get("other", {}).items():
        if f"**{name}**" in HEADINGS.values():
            out.append(f"{name}: this name belongs to another table, rename the solution")
        elif name in named:
            out += table_problems(name, named[name], rows, EVERY_LINE)
        else:
            out.append(f"{name}: the note has no python block under '## Code Snippet ({name})'")
    return out


def table_problems(kind, code, rows, limits):
    """What is wrong with the rows that explain one block of code."""
    low, high = limits
    out = [f"{kind}: no row explains `{line}`" for line in unexplained(code, rows)] if limits == EVERY_LINE else []
    if not low <= len(rows) <= high:
        out.append(f"{kind}: {len(rows)} rows, expected {low}-{high}")
    lines = [squash(line) for line in code.splitlines()]
    for quote, why in rows:
        q = squash(quote)
        if "`" in quote or not q or not any(q in line for line in lines):
            out.append(f"{kind}: `{quote}` is not part of one line of the {kind} code")
        if len(why.split()) < 4:
            out.append(f"{kind}: the explanation of `{quote}` is too short")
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
                    "how_it_works": section_text(text, how.TITLE), "brute": blocks[0], "optimized": blocks[-1]})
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
        others = dict((parse(text) or {}).get("other", {}))
        others.update(entry.get("other", {}))
        order = list(named_blocks(text))
        others = dict(sorted(others.items(), key=lambda item: order.index(item[0]) if item[0] in order else -1))
        entry = {**entry, "other": others} if others else entry
        issues = problems(text, entry)
        if issues:
            skipped[key] = issues
            continue
        if write:
            path.write_text(with_section(text, render(entry)), encoding="utf-8", newline="\n")
    return skipped


def section_issues(text):
    """Everything wrong with how a note explains its solution: in words before the code, then line by line."""
    middle, entry = middle_names(text), parse(text)
    issues = how.issues(section_text(text, how.TITLE), middle)
    if not entry:
        return [*issues, f"missing ## {TITLE}"]
    issues += [f"{name}: no table under ## {TITLE}" for name in middle if name not in entry.get("other", {})]
    if parse_order(text) != ["Brute force", *middle, "Optimized solution"]:
        issues.append(f"## {TITLE}: the tables must stand in the order of the code")
    return issues + problems(text, entry)


def check():
    """{relative path: [problems]} over every note."""
    out = {}
    for path in all_paths():
        issues = section_issues(path.read_text(encoding="utf-8").replace("\r\n", "\n"))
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
