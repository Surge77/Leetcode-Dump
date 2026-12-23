"""The order of a DSA note's sections: the problem, how to spot it, the approach, then the code and its explanation,
then everything that supports them. LeetcodeTemplates/ActiveTemplate.md shows it; the linter (model.py) enforces it.
"""
import re

BEFORE_CODE = ("Problem Statement", "Recognition Signal", "Approach Ladder", "Why It Works")
CODE = "Code Snippet"  # one section per solution: `## Code Snippet (Brute Force)`, ...
AFTER_CODE = ("Code, line by line", "Dry Run", "Bugs to Watch", "Test Cases", "Clarifying Questions",
              "Follow-ups & Variations")
# Any other section goes here, before the links that end a note.
LAST = ("Related", "More Related Problems")
HEADING_RE = re.compile(r"^## (.+?)[ \t]*$", re.M)
FENCE_RE = re.compile(r"^```.*?^```", re.M | re.S)


def rank(heading):
    if heading in BEFORE_CODE:
        return BEFORE_CODE.index(heading)
    if heading.startswith(CODE):
        return len(BEFORE_CODE)
    if heading in AFTER_CODE:
        return len(BEFORE_CODE) + 1 + AFTER_CODE.index(heading)
    other = len(BEFORE_CODE) + 1 + len(AFTER_CODE)
    return other + 1 + LAST.index(heading) if heading in LAST else other


def order_errors(text):
    """A message for the first section that is out of place, if any."""
    headings = HEADING_RE.findall(FENCE_RE.sub("", text))
    for before, after in zip(headings, headings[1:]):
        if rank(before) > rank(after):
            return [f"'## {after}' must come before '## {before}' (order: tools/notebook/order.py)"]
    return []
