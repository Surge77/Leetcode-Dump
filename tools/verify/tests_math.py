"""Checks for the notes in Math/ added with tools/new_note.py."""
import math
import random

from harness import case
from tests_b10 import timed_call


@case(60)
def _(h):
    brute, opt = h.lc_pair(60, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    assert o.getPermutation(3, 3) == "213"
    assert o.getPermutation(4, 9) == "2314"
    assert o.getPermutation(3, 1) == "123"
    for n in range(1, 7):  # every rank of every small n
        for k in range(1, math.factorial(n) + 1):
            assert b.getPermutation(n, k) == o.getPermutation(n, k), (n, k)
    rng = random.Random(60)
    for _ in range(150):
        n = rng.randint(7, 9)
        k = rng.randint(1, math.factorial(n))
        assert b.getPermutation(n, k) == o.getPermutation(n, k), (n, k)
    assert o.getPermutation(9, 362_880) == "987654321" and o.getPermutation(9, 1) == "123456789"
    timed_call(lambda: [o.getPermutation(9, k) for k in range(1, 362_881, 181)], 2)
