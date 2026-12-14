"""What a review writes into a note: its status line and a dated line in '## My Attempts'.

Used by review.py (log, check --log) and the LeetCode sync; tools/review.py re-exports these names.
"""
import re

STATUS_LINE_RE = re.compile(r"^(\*\*Status:\*\* ).*$", re.M)
ATTEMPTS_RE = re.compile(r"(^## My Attempts\n)(.*?)(?=^## |\Z)", re.M | re.S)


def set_status(path, status):
    """Rewrite the note's status line to `status` ("Solved" or "Needs review")."""
    text = path.read_text(encoding="utf-8")
    new = STATUS_LINE_RE.sub(lambda m: m.group(1) + status, text, count=1)
    if new != text:
        path.write_text(new, encoding="utf-8", newline="\n")
    return new != text


def add_attempt(path, line):
    """Append one line to the note's '## My Attempts' section (dropping the italic placeholder)."""
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    match = ATTEMPTS_RE.search(text)
    if not match:
        return False
    kept = [ln for ln in match.group(2).strip("\n").split("\n") if ln.strip() and not ln.startswith("*One line per attempt")]
    body = "\n".join(kept + [f"- {line}"]) + "\n"
    rest = text[match.end():]
    new = text[:match.start(2)] + "\n" + body + ("\n" + rest if rest else "")
    path.write_text(new, encoding="utf-8", newline="\n")
    return True


def attempt_line(today, grade, mins=None, why=None, note=None):
    parts = [today.isoformat()] + ([f"{mins} min"] if mins is not None else []) + [grade]
    detail = ": ".join(p for p in (why, note) if p)
    return " · ".join(parts + ([detail] if detail else []))
