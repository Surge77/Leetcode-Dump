"""SQL_Problems tooling: the note parser and linter, the dialect rules, the Pandas runner and `new_note.py sql`.
No database is needed: run_example is driven through a fake cursor."""
import datetime as dt
import importlib.util
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools"), str(REPO / "tools" / "verify")]

import new_note  # noqa: E402
import sql_check  # noqa: E402
import sql_engines as eng  # noqa: E402
import sql_pandas  # noqa: E402
from notebook import sql_clauses, sql_problems as sp  # noqa: E402
from notebook.sql_tables import Example, Table, format_examples, parse_examples, row_cells  # noqa: E402

HAS_PANDAS = importlib.util.find_spec("pandas") is not None
SOLUTIONS = {"MySQL": "SELECT id FROM T WHERE ok = 'Y';", "PostgreSQL": "SELECT id FROM T WHERE ok = 'Y';",
             "SQL Server": "SELECT id FROM T WHERE ok = 'Y';", "Oracle": "SELECT id FROM T WHERE ok = 'Y'",
             "Pandas": "import pandas as pd\n\n\ndef pick(t: pd.DataFrame) -> pd.DataFrame:\n"
                       "    return t[t['ok'] == 'Y'][['id']]\n"}


CLAUSES = """| `FROM T` | Read every row of the table. |
| `WHERE ok = 'Y'` | Keep the rows that are fine. |
| `SELECT id` | Return only the id. |"""
SHARED = ("MySQL", "PostgreSQL", "SQL Server")  # the dialects whose fixture query is identical


def note_text(headings=(", ".join(SHARED), "Oracle", "Pandas"), **front):
    """A well-formed note; each entry of `headings` is a solution section, its code that of its first name."""
    fields = {"difficulty": "Easy", "order": "any", **front}
    head = "".join(f"{k}: {v}\n" for k, v in fields.items())
    body = [f"---\n{head}---\n", "# 1757. Recyclable and Low Fat Products\n",
            "**Link:** [LeetCode 1757](https://leetcode.com/problems/recyclable-and-low-fat-products/)",
            "**Theory:** [09. Basics](../Interview_Prep/SQL/09_Basics.md)\n",
            "## Problem\n\nPick rows.\n", "## Example\n\n**Input**\n\n`T (id INT, ok ENUM('Y', 'N'))`\n",
            "| id | ok |\n| --- | --- |\n| 1 | Y |\n| 2 | N |\n", "**Output**\n\n| id |\n| --- |\n| 1 |\n",
            f"## How It Works\n\n{'The query keeps the rows that are fine. ' * 4}\n"]
    for heading in headings:
        name = heading.split(", ")[0]
        body.append(f"## {heading}\n\n```{'python' if name == 'Pandas' else 'sql'}\n{SOLUTIONS[name]}\n```\n")
    body.append(f"## Query, clause by clause\n\n| Clause | What it does |\n|---|---|\n{CLAUSES}\n")
    body += [f"## {name}\n\nText.\n" for name in ("Dialect Differences", "Traps")]
    return "\n".join(body)


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "Interview_Prep" / "SQL").mkdir(parents=True)
        (self.tmp / "Interview_Prep" / "SQL" / "09_Basics.md").write_text("# Basics\n", encoding="utf-8")
        (self.tmp / "SQL_Problems").mkdir()

    def write(self, text, name="1757.Recyclable_and_Low_Fat_Products.md"):
        path = self.tmp / "SQL_Problems" / name
        path.write_text(text, encoding="utf-8")
        return path


class TablesTest(unittest.TestCase):
    def test_cells_round_trip_nulls_quotes_and_pipes(self):
        self.assertEqual(row_cells('| a | NULL | " padded " | x \\| y | "NULL" | "" |'),
                         ["a", None, " padded ", "x | y", "NULL", ""])
        table = Table("T", (("a", "INT"), ("b", "VARCHAR(9)")), (("1", " x"), ("2", None), ("3", ""), ("4", "p|q")))
        examples = (Example((table,), "2", ("a",), (("1",), (None,))), Example((table,), None, ("b",), ()))
        text = format_examples(examples)
        self.assertIn("### Example 2", text)
        self.assertIn("| 4   | p\\|q |", text)
        self.assertEqual(parse_examples(text), examples)

    def test_bad_examples_are_rejected(self):
        good = "**Input**\n\n`T (id INT)`\n\n| id |\n| --- |\n| 1 |\n\n**Output**\n\n| id |\n| --- |\n"
        self.assertEqual(len(parse_examples(good)), 1)
        bad = {"prose": good + "\nSome prose.\n", "header": good.replace("| id |\n| --- |\n| 1", "| x |\n| --- |\n| 1", 1),
               "no output": good[:good.index("**Output**")], "no separator": good.replace("| --- |\n| 1 |", "| 1 |", 1),
               "row width": good.replace("| 1 |", "| 1 | 2 |"), "type": good.replace("id INT", "id int")}
        for name, text in bad.items():
            with self.assertRaises(ValueError, msg=name):
                parse_examples(text)


class NoteTest(Fixture):
    def test_a_well_formed_note_parses(self):
        note, errors = sp.parse(self.write(note_text()))
        self.assertEqual(errors, [])
        assert note is not None
        self.assertEqual((note.number, note.order, note.kind, len(note.examples)), (1757, "any", "query", 1))
        self.assertEqual(note.examples[0].rows, (("1",),))

    def test_format_errors_are_reported(self):
        cases = {"order must be one of": note_text(order="sometimes"),
                 "kind: delete needs": note_text(kind="delete"),
                 "missing the section '## Traps'": note_text().replace("## Traps", "## Trap"),
                 "## Oracle needs exactly one": note_text().replace(SOLUTIONS["Oracle"], ""),
                 "Theory": note_text().replace("09_Basics.md", "99_Missing.md"),
                 "## Example": note_text().replace("**Output**\n\n| id |\n| --- |\n| 1 |\n", ""),
                 "in words": note_text().replace("The query keeps the rows that are fine. ", ""),
                 "unknown section '## Say It Out Loud'": note_text() + "\n## Say It Out Loud\n\nText.\n",
                 "no row explains `SELECT id`": note_text().replace("| `SELECT id` | Return only the id. |", ""),
                 "link line": note_text().replace("recyclable-and-low-fat-products/", "other/"),
                 "still says TODO": note_text().replace("Pick rows.", "TODO")}
        for expected, text in cases.items():
            _, errors = sp.parse(self.write(text))
            self.assertTrue(any(expected in e for e in errors), (expected, errors))

    def test_identical_dialects_share_one_heading(self):
        note, errors = sp.parse(self.write(note_text()))
        self.assertEqual(errors, [])
        assert note is not None
        self.assertEqual({d: note.solutions[d].strip() for d in sp.SOLUTIONS},
                         {d: code.strip() for d, code in SOLUTIONS.items()})

    def test_dialect_headings_are_checked(self):
        cases = {"write it once under '## MySQL, PostgreSQL, SQL Server'":
                 ("MySQL", "PostgreSQL, SQL Server", "Oracle", "Pandas"),
                 "MySQL is under both": ("MySQL, PostgreSQL, SQL Server", "MySQL, Oracle", "Pandas"),
                 "in the order MySQL, PostgreSQL, SQL Server, Oracle": ("SQL Server, MySQL, PostgreSQL", "Oracle", "Pandas"),
                 "missing the section '## Oracle'": ("MySQL, PostgreSQL, SQL Server", "Pandas")}
        for expected, headings in cases.items():
            _, errors = sp.parse(self.write(note_text(headings)))
            self.assertTrue(any(expected in e for e in errors), (expected, errors))

    def test_the_progress_table_needs_its_markers(self):
        with self.assertRaises(ValueError):
            sp.readme_with_progress("# no markers\n", [])
        text = sp.readme_with_progress(f"x\n{sp.README_START}\nSTALE-ROW\n{sp.README_END}\n", [])
        self.assertIn("1757", text)
        self.assertNotIn("STALE-ROW", text)


class ClausesTest(unittest.TestCase):
    QUERY = "SELECT id FROM (\n  SELECT id, COUNT(*) AS n FROM T GROUP BY id\n) t\nWHERE n > 1 AND day = 'a, b';"

    def test_quotes_cover_the_query_across_lines_brackets_and_gaps(self):
        quotes = ["FROM T GROUP BY id", "SELECT id, COUNT(*) AS n", "FROM ( … ) t", "WHERE n > 1 AND day = 'a, b'",
                  "SELECT id"]
        self.assertEqual(sql_clauses.unexplained(self.QUERY, quotes), ([], []))

    def test_missing_wrong_and_repeated_quotes_are_reported(self):
        whole = self.QUERY.rstrip(";")
        self.assertEqual(sql_clauses.unexplained(self.QUERY, ["FROM ( … ) t"])[1][:4], ["SELECT", "id", "SELECT", "id"])
        self.assertEqual(sql_clauses.unexplained(self.QUERY, [whole, "WHERE n > 2"])[0], ["WHERE n > 2"])
        self.assertEqual(sql_clauses.unexplained(self.QUERY, [whole, "WHERE n > 1"])[0], ["WHERE n > 1"])

    def test_a_cell_can_hold_several_quotes_and_backticks(self):
        table = "| `SET M = 1;` `SET N = 2;` | Two steps. |\n| ``AS `day` `` | A quoted alias. |\n"
        self.assertEqual(sql_clauses.rows(table), [(["SET M = 1;", "SET N = 2;"], "Two steps."),
                                                   (["AS `day`"], "A quoted alias.")])


class EnginesTest(unittest.TestCase):
    def test_column_types_follow_leetcodes_setup_per_dialect(self):
        self.assertEqual(eng.column_type("SQL Server", "ENUM('open_session', 'end')"), "VARCHAR(12)")
        self.assertEqual(eng.column_type("MySQL", "ENUM('Y', 'N')"), "ENUM('Y', 'N')")
        self.assertEqual(eng.column_type("Oracle", "FLOAT(2, 1)"), "NUMBER(2, 1)")
        self.assertEqual(eng.column_type("PostgreSQL", "DATETIME"), "TIMESTAMP")
        self.assertEqual(eng.column_type("Oracle", "DATETIME"), "DATE")

    def test_inserts_use_typed_values_and_driver_placeholders(self):
        table = Table("T", (("d", "DATE"), ("x", "DECIMAL(3, 2)")), (("2020-01-02", "3.50"), (None, None)))
        self.assertEqual(eng.insert("Oracle", table),
                         ("INSERT INTO T VALUES (:1, :2)", [(dt.date(2020, 1, 2), Decimal("3.50")), (None, None)]))
        self.assertEqual(eng.insert("MySQL", table)[0], "INSERT INTO T VALUES (%s, %s)")

    def test_statements_keep_plsql_semicolons_only(self):
        self.assertEqual(eng.statement("MySQL", "SELECT 1;\n"), "SELECT 1")
        self.assertEqual(eng.statement("Oracle", "BEGIN\n  NULL;\nEND;\n/\n"), "BEGIN\n  NULL;\nEND;")
        self.assertEqual(eng.function_name("CREATE OR REPLACE FUNCTION NthHighestSalary(N INT)"), "NthHighestSalary")
        self.assertEqual(eng.call_function("SQL Server", "f", "2"), "SELECT dbo.f(2)")

    def test_values_compare_across_engines(self):
        self.assertEqual([eng.canon(v) for v in (None, 2.5, Decimal("2.50"), "2.50", 3.0, dt.datetime(2020, 1, 2))],
                         ["NULL", "2.5", "2.5", "2.5", "3", "2020-01-02"])
        self.assertIsNone(eng.compare(("id",), (("1",), ("2",)), ["ID"], [(2,), (1,)], ordered=False))
        self.assertIn("rows", eng.compare(("id",), (("1",), ("2",)), ["id"], [(2,), (1,)], ordered=True) or "")
        self.assertIn("columns", eng.compare(("id",), (), ["x"], [], ordered=False) or "")
        self.assertIsNone(eng.compare(("f(2)",), (("200",),), ["salary"], [(200,)], False, check_header=False))


class FakeCursor:
    def __init__(self, log, result):
        self.log, self.result, self.description = log, result, [("id",)]

    def execute(self, sql):
        self.log.append(sql)

    def executemany(self, sql, rows):
        self.log.append((sql, rows))

    def fetchall(self):
        return self.result


class RunExampleTest(unittest.TestCase):
    def test_tables_are_rebuilt_then_the_solution_runs(self):
        log = []
        con = SimpleNamespace(cursor=lambda: FakeCursor(log, [(1,)]))
        example = Example((Table("T", (("id", "INT"),), (("1",),)),), None, ("id",), (("1",),))
        note = SimpleNamespace(kind="delete", table="T", solutions={"MySQL": "DELETE FROM T WHERE id > 1;"},
                               examples=(example,), order="any", number=196)
        self.assertEqual(sql_check.run_example(con, "MySQL", note, example), (["id"], [(1,)]))
        self.assertEqual(log, ["DROP TABLE IF EXISTS T", "CREATE TABLE T (id INT)",
                               ("INSERT INTO T VALUES (%s)", [(1,)]), "DELETE FROM T WHERE id > 1",
                               "SELECT * FROM T"])
        self.assertEqual(sql_check.check_note(note, "MySQL", con), [])


@unittest.skipUnless(HAS_PANDAS, "pandas not installed")
class PandasTest(unittest.TestCase):
    def note(self, code, kind="query", table=None):
        return SimpleNamespace(number=1, kind=kind, table=table, solutions={"Pandas": code})

    def test_frames_get_leetcodes_dtypes_and_the_first_def_runs(self):
        example = Example((Table("T", (("id", "INT"), ("d", "DATE"), ("ok", "ENUM('Y', 'N')")),
                                 (("1", "2020-01-02", "Y"), ("2", None, "N"))),), None, ("id",), ())
        frame = sql_pandas.frame(example.tables[0])
        self.assertEqual([str(t) for t in frame.dtypes], ["Int64", "datetime64[ns]", "object"])
        header, rows = sql_pandas.run(self.note(SOLUTIONS["Pandas"]), example)
        self.assertEqual((header, rows), (["id"], [(1,)]))

    def test_delete_and_function_kinds(self):
        example = Example((Table("P", (("id", "INT"),), (("1",), ("2",))),), "2", ("id",), ())
        code = "def drop(p, n):\n    p.drop(p[p['id'] == n].index, inplace=True)\n"
        self.assertEqual(sql_pandas.run(self.note(code, "delete", "P"), example)[1], [(1,)])
        with self.assertRaises(TypeError):
            sql_pandas.run(self.note("def f(p, n):\n    return 5\n"), example)


class NewNoteTest(Fixture):
    def test_sql_scaffold_uses_the_plan(self):
        (self.tmp / "tools").mkdir()
        (self.tmp / "tools" / "sql_plan.json").write_text(
            '{"sections": [{"name": "Select", "problems": [{"number": 1757, "title": "Recyclable and Low Fat '
            'Products", "theory": "09_Basics.md"}]}]}', encoding="utf-8")
        note = new_note.scaffold_sql(1757, "Easy", repo=self.tmp)
        self.assertEqual(note.name, "1757.Recyclable_and_Low_Fat_Products.md")
        text = note.read_text(encoding="utf-8")
        self.assertIn("**Theory:** [09. Basics](../Interview_Prep/SQL/09_Basics.md)", text)
        self.assertNotIn("{{", text)
        for args in ((1757, "Easy"), (1, "Easy"), (1757, "Trivial")):
            with self.assertRaises(SystemExit):
                new_note.scaffold_sql(*args, repo=self.tmp)


if __name__ == "__main__":
    unittest.main()
