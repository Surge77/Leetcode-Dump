"""A solution between the brute force and the optimized one must give the same answers.

A note may show a middle step with code of its own, such as `## Code Snippet (Memoization)`. For each one, the note's
random check runs again with the middle solution in the place of the optimized one: `N-brute` compares it with the
brute force on small inputs, and a note without that check has its comparison in `N`. LeetCode's official examples
run on it as well. The largest input has no time limit here, and TOO_LARGE lists the solutions that cannot run on it.
One note: `python tools/verify/verify.py 300-middle`.
"""
import random
import sys

import harness
from harness import CASES, NO_MAX_RUN, REPO, SHOWN, case, ns_from
from tests_official import DATA, SPECIAL, run_design, run_function

sys.path.insert(0, str(REPO / "tools"))

import walkthrough  # noqa: E402

R = random.Random(2026_12_24)
# Quadratic solutions, and a recursion that would be 10^5 calls deep (DP07). The notes say so.
TOO_LARGE = {"1696", "2338", "DP07", "DP42", "DP46", "GFG01", "GFG08"}
# Recursive tree and grid solutions: as deep as the largest input, and the notes say so. The calls are plain Python
# functions, so a high limit is safe here (no `lru_cache` and no generator between two of them).
DEEP = {"110", "112", "114", "124", "130", "200", "236", "297", "417", "450", "530", "543", "701", "834", "98", "1020",
        "1192", "1372", "1448", "309", "322", "714", "1235"}
DEEP_LIMIT = 400_000
KNOWN_TO_THEIR_CHECK = {"912"}  # the note's own check already runs the middle solution


def stones():
    """A river for 403: random gaps, so the frog gets across in some and not in others."""
    out = [0]
    for _ in range(R.randint(1, 11)):
        out.append(out[-1] + R.randint(1, 4))
    return (out,)


def numbers_and_target():
    return [R.randint(0, 12) for _ in range(R.randint(1, 9))], R.randint(0, 40)


# Random small inputs for notes whose own check cannot run on a middle solution: it uses large inputs without
# `timed_call` (375, 403) or a second function of the optimized block (DP14).
SMALL_INPUTS = {
    "375": ("getMoneyAmount", lambda: (R.randint(1, 13),), 20),
    "403": ("canCross", stones, 300),
    "DP14": ("isSubsetSum", numbers_and_target, 300),
}


def middles(text):
    """{name: code} of the solutions that are neither the first nor the last of the note."""
    blocks = walkthrough.python_blocks(text)
    return {name: code for name, code in walkthrough.named_blocks(text).items() if code not in (blocks[0], blocks[-1])}


def compare(key, brute, code):
    method, make_input, rounds = SMALL_INPUTS[key]
    first, second = (getattr(ns_from(block)["Solution"](), method) for block in (brute, code))
    for _ in range(rounds):
        args = make_input()
        assert first(*args) == second(*args), args


def rerun(key, path, brute, code):
    """The note's own check, with this solution in the place of the optimized one."""
    own = f"{key}-brute" if f"{key}-brute" in CASES else int(key) if key.isdigit() else key
    limit = sys.getrecursionlimit()
    SHOWN[path] = [brute, code]
    try:
        sys.setrecursionlimit(DEEP_LIMIT if key in DEEP else limit)
        CASES[own](harness)
    finally:
        sys.setrecursionlimit(limit)
        del SHOWN[path]


def make(key, path, solutions, brute):
    @case(f"{key}-middle")
    def _(h):
        for name, code in solutions.items():
            try:
                if key in DATA and key not in SPECIAL:
                    run = run_design if DATA[key]["kind"] == "design" else run_function
                    run(key, DATA[key], ns_from(code))
                if key in SMALL_INPUTS:
                    compare(key, brute, code)
                else:
                    rerun(key, path, brute, code)
            except Exception as error:
                raise AssertionError(f"{key}: {name}") from error


for _path in walkthrough.all_paths():
    _key, _text = walkthrough.key_of(_path), _path.read_text(encoding="utf-8")
    _found = middles(_text)
    if _found and _key not in KNOWN_TO_THEIR_CHECK:
        if _key in TOO_LARGE:
            NO_MAX_RUN.add(_path)
        make(_key, _path, _found, walkthrough.python_blocks(_text)[0])
