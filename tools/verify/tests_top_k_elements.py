"""Checks for the notes in Top_K_Elements/ added with tools/new_note.py."""
import random

from harness import case
from tests_b10 import timed_call


@case(767)
def _(h):
    brute, opt = h.lc_pair(767, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()

    def valid(s, out):  # same letters, no two equal neighbours
        return sorted(out) == sorted(s) and all(x != y for x, y in zip(out, out[1:]))

    assert o.reorganizeString("aab") == "aba"
    assert o.reorganizeString("aaab") == ""
    rng = random.Random(767)
    tally = {"possible": 0, "impossible": 0}
    for _ in range(500):
        s = "".join(rng.choice("aaabbc") for _ in range(rng.randint(1, 9)))
        want, got = b.reorganizeString(s), o.reorganizeString(s)
        assert (want == "") == (got == ""), (s, want, got)  # empty exactly when impossible
        if want:
            assert valid(s, want) and valid(s, got), (s, want, got)
            tally["possible"] += 1
        else:
            tally["impossible"] += 1
    assert min(tally.values()) > 50, tally
    tight = list("a" * 250 + "b" * 250)  # exactly (n + 1) // 2 copies of a letter
    rng.shuffle(tight)
    tight = "".join(tight)
    assert valid(tight, o.reorganizeString(tight))
    assert o.reorganizeString("a" * 251 + "b" * 249) == ""
    spread = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(500))
    assert valid(spread, o.reorganizeString(spread))
    timed_call(lambda: o.reorganizeString(tight), 1)
