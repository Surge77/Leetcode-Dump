"""How a SQL note explains its query: in words before the code, then clause by clause after it.

`## How It Works` walks through the whole query in plain words. `## Query, clause by clause` is a table of the first
query in the note, one row per clause, in the order the database runs them:

    | Clause | What it does |
    |---|---|
    | `FROM Person p` | Start with every person ... |

A row quotes a part of the query, and `…` stands for a part that another row explains: `FROM ( … ) t`. Brackets,
commas and semicolons may be left out of a quote. The quotes together must cover every word of the query, so the table
cannot drift from the code it explains.
"""
import re

HOW = "How It Works"
TITLE = "Query, clause by clause"
HEAD = "| Clause | What it does |\n|---|---|"
HOW_WORDS = 25  # as in tools/walkthrough.py
WHY_WORDS = 3
GAP = "…"
TOKEN_RE = re.compile(r"'[^']*'|\[?[\w.@$]+\]?|<>|[<>!]=|\S")
QUOTE_RE = re.compile(r"(`+)(.+?)\1(?!`)")
ROW_RE = re.compile(r"^\| ((?:`+.+?`+ ?)+)\| (.+) \|$")


def tokens(sql):
    return [t for t in TOKEN_RE.findall(sql) if t not in "(),;"]


def rows(section):
    """[([quote, ...], explanation)] of the section's table."""
    found = [ROW_RE.match(line) for line in section.splitlines()]
    return [([q.strip() for _, q in QUOTE_RE.findall(m.group(1))], m.group(2)) for m in found if m]


def find(part, words, free, start):
    """Where `part` (a list of tokens) next appears in the words that no row has explained yet, or -1."""
    size = len(part)
    return next((i for i in range(start, len(words) - size + 1)
                 if words[i:i + size] == part and all(free[i:i + size])), -1)


def unexplained(query, quotes):
    """(quotes that are not in the query, the words of the query that no quote covers)."""
    words = tokens(query)
    free, unknown = [True] * len(words), []
    for quote in quotes:
        end = 0
        for part in filter(None, map(tokens, quote.split(GAP))):
            at = find(part, words, free, end)
            if at == -1:
                unknown.append(quote)
                break
            end = at + len(part)
            free[at:end] = [False] * len(part)
    return unknown, [w for w, left in zip(words, free) if left]


def issues(found, query):
    """Everything wrong with the explanation in a note's sections (`found`: {heading: text}) of its first query."""
    out = []
    if len(found.get(HOW, "").strip().split("\n\n")[0].split()) < HOW_WORDS:
        out.append(f"## {HOW} must walk through the whole query in words")
    table = rows(found.get(TITLE, ""))
    if not table:
        return out + [f"## {TITLE} needs a table that starts '{HEAD.splitlines()[0]}'"]
    unknown, left = unexplained(query, [quote for quotes, _ in table for quote in quotes])
    out += [f"## {TITLE}: `{quote}` is not in the query, or another row explains it" for quote in unknown]
    if left and not unknown:
        out.append(f"## {TITLE}: no row explains `{' '.join(left)}`")
    out += [f"## {TITLE}: the explanation of `{quotes[0]}` is too short"
            for quotes, why in table if len(why.split()) < WHY_WORDS]
    return out
