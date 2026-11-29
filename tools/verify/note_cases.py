"""Read the machine-checkable bullets of a note's '## 🔹 Test Cases' section.

A bullet is checkable when it has the form

    * <words> `arg1`, `name = arg2` <words> → `expected` <words>

* one backticked literal per parameter of the method, each a JSON/LeetCode literal (numbers, "strings",
  [lists], true/false/null); `name = value` binds by parameter name, the rest fill the others in order;
* the expected value is backticked, or a bare literal right after the arrow; "→ 6 permutations" (a bare
  number followed by a plural noun) checks the length of a list result;
* "→ 1 or 5", "→ 4 + 3 = 7" and any bullet whose literals do not fit the parameter types are skipped.

Other bullets (prose, "10^4 nodes", design-call sequences) are documentation, not checks.
"""
import json
import re
from dataclasses import dataclass

SECTION_RE = re.compile(r"^## 🔹 Test Cases\n(.*?)(?=^## |\Z)", re.M | re.S)
TICK_RE = re.compile(r"`([^`]+)`")
NAME_RE = re.compile(r"^([A-Za-z_]\w*)\s*=\s*(.+)$", re.S)
BARE_RE = re.compile(r'^(-?\d+(?:\.\d+)?|true|false|null|"[^"]*")')
AMBIGUOUS_RE = re.compile(r"^\s*(or\b|[-+*/×=^]|\.\d)")
COUNT_RE = re.compile(r"^\s+[a-z]+s\b")  # "6 permutations", "352 boards"
ARROW = "→"


@dataclass
class NoteCase:
    bullet: str
    named: dict
    positional: list
    expected: object
    count: bool  # expected is the length of a list result


def literal(text):
    """(name or None, JSON value) of a backticked literal; ValueError if it is not one."""
    text = text.strip()
    match = NAME_RE.match(text)
    if match and not text.startswith(("[", '"')):
        return match.group(1), json.loads(match.group(2))
    return None, json.loads(text)


def expected(rhs):
    """(value, is_count) for the text after the arrow; ValueError if it is not a single literal."""
    rhs = rhs.strip()
    if rhs.startswith("`"):
        match = TICK_RE.match(rhs)
        if not match:
            raise ValueError("unclosed backtick")
        rest = rhs[match.end():]
        if AMBIGUOUS_RE.match(rest):
            raise ValueError("alternatives or arithmetic")
        name, value = literal(match.group(1))
        if name:
            raise ValueError("assignment, not a value")
        return value, False
    match = BARE_RE.match(rhs)
    if not match:
        raise ValueError("no literal after the arrow")
    rest = rhs[match.end():]
    if AMBIGUOUS_RE.match(rest) or re.match(r"[\w^]", rest):
        raise ValueError("alternatives, arithmetic or a longer token")
    value = json.loads(match.group(1))
    return value, isinstance(value, int) and bool(COUNT_RE.match(rest))


def bullets(text):
    match = SECTION_RE.search(text.replace("\r\n", "\n"))
    if not match:
        return []
    return [line[2:].strip() for line in match.group(1).splitlines() if line.startswith("* ")]


def parse(bullet, arity):
    """NoteCase for a checkable bullet, else None."""
    if bullet.count(ARROW) != 1:
        return None
    lhs, rhs = bullet.split(ARROW)
    ticks = TICK_RE.findall(lhs)
    if len(ticks) != arity:
        return None
    try:
        values = [literal(t) for t in ticks]
        want, count = expected(rhs)
    except ValueError:
        return None
    named = {n: v for n, v in values if n}
    if len(named) != sum(1 for n, _ in values if n):
        return None
    return NoteCase(bullet, named, [v for n, v in values if not n], want, count)


def cases(text, arity):
    return [c for c in (parse(b, arity) for b in bullets(text)) if c]


def bind(case, names):
    """Arguments in parameter order, or None if the names do not fit the method's parameters."""
    if set(case.named) - set(names):
        return None
    rest = iter(case.positional)
    return [case.named[n] if n in case.named else next(rest) for n in names]


def fits(value, kind):
    """Does a JSON value have the shape of a LeetCode parameter type?"""
    if kind in ("TreeNode", "ListNode") or kind.endswith("[]") or kind.startswith("list"):
        return isinstance(value, list)
    if kind in ("integer", "long", "double", "float"):
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if kind in ("string", "character"):
        return isinstance(value, str)
    if kind == "boolean":
        return isinstance(value, bool)
    return True
