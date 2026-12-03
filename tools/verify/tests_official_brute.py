"""Every brute force in a note must also reproduce LeetCode's official examples.

tests_official.py runs each note's optimized solution (its last python block) on the official examples. The
brute force before it is what you write first in an exam for partial marks, and many @case checks compare the
optimized solution with an oracle of their own instead, so this file runs every earlier block that answers the
same problem on the same examples. One note: `python tools/verify/verify.py 322-official-brute`.
(The `N-brute` keys in tests_bf*.py are different checks: brute force against optimized on random inputs.)
"""
import json

from harness import blocks_of, case, lc_path, ns_from
from tests_official import DATA, SPECIAL, run_design, run_function

# Brute forces that cannot finish some of LeetCode's examples by design (exponential time, or recursion deeper
# than the interpreter allows): only the examples listed here (0-based) run for them.
SMALL_EXAMPLES_ONLY = {"552": (0, 1), "730": (0,), "902": (0, 2), "935": (0, 1), "1155": (0, 1), "1411": (0,), "1735": (1,),
                       "1922": (0, 1)}


def answers(ns, entry):
    """True when a block defines the problem's entry point, not just a helper class."""
    if entry["kind"] == "design":
        return json.loads(entry["cases"][0]["input"][0])[0] in ns
    return "Solution" in ns and hasattr(ns["Solution"], entry["method"])


def brute_forces(num, entry):
    return [ns for ns in map(ns_from, blocks_of(lc_path(int(num)))[:-1]) if answers(ns, entry)]


def make(num, entry):
    if num in SMALL_EXAMPLES_ONLY:
        entry = dict(entry, cases=[entry["cases"][i] for i in SMALL_EXAMPLES_ONLY[num]])

    @case(f"{num}-official-brute")
    def _(h):
        found = brute_forces(num, entry)
        assert found, f"{num}: no python block before the optimized one defines the solution"
        for ns in found:
            (run_design if entry["kind"] == "design" else run_function)(num, entry, ns)


for _num, _entry in DATA.items():
    if _num not in SPECIAL and len(blocks_of(lc_path(int(_num)))) > 1:
        make(_num, _entry)
