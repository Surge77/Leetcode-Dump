"""The `## Code, line by line` section of a note: why each line of its solutions is written that way.

Sections are written as JSON, one entry per note, and applied by this script, so bulk writing stays mechanical:

    {"3": {"optimized": [["if last.get(c, -1) >= left:", "a copy before left is outside the window ..."], ...],
           "brute": [["for start in range(len(s)):", "every substring starts somewhere ..."]]}}

Each row quotes part of one line of the note's optimized (last) or brute-force (first) python block, and a quote
that is not there is rejected, so a table can never drift from the code it explains. Every line of the optimized code
needs a row. The solution as a whole is explained in the note's `## How It Works` section, before the code.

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

from notebook.model import REPO, note_paths  # noqa: E402

TITLE = "Code, line by line"
# Non-LeetCode notes (DPnn / GFGnn): keyed by that prefix and number.
CLASSIC_FOLDERS = {"DP_Classics": "DP", "GFG_Classics": "GFG"}
HOW = "How It Works"
HOW_WORDS = 25  # its first paragraph walks through the whole solution, so it cannot be shorter
ROWS = {"optimized": (2, 40), "brute": (1, 6)}
DOCSTRING_RE = re.compile(r'^[ \t]*""".*?"""', re.S | re.M)
# Lines that need no row: imports, signatures, a bare else, comments, closing brackets.
PLAIN_LINE_RE = re.compile(r"(?:from|import|class|def|#)\b|#|@|else:|[\])}]+$")
HEADINGS = {"optimized": "**Optimized solution**", "brute": "**Brute force**"}
CODE_RE = re.compile(r"^([ \t]*)```python[ \t]*\n(.*?)^\1```", re.S | re.M)
SECTION_RE = re.compile(rf"^## {re.escape(TITLE)}\n.*?(?=^## |\Z)", re.S | re.M)
ROW_RE = re.compile(r"^\| `(.+?)` \| (.+) \|$")


def python_blocks(text):
    return [textwrap.dedent(body) for _, body in CODE_RE.findall(text)]


def squash(s):
    return " ".join(s.split())


def escape(cell):
    return cell.replace("|", "\\|")


def render(entry):
    parts = [f"## {TITLE}"]
    for kind in ("optimized", "brute"):
        parts += ["", HEADINGS[kind], "", "| Line | Why it is written this way |", "|---|---|"]
        parts += [f"| `{escape(code.strip())}` | {escape(why.strip())} |" for code, why in entry[kind]]
    return "\n".join(parts) + "\n"


def parse(text):
    """The note's section as {"optimized", "brute"}, or None when it has none."""
    match = SECTION_RE.search(text)
    if not match:
        return None
    section = match.group(0)
    entry = {}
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
    code = {"optimized": blocks[-1], "brute": blocks[0]}
    out += [f"optimized: no row explains `{line}`" for line in unexplained(code["optimized"], entry["optimized"])]
    for kind, (low, high) in ROWS.items():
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
                    "how_it_works": section_text(text, HOW), "brute": blocks[0], "optimized": blocks[-1]})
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
            path.write_text(with_section(text, render(entry)), encoding="utf-8", newline="\n")
    return skipped


def section_issues(text):
    """Everything wrong with how a note explains its solution: in words before the code, then line by line."""
    first = section_text(text, HOW).split("\n\n")[0]
    issues = [] if len(first.split()) >= HOW_WORDS else [f"## {HOW} must walk through the whole solution in words"]
    entry = parse(text)
    return issues + (problems(text, entry) if entry else [f"missing ## {TITLE}"])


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
