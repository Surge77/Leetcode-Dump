"""Site-only rewrites of a staged page (tools/site/build_site.py); the repo's Markdown stays as GitHub shows it.

* meta_header: the `**Link:**`, `**Status:**`, `**Theory:**` and `**Lecture:**` lines under a note's title, which
  Markdown would run together into one line, become one row of chips: difficulty, status, then the links.
* escape_numbered_bullets: a safety net for pages the linter does not check. `* 740. Delete and Earn` is a bullet
  holding an ordered list that starts at 740 (the theme numbers it "a."); notes write `740\\.` already.
* github_alerts: GitHub's alert blocks (`> [!TIP]` then `> ` lines), which the notes use for Recognition Signal,
  Bugs to Watch, Traps and Dialect Differences, become the theme's admonitions of the same kind and title.
* glance_card: the `| At a glance | |` table under a note's header is wrapped so it is styled as a compact card.
"""
import re

FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
META_RE = re.compile(r"^\*\*(Link|Status|Theory|Lecture):\*\* (.+)$")
FRONT_RE = re.compile(r"\A---\n(.*?)\n---\n", re.S)
DIFFICULTY_RE = re.compile(r"^difficulty: (Easy|Medium|Hard)$", re.M)
BULLET_NUMBER_RE = re.compile(r"^(\s*[*+-]\s+)(\d+)\.(?=\s)")
ALERT_RE = re.compile(r"^> \[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*$")
ADMONITIONS = {"NOTE": "note", "TIP": "tip", "IMPORTANT": "info", "WARNING": "warning", "CAUTION": "danger"}
STATUS_CHIPS = {"Solved": "solved", "Re-check": "review", "Needs review": "review"}


def code_lines(lines):
    """[bool]: whether each line is part of a fenced code block (its fences included)."""
    flags, fence = [], None
    for line in lines:
        match = FENCE_RE.match(line)
        if fence is None and match:
            fence = match.group(1)
            flags.append(True)
        elif fence is not None:
            flags.append(True)
            if match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence) \
                    and line.strip() == match.group(1):
                fence = None
        else:
            flags.append(False)
    return flags


def headings(lines, level="## "):
    """Indexes of the heading lines of one level that are outside code blocks."""
    return [i for i, (line, code) in enumerate(zip(lines, code_lines(lines))) if not code and line.startswith(level)]


def section_spans(lines):
    """[(heading text, start index, end index)] for every '## ' section; end is the next heading or the end."""
    starts = headings(lines)
    ends = starts[1:] + [len(lines)]
    return [(lines[s][3:].strip(), s, e) for s, e in zip(starts, ends)]


def chip(kind, text):
    return f'<span class="nb-chip nb-chip--{kind}">{text}</span>'


def meta_header(text):
    lines = text.split("\n")
    titles = headings(lines, "# ")
    if not titles:
        return text
    start = titles[0] + 1
    while start < len(lines) and not lines[start].strip():
        start += 1
    fields: dict[str, str] = {}
    end = scan = start
    while scan < len(lines):  # meta lines, possibly separated by blank lines
        match = META_RE.match(lines[scan])
        if match:
            fields[match.group(1)] = match.group(2)
            end = scan = scan + 1
        elif not lines[scan].strip():
            scan += 1
        else:
            break
    if end == start:
        return text
    items = []
    front = FRONT_RE.match(text)
    difficulty = DIFFICULTY_RE.search(front.group(1)) if front else None
    if difficulty:
        items.append(chip(difficulty.group(1).lower(), difficulty.group(1)))
    status = fields.get("Status", "").strip()
    if status in STATUS_CHIPS:
        items.append(chip(STATUS_CHIPS[status], status))
    elif status:  # a free-form status (e.g. a template's "Memorise ...") stays readable
        items.append(f'<span class="nb-meta__item">Status: {status}</span>')
    for key in ("Link", "Lecture", "Theory"):
        if key in fields:
            label = "" if key == "Link" else f"{key}: "
            items.append(f'<span class="nb-meta__item">{label}{fields[key].strip()}</span>')
    block = ['<div class="nb-meta" markdown>', "", "\n".join(items), "", "</div>"]
    return "\n".join(lines[:start] + block + lines[end:])


def escape_numbered_bullets(text):
    lines = text.split("\n")
    return "\n".join(line if code else BULLET_NUMBER_RE.sub(r"\1\2\\.", line)
                     for line, code in zip(lines, code_lines(lines)))


def github_alerts(text):
    lines = text.split("\n")
    flags = code_lines(lines)
    out, i = [], 0
    while i < len(lines):
        match = None if flags[i] else ALERT_RE.match(lines[i])
        if not match:
            out.append(lines[i])
            i += 1
            continue
        kind = match.group(1)
        body, i = [], i + 1
        while i < len(lines) and lines[i].startswith(">"):
            body.append(re.sub(r"^> ?", "", lines[i]))
            i += 1
        out += [f'!!! {ADMONITIONS[kind]} "{kind.title()}"', ""] + [f"    {b}" if b.strip() else "" for b in body] + [""]
    return "\n".join(out)


def glance_card(text):
    lines = text.split("\n")
    flags = code_lines(lines)
    start = next((i for i, line in enumerate(lines) if not flags[i] and line.startswith("| At a glance |")), None)
    if start is None:
        return text
    end = start
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    return "\n".join(lines[:start] + ['<div class="nb-glance" markdown>', ""] + lines[start:end] + ["", "</div>"]
                     + lines[end:])


def transform(text):
    return glance_card(github_alerts(escape_numbered_bullets(meta_header(text))))
