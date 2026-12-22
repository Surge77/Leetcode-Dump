"""Site-only study features added while staging a page (tools/site/build_site.py).

* solution_tabs: a note's consecutive `## Code Snippet (Brute Force)` / `(Optimized)` / ... sections become one
  `## Solutions` section with a tab each (linked across notes, so the tab you pick stays picked).
* code_annotations: on pattern pages, a code block numbered `# (k)` followed by its `| # | What | Why |` table
  becomes Zensical code annotations (a clickable marker on each line opens its explanation); the full table stays
  below in a collapsed box.
* dashboard: the home page gets a card per pattern folder with its notes and how many are solved.
* edit_link / glossary: an "Edit this page on GitHub" link, and hover definitions for the acronyms in GLOSSARY.
"""
import re

from page_transforms import code_lines, section_spans

GITHUB_EDIT = "https://github.com/Surge77/Leetcode-Dump/edit/master/"
SNIPPET_RE = re.compile(r"^Code Snippet \((.+)\)$")
MARKER_RE = re.compile(r"(\s#\s\((\d+)\))\s*$")
GLOSSARY = {
    "DSU": "Disjoint set union (union-find): merge groups and ask which group an item is in, in near O(1)",
    "LIS": "Longest increasing subsequence",
    "LCS": "Longest common subsequence",
    "LCA": "Lowest common ancestor: the deepest node that has both given nodes below it",
    "MST": "Minimum spanning tree: the cheapest set of edges that connects every vertex",
    "KMP": "Knuth-Morris-Pratt: string search in O(n + m) using the pattern's prefix function",
    "SCC": "Strongly connected component: a maximal set of vertices that can all reach each other",
    "DAG": "Directed acyclic graph: a directed graph with no cycle, so it has a topological order",
    "CTE": "Common table expression: a named subquery written with WITH",
    "LRU": "Least recently used: evict the entry that was used longest ago",
    "LFU": "Least frequently used: evict the entry with the fewest uses",
    "RMQ": "Range minimum query",
    "MEX": "Minimum excluded value: the smallest non-negative integer not in the set",
    "GCD": "Greatest common divisor",
    "LCM": "Least common multiple",
    "TLE": "Time Limit Exceeded",
    "MLE": "Memory Limit Exceeded",
}


def tab(label, body):
    while body and not body[0].strip():
        body = body[1:]
    while body and not body[-1].strip():
        body = body[:-1]
    return [f'=== "{label}"', ""] + [f"    {b}" if b.strip() else "" for b in body] + [""]


def solution_tabs(text):
    lines = text.split("\n")
    spans = section_spans(lines)
    runs, run = [], []
    for span in spans:
        if SNIPPET_RE.match(span[0]) and (not run or run[-1][2] == span[1]):
            run.append(span)
        else:
            if len(run) > 1:
                runs.append(run)
            run = [span] if SNIPPET_RE.match(span[0]) else []
    if len(run) > 1:
        runs.append(run)
    for run in reversed(runs):
        block = ["## Solutions", ""]
        for heading, start, end in run:
            label = SNIPPET_RE.match(heading)
            block += tab(label.group(1) if label else heading, lines[start + 1:end])
        lines[run[0][1]:run[-1][2]] = block
    return "\n".join(lines)


def table_after(lines, at):
    """(rows {number: (what, why)}, start, end) of a `| # | ... |` table starting at the first non-blank line."""
    while at < len(lines) and not lines[at].strip():
        at += 1
    if at >= len(lines) or not lines[at].replace(" ", "").startswith("|#|"):
        return None
    end = at
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    rows = {}
    for line in lines[at + 2:end]:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0].isdigit():
            rows[int(cells[0])] = (cells[1] if len(cells) > 1 else "", " | ".join(cells[2:]))
    return rows, at, end


def code_annotations(text):
    lines = text.split("\n")
    flags = code_lines(lines)
    out, i = [], 0
    while i < len(lines):
        if not (flags[i] and lines[i].lstrip().startswith("```python")):
            out.append(lines[i])
            i += 1
            continue
        end = i + 1
        while end < len(lines) and not (flags[end] and lines[end].strip() == "```"):
            end += 1
        block = lines[i:end + 1]
        markers = [int(m.group(2)) for m in map(MARKER_RE.search, block) if m]
        found = table_after(lines, end + 1) if markers else None
        if not found or not set(markers) <= set(found[0]):
            out += block
            i = end + 1
            continue
        rows, start, stop = found
        out += [MARKER_RE.sub(lambda m: f"{m.group(1)}!", line) for line in block] + [""]
        for k in range(1, max(markers) + 1):
            what, why = rows.get(k, ("", ""))
            what = what.replace("**", "")
            sep = "<br>" if what and why else ""
            out.append(f"{k}.  {'**' + what + '**' if what else ''}{sep}{why}".rstrip())
        out += ["", '??? info "Every numbered line, in one table"', ""]
        out += [f"    {line}" for line in lines[start:stop]] + [""]
        i = stop
    return "\n".join(out)


def dashboard(text, folders):
    """Pattern cards after the README's stats block. `folders`: [(title, link, notes, solved)]."""
    anchor = "<!-- /generated:stats -->"
    if anchor not in text or not folders:
        return text
    cards = ['', '## Patterns', '', 'Not sure which one a problem needs? Train it on the [Practice](practice.md) page.', '',
             '<div class="grid cards nb-patterns" markdown>', '']
    for title, link, total, solved in folders:
        share = round(100 * solved / total) if total else 0
        cards += [f"-   [**{title}**]({link})", "", f"    {total} notes" + (f" · {solved} solved" if solved else "")]
        if solved:
            cards.append(f'    <span class="nb-bar" title="{share}% solved"><span style="width: {share}%"></span>'
                         "</span>")
        cards.append("")
    cards += ["</div>", ""]
    return text.replace(anchor, anchor + "\n" + "\n".join(cards), 1)


def edit_link(text, rel):
    return text.rstrip("\n") + (f'\n\n<p class="nb-edit"><a href="{GITHUB_EDIT}{rel.as_posix()}">'
                                f"Edit this page on GitHub</a></p>\n")


def glossary(text):
    used = [term for term in GLOSSARY if re.search(rf"\b{term}\b", text)]
    if not used:
        return text
    return text.rstrip("\n") + "\n\n" + "\n".join(f"*[{term}]: {GLOSSARY[term]}" for term in used) + "\n"
