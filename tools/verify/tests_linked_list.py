"""Checks for the notes in Linked_List/ added with tools/new_note.py."""
import random

from harness import build_list, case, list_to_py
from tests_b10 import timed_call

R = random.Random(445)


def random_digits(rng, length):
    """Digits of a number with no leading zero (the number 0 is [0])."""
    if length == 1:
        return [rng.randint(0, 9)]
    return [rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(length - 1)]


def digits_of(number):
    return [int(ch) for ch in str(number)]


def value_of(digits):
    return int("".join(map(str, digits)))


@case(445)
def _(h):
    brute, opt = h.lc_pair(445, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    for sol in (b, o):
        assert list_to_py(sol.addTwoNumbers(build_list([7, 2, 4, 3]), build_list([5, 6, 4]))) == [7, 8, 0, 7]
        assert list_to_py(sol.addTwoNumbers(build_list([2, 4, 3]), build_list([5, 6, 4]))) == [8, 0, 7]
        assert list_to_py(sol.addTwoNumbers(build_list([0]), build_list([0]))) == [0]
        assert list_to_py(sol.addTwoNumbers(build_list([9, 9, 9]), build_list([1]))) == [1, 0, 0, 0]
        assert list_to_py(sol.addTwoNumbers(build_list([1]), build_list([9, 9]))) == [1, 0, 0]
    for _ in range(500):
        x, y = random_digits(R, R.randint(1, 12)), random_digits(R, R.randint(1, 12))
        expected = digits_of(value_of(x) + value_of(y))
        for sol in (b, o):
            l1, l2 = build_list(x), build_list(y)
            assert list_to_py(sol.addTwoNumbers(l1, l2)) == expected, (x, y)
            assert list_to_py(l1) == x and list_to_py(l2) == y  # the inputs are left intact
    nines = build_list([9] * 100)
    one = build_list([1])
    got = []
    timed_call(lambda: got.append(o.addTwoNumbers(nines, one)), 1)
    assert list_to_py(got[0]) == [1] + [0] * 100
    x, y = random_digits(R, 100), random_digits(R, 100)
    assert list_to_py(o.addTwoNumbers(build_list(x), build_list(y))) == digits_of(value_of(x) + value_of(y))
