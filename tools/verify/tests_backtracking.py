"""Checks for the notes in Backtracking/ added with tools/new_note.py."""
import random

from harness import case
from tests_b10 import timed_call

R = random.Random(140)


def is_sentence(sentence, s, words):
    parts = sentence.split(" ")
    return "".join(parts) == s and all(p in words for p in parts)


@case(140)
def _(h):
    brute, opt = h.lc_pair(140, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    cases = [
        ("catsanddog", ["cat", "cats", "and", "sand", "dog"], ["cats and dog", "cat sand dog"]),
        ("pineapplepenapple", ["apple", "pen", "applepen", "pine", "pineapple"],
         ["pine apple pen apple", "pineapple pen apple", "pine applepen apple"]),
        ("catsandog", ["cats", "dog", "sand", "and", "cat"], []),
        ("a", ["a"], ["a"]),
        ("aaa", ["a", "aa"], ["a a a", "a aa", "aa a"]),
    ]
    for sol in (b, o):
        for s, words, expected in cases:
            assert sorted(sol.wordBreak(s, list(words))) == sorted(expected), (s, words)
    for _ in range(500):
        s = "".join(R.choice("ab") for _ in range(R.randint(1, 10)))
        words = list({"".join(R.choice("ab") for _ in range(R.randint(1, 4))) for _ in range(R.randint(1, 8))})
        got_b, got_o = b.wordBreak(s, list(words)), o.wordBreak(s, list(words))
        assert sorted(got_b) == sorted(got_o), (s, words)
        assert len(set(got_o)) == len(got_o)
        assert all(is_sentence(x, s, set(words)) for x in got_o), (s, words)
    ladder = ["a" * k for k in range(1, 11)]
    got = []
    timed_call(lambda: got.append(o.wordBreak("a" * 19 + "b", list(ladder))), 1)  # 2^18 dead-end paths for plain backtracking
    assert got == [[]]
    got = []
    timed_call(lambda: got.append(o.wordBreak("a" * 16, list(ladder))), 3)  # 32,000 sentences
    assert sorted(got[0]) == sorted(b.wordBreak("a" * 16, list(ladder)))
    assert len(got[0]) == len(set(got[0])) > 30_000
    many = [R.choice("abc") for _ in range(20)]
    dictionary = list({"".join(R.choice("abc") for _ in range(R.randint(1, 3))) for _ in range(40)})
    timed_call(lambda: o.wordBreak("".join(many), dictionary), 3)


def is_valid(t):
    balance = 0
    for ch in t:
        if ch == "(":
            balance += 1
        elif ch == ")":
            balance -= 1
            if balance < 0:
                return False
    return balance == 0


def subset_reference(s):
    """Every string left after deleting some parentheses, keeping the valid ones with the fewest deletions."""
    spots = [i for i, ch in enumerate(s) if ch in "()"]
    best, found = len(spots) + 1, set()
    for mask in range(1 << len(spots)):
        gone = {spots[j] for j in range(len(spots)) if mask >> j & 1}
        if len(gone) > best:
            continue
        t = "".join(ch for i, ch in enumerate(s) if i not in gone)
        if is_valid(t):
            if len(gone) < best:
                best, found = len(gone), set()
            found.add(t)
    return sorted(found)


@case(301)
def _(h):
    brute, opt = h.lc_pair(301, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    for sol in (b, o):
        assert sorted(sol.removeInvalidParentheses("()())()")) == ["(())()", "()()()"]
        assert sorted(sol.removeInvalidParentheses("(a)())()")) == ["(a())()", "(a)()()"]
        assert sol.removeInvalidParentheses(")(") == [""]
        assert sol.removeInvalidParentheses("abc") == ["abc"]
        assert sol.removeInvalidParentheses("()") == ["()"]
    for _ in range(600):
        s = "".join(R.choice("(()))a") for _ in range(R.randint(1, 11)))
        expected = subset_reference(s)
        got_o = o.removeInvalidParentheses(s)
        assert len(set(got_o)) == len(got_o), (s, got_o)  # no duplicates, no set needed
        assert sorted(got_o) == expected == sorted(b.removeInvalidParentheses(s)), s
    for _ in range(60):  # longer strings: brute force BFS against the DFS
        s = "".join(R.choice("(()))a") for _ in range(R.randint(12, 16)))
        assert sorted(o.removeInvalidParentheses(s)) == sorted(b.removeInvalidParentheses(s)), s
    worst = ["(" * 10 + ")" * 5 + "(" * 5, ")" * 10 + "(" * 10, "()" * 10 + "))((" + "ab", ")(" * 10 + "abcde",
             "(((((()))))(((((" + ")))))" + "abcd"]
    for _ in range(40):
        worst.append("".join(R.choice("()") for _ in range(20)) + "abcde")

    def run_all():
        for s in worst:
            out = o.removeInvalidParentheses(s)
            assert out and all(is_valid(t) for t in out) and len(set(out)) == len(out), s
            assert len({len(t) for t in out}) == 1  # every answer removes the same (minimum) number

    timed_call(run_all, 5)
