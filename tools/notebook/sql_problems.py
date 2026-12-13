"""SQL_Problems/: parse and lint the LeetCode SQL notes, and render the folder's progress table.

A note (LeetcodeTemplates/SqlTemplate.md) starts with front matter, then its title, link, status and theory link:

    ---
    difficulty: Easy
    order: any
    ---

    # 1757. Recyclable and Low Fat Products

    **Link:** [LeetCode 1757](https://leetcode.com/problems/recyclable-and-low-fat-products/)
    **Status:** Needs review
    **Theory:** [09. SQL Basics](../Interview_Prep/SQL/09_Basics_Filters_and_Set_Operators.md)

* `order` is `any` (rows compared as a set) or `required` (the problem fixes the row order).
* `kind` is optional: `query` (default), `delete` (the solution changes `table`, which is then compared) or
  `function` (the solution creates a function, called with the example's `argument`).
* `## Example` holds one or more pairs of a ```tables block and a ```result block. A tables block is an optional
  `argument = N` line, then per table a `Name (col TYPE, ...)` line (MySQL types, as LeetCode lists them) and
  one `a | b | c` line per row; tables are separated by a blank line. A result block is a header line and rows.
  `NULL` is SQL NULL; wrap a value in double quotes to keep spaces or a `|` (JSON string syntax).
* Every section in REQUIRED_SECTIONS is present, plus one section per solution in SOLUTIONS, each holding exactly
  one code block. SQL dialects whose queries are identical share one heading, listed in DIALECTS order
  (`## MySQL, PostgreSQL, SQL Server`): two separate dialect sections with the same query are an error.
"""
import json
import re
from dataclasses import dataclass

from notebook.model import (DIFFICULTIES, EMOJI_RE, HEADER_RE, LINK_LINE_RE, REPO, STATUS_RE, STATUSES,
                            front_matter, leetcode_slug, note_paths, title_letters)
from notebook.sql_tables import Example, parse_result, parse_tables

FOLDER = REPO / "SQL_Problems"
PLAN_FILE = REPO / "tools" / "sql_plan.json"
DIALECTS = ("MySQL", "PostgreSQL", "SQL Server", "Oracle")
SOLUTIONS = DIALECTS + ("Pandas",)
DIALECT_SEP = ", "
REQUIRED_SECTIONS = ("Problem", "Example", "Approach", "Dialect Differences", "Traps", "Say It Out Loud",
                     "My Attempts")
KINDS = ("query", "delete", "function")
ORDERS = ("any", "required")
THEORY_RE = re.compile(r"^\*\*Theory:\*\* \[[^\]]+\]\((\.\./Interview_Prep/SQL/[\w.-]+\.md)\)$", re.M)
BLOCK_RE = re.compile(r"^```(tables|result)\n(.*?)^```$", re.M | re.S)
README_START, README_END = "<!-- generated:sql-progress -->", "<!-- /generated:sql-progress -->"


@dataclass(frozen=True)
class SqlNote:
    path: object
    number: int
    title: str
    difficulty: str
    status: str
    order: str
    kind: str
    table: str | None
    examples: tuple
    solutions: dict  # section name -> code


def sections(body):
    """{heading: text} for every '## heading' in the body."""
    parts = re.split(r"^## (.+)$", body, flags=re.M)
    return {parts[i].strip(): parts[i + 1] for i in range(1, len(parts) - 1, 2)}


def code_blocks(text, lang):
    return re.findall(rf"^```{lang}\n(.*?)^```$", text, re.M | re.S)


def dialect_headings(found):
    """({dialect: heading}, errors) for the headings that name only SQL dialects, e.g. 'MySQL, Oracle'."""
    owner, errors = {}, []
    for heading in found:
        names = heading.split(DIALECT_SEP)
        if not all(name in DIALECTS for name in names):
            continue
        if sorted(names, key=DIALECTS.index) != names or len(set(names)) != len(names):
            errors.append(f"'## {heading}': list each dialect once, in the order {DIALECT_SEP.join(DIALECTS)}")
        for name in names:
            if name in owner and owner[name] != heading:
                errors.append(f"{name} is under both '## {owner[name]}' and '## {heading}'")
            owner.setdefault(name, heading)
    return owner, errors


def solution_blocks(found):
    """({solution: code}, errors): one code block per solution, from its own or a shared dialect heading."""
    owner, errors = dialect_headings(found)
    solutions, first = {}, {}
    for name in SOLUTIONS:
        heading = owner.get(name, name)
        if heading not in found:
            errors.append(f"missing the section '## {name}' (identical dialects share one heading, "
                          f"e.g. '## MySQL{DIALECT_SEP}PostgreSQL')")
            continue
        blocks = code_blocks(found[heading], "python" if name == "Pandas" else "sql")
        if len(blocks) != 1 or not blocks[0].strip():
            errors.append(f"## {heading} needs exactly one non-empty code block")
            continue
        solutions[name] = blocks[0]
        if name in DIALECTS:
            first.setdefault(heading, blocks[0].strip())
    seen = {}
    for heading, code in first.items():
        if code in seen:
            names = sorted(seen[code].split(DIALECT_SEP) + heading.split(DIALECT_SEP), key=DIALECTS.index)
            errors.append(f"'## {seen[code]}' and '## {heading}' hold the same query: "
                          f"write it once under '## {DIALECT_SEP.join(names)}'")
        seen.setdefault(code, heading)
    return solutions, errors


def plan():
    return json.loads(PLAN_FILE.read_text(encoding="utf-8"))


def parse_examples(text):
    blocks = BLOCK_RE.findall(text)
    kinds = [kind for kind, _ in blocks]
    if not blocks or kinds != ["tables", "result"] * (len(blocks) // 2) or len(blocks) % 2:
        raise ValueError("## Example needs pairs of ```tables then ```result blocks")
    examples = []
    for (_, tables), (_, result) in zip(blocks[::2], blocks[1::2]):
        parsed, argument = parse_tables(tables)
        header, rows = parse_result(result)
        examples.append(Example(parsed, argument, header, rows))
    return tuple(examples)


def check_head(fields, body, path, number):
    """Front matter, title, link, status and theory errors."""
    errors = []
    if fields.get("difficulty") not in DIFFICULTIES:
        errors.append(f"difficulty must be one of {DIFFICULTIES}")
    if fields.get("order") not in ORDERS:
        errors.append(f"order must be one of {ORDERS}")
    if fields.get("kind", "query") not in KINDS:
        errors.append(f"kind must be one of {KINDS}")
    if (fields.get("kind") == "delete") != ("table" in fields):
        errors.append("kind: delete needs `table:` (and only it does)")
    extra = set(fields) - {"difficulty", "order", "kind", "table"}
    if extra:
        errors.append(f"unknown front matter fields {sorted(extra)}")
    header = HEADER_RE.match(body.lstrip("\n").split("\n", 1)[0])
    if not header or int(header.group(1)) != number:
        errors.append(f"first line after the front matter must be '# {number}. Title'")
    elif title_letters(path.name.split(".", 1)[1][:-3]) != title_letters(header.group(2)):
        errors.append("file name does not spell the title: rename the file")
    else:
        slug = leetcode_slug(header.group(2))
        if f"**Link:** [LeetCode {number}](https://leetcode.com/problems/{slug}/)" not in body \
                or not LINK_LINE_RE.search(body):
            errors.append(f"the link line must read '**Link:** [LeetCode {number}]"
                          f"(https://leetcode.com/problems/{slug}/)'")
    statuses = STATUS_RE.findall(body)
    if len(statuses) != 1 or statuses[0].strip() not in STATUSES:
        errors.append(f"need exactly one status line, one of {list(STATUSES)}")
    theory = THEORY_RE.search(body)
    if not theory or not (path.parent / theory.group(1)).resolve().is_file():
        errors.append("need a '**Theory:** [title](../Interview_Prep/SQL/NN_Page.md)' line to an existing page")
    return errors, header


def parse(path):
    """(SqlNote, []) for a well-formed note, or (None, [errors])."""
    rel = path.relative_to(REPO).as_posix() if path.is_relative_to(REPO) else path.name
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    try:
        fields, body = front_matter(text)
    except ValueError as err:
        return None, [f"{rel}: {err}"]
    number = int(path.name.split(".", 1)[0])
    errors, header = check_head(fields, body, path, number)
    found = sections(body)
    errors += [f"missing the section '## {name}' (see LeetcodeTemplates/SqlTemplate.md)"
               for name in REQUIRED_SECTIONS if name not in found]
    solutions, problems = solution_blocks(found)
    errors += problems
    examples = ()
    try:
        examples = parse_examples(found.get("Example", ""))
    except ValueError as err:
        errors.append(str(err))
    emoji = EMOJI_RE.search(body)
    if emoji:
        errors.append(f"emoji {emoji.group()!r} in the body: use plain text")
    if re.search(r"\bTODO\b", body):
        errors.append("unfinished: the note still says TODO")
    if errors or header is None:
        return None, [f"{rel}: {e}" for e in errors]
    note = SqlNote(path, number, header.group(2).strip(), fields["difficulty"],
                   STATUSES[STATUS_RE.findall(body)[0].strip()], fields["order"], fields.get("kind", "query"),
                   fields.get("table"), examples, solutions)
    return note, []


def sql_paths():
    return sorted(p for p in FOLDER.glob("*.md") if re.match(r"\d+\.", p.name)) if FOLDER.is_dir() else []


def load():
    """(notes, errors) for every note in SQL_Problems/, plus plan and numbering errors."""
    planned = {p["number"] for s in plan()["sections"] for p in s["problems"]}
    dsa = {int(p.name.split(".", 1)[0]) for p in note_paths()}
    notes, errors = [], []
    for path in sql_paths():
        note, problems = parse(path)
        errors += problems
        if note is None:
            continue
        if note.number not in planned:
            errors.append(f"{path.name}: add {note.number} to tools/sql_plan.json")
        if note.number in dsa:
            errors.append(f"{path.name}: {note.number} is also a DSA note number")
        notes.append(note)
    stray = [p.name for p in FOLDER.glob("*.md") if p.name != "README.md" and not re.match(r"\d+\.", p.name)]
    errors += [f"SQL_Problems/{name}: notes are named N.Title.md" for name in stray]
    return notes, errors


def render_progress(notes):
    """The README's generated block: every planned problem by section, linked to its note when it exists."""
    by_number = {n.number: n for n in notes}
    solved = sum(n.status == "solved" for n in notes)
    total = sum(len(s["problems"]) for s in plan()["sections"])
    lines = [README_START, "", f"**{len(notes)} of {total} written; {solved} marked Solved.**"]
    for section in plan()["sections"]:
        lines += ["", f"### {section['name']}", "", "| # | Problem | Difficulty | Status | Theory |",
                  "|---|---|---|---|---|"]
        for p in section["problems"]:
            note = by_number.get(p["number"])
            theory = f"[{p['theory'][:2]}](../Interview_Prep/SQL/{p['theory']})"
            if note:
                status = "Solved" if note.status == "solved" else "Needs review"
                lines.append(f"| {p['number']} | [{note.title}]({note.path.name}) | {note.difficulty} | "
                             f"{status} | {theory} |")
            else:
                url = f"https://leetcode.com/problems/{leetcode_slug(p['title'])}/"
                lines.append(f"| {p['number']} | [{p['title']}]({url}) (no note yet) | | | {theory} |")
    return "\n".join(lines + ["", README_END])


def readme_with_progress(text, notes):
    i, j = text.find(README_START), text.find(README_END)
    if i == -1 or j == -1:
        raise ValueError(f"SQL_Problems/README.md must contain {README_START} … {README_END}")
    return text[:i] + render_progress(notes) + text[j + len(README_END):]
