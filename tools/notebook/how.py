"""The `## How It Works` section: every solution in words before the code, from the simple one to the best one.

A note with only a brute force and an optimized solution explains the optimized one. A note with solutions in between
explains these first, each in a paragraph that opens with its name in bold, and then the optimized one, which opens
with `**Optimized solution.**`. More paragraphs may follow each of them.
"""
import re

TITLE = "How It Works"
OPTIMIZED = "**Optimized solution.**"
MIN_WORDS = 25  # one paragraph walks through a whole solution, so it cannot be shorter
OPENING = 60  # the name stands at the beginning of the paragraph, after "The" or "A"


def opening_of(paragraph):
    """The bold name a paragraph opens with, in lower case, or "" if it opens with none."""
    match = re.search(r"\*\*(.+?)\*\*", paragraph[:OPENING])
    return match.group(1).rstrip(".").lower() if match else ""


def issues(how, middle):
    """What is wrong with the section of a note whose solutions in between have these names, in the order of the code."""
    paragraphs = how.split("\n\n")
    if not middle:
        return [] if len(paragraphs[0].split()) >= MIN_WORDS else [
            f"## {TITLE} must walk through the whole solution in words"]
    wanted = [name.lower() for name in middle] + [OPTIMIZED.strip("*.").lower()]
    found = [(opening_of(p), p) for p in paragraphs if opening_of(p) in wanted]
    out = [f"## {TITLE} has no paragraph that opens with **{name}**"
           for name in wanted if name not in [opening for opening, _ in found]]
    out += [f"## {TITLE}: the paragraph of **{name}** must walk through the whole solution"
            for name, paragraph in found if len(paragraph.split()) < MIN_WORDS]
    if not out and ([name for name, _ in found] != wanted or opening_of(paragraphs[0]) != wanted[0]):
        out.append(f"## {TITLE} must explain the solutions in the order of the code: {', '.join(wanted)}")
    return out
