"""Interview_Prep: every SQL result block matches SQLite's output; every OOP example runs.

SQL: the schema is the first `sql` block of Interview_Prep/SQL/README.md; every `sql` block in a topic page
(SQL/NN_*.md) is a query that must be followed by a **Result** Markdown table (header row, `| --- |` row, one
row per result row; NULL for SQL NULL, `\\|` for a pipe in a value). OOP: every `python` block in
Interview_Prep/OOP/NN_*.md runs and asserts its own claims."""
import re
import sqlite3

from harness import REPO, blocks_of, case

PREP = REPO / "Interview_Prep"
SQL_RE = re.compile(r"```sql\n(.*?)```\s*(?:\*\*Result\*\*\n\n((?:\|[^\n]*\n?)+))?", re.S)
PIPE_RE = re.compile(r"(?<!\\)\|")


def table_rows(table):
    """A Markdown table as rows of cell strings, without its `| --- |` row."""
    rows = [[c.strip().replace("\\|", "|") for c in PIPE_RE.split(line.strip()[1:-1])]
            for line in table.strip().split("\n")]
    return [rows[0]] + rows[2:]


def fmt(value):
    if value is None:
        return "NULL"
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def run_sql(schema, query):
    con = sqlite3.connect(":memory:")
    con.executescript(schema)
    statements = [s.strip() for s in query.split(";") if s.strip()]
    for statement in statements[:-1]:
        con.execute(statement)
    cur = con.execute(statements[-1])
    return [[d[0] for d in cur.description]] + [[fmt(v) for v in row] for row in cur.fetchall()]


def topic_pages(subject):
    return sorted((PREP / subject).glob("[0-9][0-9]_*.md"))


@case("SQL")
def _(h):
    schema = SQL_RE.findall((PREP / "SQL" / "README.md").read_text(encoding="utf-8"))[0][0]
    checked = 0
    for page in topic_pages("SQL"):
        for query, expected in SQL_RE.findall(page.read_text(encoding="utf-8")):
            assert expected, f"{page.name}: query without a Result block:\n{query}"
            got = run_sql(schema, query)
            assert got == table_rows(expected), f"\n{page.name}\n{query}\nexpected:\n{expected}\ngot:\n{got}"
            checked += 1
    assert checked >= 14, checked


@case("OOP")
def _(h):
    total = 0
    for page in topic_pages("OOP"):
        for code in blocks_of(page):
            exec(compile(code, f"<OOP/{page.name}>", "exec"), {"__name__": "oop"})  # each block asserts its claims
            total += 1
    assert total >= 5, total
