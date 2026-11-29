"""Max-constraint timing runs, part 5.1: one input at the upper constraints per note.

The optimized solution must finish inside the limit; VERIFY_TIMING=1 and `review.py check` enforce it.
"""
import random

from harness import case, lc
from tests_b10 import timed_call

R = random.Random(501)


@case("421-max")
def _(h):
    # 2*10^5 numbers in complementary pairs whose low 13 bits are all 0: every prefix level holds ~n
    # distinct prefixes, and the 13 low bits are checks that fail, so each one scans its whole set.
    mask = (1 << 18) - 1
    highs = R.sample(range(1 << 17), 10**5)
    nums = [hi << 13 for hi in highs] + [(hi ^ mask) << 13 for hi in highs]
    R.shuffle(nums)
    S = lc(421)["Solution"]()
    got = []
    timed_call(lambda: got.append(S.findMaximumXOR(nums)), 3)
    assert got == [mask << 13], got


@case("2407-max")
def _(h):
    # strictly increasing 1..10^5 with k = 10^5: every query spans [1, x), every update climbs to the root
    n = 10**5
    nums = list(range(1, n + 1))
    S = lc(2407)["Solution"]()
    got = []
    timed_call(lambda: got.append(S.lengthOfLIS(nums, n)), 2)
    assert got == [n], got


def trie_ops(calls, max_len):
    """Mixed insert / search / startsWith calls; half the inserted words extend a prefix of an earlier one."""
    letters = "abcdefghijklmnopqrstuvwxyz"
    ops, words, seen = [], [], set()
    for _ in range(calls):
        if not words or R.random() < 1 / 3:
            w = "".join(R.choices(letters, k=R.randint(1, max_len)))
            if words and R.random() < 0.5:
                base = R.choice(words)
                w = (base[:R.randint(0, len(base))] + w)[:max_len]
            words.append(w)
            seen.add(w)
            ops.append(("insert", w, None))
            continue
        base = R.choice(words)
        q = base[:R.randint(1, len(base))]
        if R.random() < 0.3:  # a miss: change the last letter
            q = q[:-1] + letters[(letters.index(q[-1]) + 1) % 26]
            ops.append(("startsWith", q, None))
        elif R.random() < 0.5:
            ops.append(("search", q, q in seen))
        else:
            ops.append(("startsWith", q, True))
    return ops


@case("208-max")
def _(h):
    ops = trie_ops(3 * 10**4, 2000)  # 3*10^4 calls, words up to 2000 letters (~2.4*10^7 letters in all)
    Trie = lc(208)["Trie"]
    got = []

    def run():
        trie = Trie()
        got.extend(getattr(trie, op)(w) for op, w, _ in ops)

    timed_call(run, 2)
    assert len(got) == len(ops)
    assert all(want is None or g == want for g, (_, _, want) in zip(got, ops))
