"""The sections of a DSA note and their order: the problem, how to spot it, the approach, then the code and its
explanation, then everything that supports them. LeetcodeTemplates/ActiveTemplate.md shows it; the linter (model.py)
enforces it.
"""
import re

BEFORE_CODE = ("Problem Statement", "Recognition Signal", "Approach Ladder", "How It Works")
CODE = "Code Snippet"  # one section per solution: `## Code Snippet (Brute Force)`, ...
BRUTE, OPTIMIZED = f"{CODE} (Brute Force)", f"{CODE} (Optimized)"
AFTER_CODE = ("Code, line by line", "Dry Run", "Bugs to Watch", "Test Cases", "Clarifying Questions",
              "Follow-ups & Variations", "Related")
SECTIONS = (*BEFORE_CODE, CODE, *AFTER_CODE)
HEADING_RE = re.compile(r"^## (.+?)[ \t]*$", re.M)
FENCE_RE = re.compile(r"^```.*?^```", re.M | re.S)
PYTHON_RE = re.compile(r"^```python$", re.M)


def rank(heading):
    """The place of a section in a note, or None for a section that notes do not have."""
    name = CODE if heading.startswith(CODE) else heading
    return SECTIONS.index(name) if name in SECTIONS else None


def order_errors(text):
    """Messages for the first section that notes do not have, or that is out of place."""
    headings = HEADING_RE.findall(FENCE_RE.sub("", text))
    unknown = [h for h in headings if rank(h) is None]
    if unknown:
        return [f"'## {unknown[0]}' is not a section of a note (sections: tools/notebook/order.py)"]
    for before, after in zip(headings, headings[1:]):
        if SECTIONS.index(CODE) == rank(before) == rank(after):
            continue
        if (rank(before) or 0) >= (rank(after) or 0):
            return [f"'## {after}' must come before '## {before}' (order: tools/notebook/order.py)"]
    return code_errors(text)


def code_errors(text):
    """The brute force comes first, and the Python that the note explains is the optimized solution: the last block."""
    snippets = [part for part in re.split(r"^(?=## )", text, flags=re.M) if part.startswith(f"## {CODE}")]
    if not snippets:
        return []
    names = [part.split("\n", 1)[0][3:].strip() for part in snippets]
    python = [name for name, part in zip(names, snippets) for _ in PYTHON_RE.findall(part)]
    if names[0] != BRUTE:
        return [f"the first solution must be '## {BRUTE}', not '## {names[0]}'"]
    if python[-1:] != [OPTIMIZED]:
        return [f"the last python block must be the one under '## {OPTIMIZED}': the note explains that one"]
    if names[-1] != OPTIMIZED:
        return [f"no solution may follow '## {OPTIMIZED}', but '## {names[-1]}' does: notes are in Python only"]
    return []
