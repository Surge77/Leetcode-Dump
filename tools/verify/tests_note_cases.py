"""The 'Test Cases' bullets written in each note must be true of the note's own solution.

The notes' prose is partly AI-written; this turns every bullet of the form `args` → `expected` into a
check (see note_cases.py for the exact form), so a wrong expected output fails CI instead of being
memorised. Bullets in other forms are documentation and are not checked.
"""
import inspect

import note_cases
from harness import case, find_node, lc, lc_path
from tests_official import ANY_ANSWER, DATA, NODE_ARGS, SPECIAL, accept, convert_args, plain


def checkable(num, entry):
    return entry["kind"] == "function" and num not in SPECIAL


def fit(case_, entry, num, names):
    args = note_cases.bind(case_, names)
    if args is None:
        return None
    node_args = NODE_ARGS.get(num, ())
    if all(i in node_args or note_cases.fits(a, k) for i, (a, k) in enumerate(zip(args, entry["params"]))):
        return args
    return None


def result_of(entry, num, ns, args, want):
    """The method's answer as a JSON-comparable value (like tests_official.run_function)."""
    call = convert_args(args, entry["params"])
    for i in NODE_ARGS.get(num, ()):
        call[i] = find_node(call[0], call[i])
    result = getattr(ns["Solution"](), entry["method"])(*call)
    if entry["return"] == "TreeNode" and isinstance(want, int):  # the bullet shows the node's value
        return result.val if result is not None else None
    if entry["return"] == "void":
        return plain(call[0], entry["params"][0])
    return plain(result, entry["return"])


def check(num, entry, case_, ns, names):
    """None if the bullet holds (or is not checkable), else an error message."""
    args = fit(case_, entry, num, names)
    if args is None:
        return None
    want = case_.expected
    got = result_of(entry, num, ns, args, None if case_.count else want)
    if case_.count:
        if not isinstance(got, list):
            return None
        got = len(got)
    if accept(num, entry, got, want) is False and num not in ANY_ANSWER:
        return f"{num} note Test Cases: '{case_.bullet}': expected {want}, got {got}"
    return None


def names_of(ns, entry):
    method = getattr(ns["Solution"], entry["method"])
    return [p for p in inspect.signature(method).parameters if p != "self"]


def note_bullets(num, entry):
    text = lc_path(int(num)).read_text(encoding="utf-8")
    return note_cases.cases(text, len(entry["params"]))


def make(num, entry):
    @case(f"{num}-notes")
    def _(_h):
        ns = lc(int(num))
        names = names_of(ns, entry)
        errors = [e for e in (check(num, entry, c, ns, names) for c in note_bullets(num, entry)) if e]
        assert not errors, "\n".join(errors)


for _num, _entry in DATA.items():
    if checkable(_num, _entry):
        make(_num, _entry)
