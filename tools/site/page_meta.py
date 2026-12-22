"""What search engines, link previews and the site's own search box see of a page (tools/site/build_site.py).

* describe: a one-sentence description per page, written into its front matter; tools/site/theme/main.html turns it
  into the description and Open Graph tags. Without it every page shared the site's one description.
* trim_search: keeps solutions, tables and personal sections out of the search index (`data-search-exclude`). The
  index holds what a reader would search for: statements, signals, reasoning, bugs, concept pages.
"""
import json
import re

from page_transforms import code_lines, section_spans

LIMIT = 158  # about what a search result shows
NOTE_TITLE_RE = re.compile(r"^# (?:(\d+)|(?:DP|GFG)\d+)\. (.+)$", re.M)
DIFFICULTY_RE = re.compile(r"\A---\n(?:.*\n)*?difficulty: (\w+)\n")
FRONT_RE = re.compile(r"\A---\n(.*?\n)---\n", re.S)
STATEMENTS = ("Problem Statement", "Problem", "One-Minute Answer")  # where a page says what it is about
NOT_PROSE = ("#", "|", "<", ">", "*[", "```", "!!!", "???", "===", "---", "[![", "**Link", "**Status", "**Subject",
             "**Theory", "**Lecture", "**Sheets")
LIST_ITEM_RE = re.compile(r"^\s*(?:[*+-]|\d+\.)\s")
# Sections that repeat code, trace numbers or hold a reader's own notes.
UNSEARCHED = {"Solutions", "Solution", "Pandas", "Code, line by line", "Dry Run", "Test Cases", "My Attempts",
              "Say It Out Loud", "Related", "Clarifying Questions", "At a glance", "Example"}


def plain(text):
    """Markdown as the words it shows."""
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\((?:[^()]|\([^()]*\))*\)", r"\1", text)
    text = re.sub(r"<[a-z/][^>]*>", "", text)
    text = re.sub(r"\*\*|`|(?<!\w)[*_](?=\w)|(?<=\w)[*_](?!\w)", "", text)
    return re.sub(r"\s+", " ", re.sub(r"\\([.*_#|])", r"\1", text)).strip()


def clip(text, limit=LIMIT):
    """`text` cut at a sentence or a word so that it fits."""
    if len(text) <= limit:
        return text
    stop = text.rfind(". ", limit // 2, limit)
    if stop != -1:
        return text[:stop + 1]
    return text[:text.rfind(" ", 0, limit - 1)].rstrip(" ,;:(") + "…"


def first_paragraph(lines):
    """The first run of prose lines, joined; "" when there is none."""
    out = []
    for line, code in zip(lines, code_lines(lines)):
        prose = line.strip() and not code and not line.lstrip().startswith(NOT_PROSE) and not LIST_ITEM_RE.match(line)
        if prose:
            out.append(line.strip())
        elif out:
            break
    return plain(" ".join(out))


def describe(text):
    """One sentence about the page from its source Markdown: a note's title, difficulty and statement, else the
    page's first paragraph."""
    front = FRONT_RE.match(text)
    lines = text[front.end():].split("\n") if front else text.split("\n")
    sections = {name: lines[start + 1:end] for name, start, end in section_spans(lines)}
    about = next((p for p in (first_paragraph(sections.get(name, [])) for name in STATEMENTS) if p), "")
    title = NOTE_TITLE_RE.search(text)
    if title and about:
        level = DIFFICULTY_RE.match(text)
        kind = ", ".join(filter(None, [f"LeetCode {title.group(1)}" if title.group(1) else "",
                                       level.group(1).lower() if level else ""]))
        return clip(f"{plain(title.group(2))}{f' ({kind})' if kind else ''}: {about}")
    return clip(about or first_paragraph(lines))


def add_front_matter(text, **fields):
    """The page with `fields` added to its front matter (created when it has none); empty values are skipped."""
    new = "".join(f"{key}: {json.dumps(value, ensure_ascii=False)}\n" for key, value in fields.items() if value)
    if not new:
        return text
    front = FRONT_RE.match(text)
    return f"---\n{front.group(1)}{new}---\n{text[front.end():]}" if front else f"---\n{new}---\n\n{text}"


def unsearched(heading):
    return heading in UNSEARCHED or heading.startswith("Code Snippet")


def trim_search(text, tables=False):
    """Mark the sections in UNSEARCHED (with their subsections), and every table when `tables`, to be left out of
    the search index. The page itself looks the same."""
    lines = text.split("\n")
    skip = set()
    for name, start, end in section_spans(lines):
        if unsearched(name):
            skip |= {i for i in range(start, end) if re.match(r"#{2,6} ", lines[i])}
    out, in_table = [], False
    for i, (line, code) in enumerate(zip(lines, code_lines(lines))):
        row = tables and not code and line.startswith("|")
        if row != in_table:
            out += ["<div data-search-exclude markdown>", ""] if row else ["", "</div>"]
            in_table = row
        out.append(line + " { data-search-exclude }" if i in skip and not code and "{" not in line else line)
    return "\n".join(out + ["", "</div>"] if in_table else out)
