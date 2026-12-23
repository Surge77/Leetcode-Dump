"""Checks for the notes in Stack/ added with tools/new_note.py."""
import random

from harness import case
from tests_b10 import timed_call

R = random.Random(946)


def random_valid_pops(rng, pushed):
    """A pop order produced by a random interleaving of pushes and pops on a stack."""
    stack, out, i = [], [], 0
    while len(out) < len(pushed):
        if i < len(pushed) and (not stack or rng.random() < 0.5):
            stack.append(pushed[i])
            i += 1
        else:
            out.append(stack.pop())
    return out


def stack_realizable(pushed, popped):
    """Independent oracle: the pop order, written as push positions, must not contain a 3-1-2 pattern."""
    at = {v: i for i, v in enumerate(pushed)}
    q = [at[v] for v in popped]
    n = len(q)
    return not any(q[j] < q[k] < q[i] for i in range(n) for j in range(i + 1, n) for k in range(j + 1, n))


@case(946)
def _(h):
    brute, opt = h.lc_pair(946, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    for sol in (b, o):
        assert sol.validateStackSequences([1, 2, 3, 4, 5], [4, 5, 3, 2, 1]) is True
        assert sol.validateStackSequences([1, 2, 3, 4, 5], [4, 3, 5, 1, 2]) is False
        assert sol.validateStackSequences([1], [1]) is True
        assert sol.validateStackSequences([1, 2, 3], [3, 1, 2]) is False
        assert sol.validateStackSequences([1, 0], [1, 0]) is True
        assert sol.validateStackSequences([0, 2, 1], [0, 1, 2]) is True
    for _ in range(600):
        n = R.randint(1, 8)
        pushed = R.sample(range(0, 20), n)
        if R.random() < 0.5:
            popped = random_valid_pops(R, pushed)
        else:
            popped = R.sample(pushed, n)
        expected = stack_realizable(pushed, popped)
        assert b.validateStackSequences(list(pushed), list(popped)) is expected, (pushed, popped)
        assert o.validateStackSequences(list(pushed), list(popped)) is expected, (pushed, popped)
    n = 1_000
    pushed = R.sample(range(0, 1_001), n)
    good = random_valid_pops(R, pushed)
    bad = [pushed[2], pushed[0], pushed[1]] + pushed[3:]  # starts with a 3-1-2 pattern, so no stack can produce it
    results = []
    timed_call(lambda: results.append(o.validateStackSequences(pushed, good)), 1)
    assert results == [True]
    assert o.validateStackSequences(pushed, list(reversed(pushed))) is True
    assert o.validateStackSequences(pushed, pushed) is True
    assert o.validateStackSequences(pushed, bad) is False
