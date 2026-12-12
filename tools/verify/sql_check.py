"""Run every SQL_Problems/ solution on its examples: MySQL, PostgreSQL, SQL Server, Oracle and Pandas.

    python tools/verify/sql_check.py                        # every note, every engine it can reach
    python tools/verify/sql_check.py 1757 176 --only MySQL  # selected notes / engines
    python tools/verify/sql_check.py --require              # as in CI: an unreachable engine is a failure

An engine whose driver is not installed or whose server does not answer is skipped (and reported). The drivers
are pinned in requirements-sql.txt; CI (.github/workflows/sql-check.yml) starts all four servers. Connection
settings come from SQL_CHECK_* environment variables; the defaults match CI.
"""
import os
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]

import sql_engines as eng  # noqa: E402
import sql_pandas  # noqa: E402
from notebook.sql_problems import load  # noqa: E402

ENV = os.environ.get
SCHEMA = "lc"


def connect_mysql():
    import pymysql  # pyright: ignore[reportMissingImports, reportMissingModuleSource]
    con = pymysql.connect(host=ENV("SQL_CHECK_HOST", "127.0.0.1"), port=int(ENV("SQL_CHECK_MYSQL_PORT", "3306")),
                          user=ENV("SQL_CHECK_MYSQL_USER", "root"), password=ENV("SQL_CHECK_MYSQL_PASSWORD", "root"),
                          autocommit=True)
    with con.cursor() as cur:
        cur.execute("SET GLOBAL log_bin_trust_function_creators = 1")  # lets a solution CREATE FUNCTION
        cur.execute(f"CREATE DATABASE IF NOT EXISTS {SCHEMA}")
        cur.execute(f"USE {SCHEMA}")
    return con


def connect_postgres():
    import pg8000.dbapi  # pyright: ignore[reportMissingImports]
    con = pg8000.dbapi.connect(host=ENV("SQL_CHECK_HOST", "127.0.0.1"), port=int(ENV("SQL_CHECK_PG_PORT", "5432")),
                               user=ENV("SQL_CHECK_PG_USER", "postgres"),
                               password=ENV("SQL_CHECK_PG_PASSWORD", "postgres"), database="postgres")
    con.autocommit = True
    cur = con.cursor()
    cur.execute(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}")
    cur.execute(f"SET search_path TO {SCHEMA}")
    return con


def connect_mssql():
    import pymssql  # pyright: ignore[reportMissingImports]
    con = pymssql.connect(server=ENV("SQL_CHECK_HOST", "127.0.0.1"), port=ENV("SQL_CHECK_MSSQL_PORT", "1433"),
                          user=ENV("SQL_CHECK_MSSQL_USER", "sa"),
                          password=ENV("SQL_CHECK_MSSQL_PASSWORD", "LeetCode_Dump_2026"), autocommit=True)
    cur = con.cursor()
    cur.execute(f"IF DB_ID('{SCHEMA}') IS NULL CREATE DATABASE {SCHEMA}")
    cur.execute(f"USE {SCHEMA}")
    return con


def connect_oracle():
    import oracledb  # pyright: ignore[reportMissingImports]
    host, port = ENV("SQL_CHECK_HOST", "127.0.0.1"), ENV("SQL_CHECK_ORACLE_PORT", "1521")
    con = oracledb.connect(user=ENV("SQL_CHECK_ORACLE_USER", "lc"),
                           password=ENV("SQL_CHECK_ORACLE_PASSWORD", "LeetCodeDump2026"),
                           dsn=f"{host}:{port}/{ENV('SQL_CHECK_ORACLE_SERVICE', 'FREEPDB1')}")
    con.autocommit = True
    return con


CONNECT = {"MySQL": connect_mysql, "PostgreSQL": connect_postgres, "SQL Server": connect_mssql,
           "Oracle": connect_oracle}


def open_engine(dialect, wait):
    """(connection, None) or (None, reason). Retries for `wait` seconds while a server is still starting."""
    deadline = time.monotonic() + wait
    while True:
        try:
            return CONNECT[dialect](), None
        except ImportError as exc:
            return None, f"driver not installed ({exc.name}); pip install -r requirements-sql.txt"
        except Exception as exc:  # the server is down or still starting
            if time.monotonic() >= deadline:
                return None, f"cannot connect: {str(exc).splitlines()[0][:160]}"
            time.sleep(5)


def run_example(con, dialect, note, example):
    """(header, rows) the solution produces for one example."""
    code = note.solutions[dialect]
    cur = con.cursor()
    function = eng.function_name(code) if note.kind == "function" else None
    if function:
        cur.execute(f"DROP FUNCTION IF EXISTS {function}")
    for table in example.tables:
        cur.execute(eng.drop_table(table.name))
        cur.execute(eng.create_table(dialect, table))
        sql, rows = eng.insert(dialect, table)
        if rows:
            cur.executemany(sql, rows)
    cur.execute(eng.statement(dialect, code))
    if note.kind == "delete":
        cur.execute(f"SELECT * FROM {note.table}")
    elif function:
        cur.execute(eng.call_function(dialect, function, example.argument))
    header = [d[0] for d in cur.description]
    return header, cur.fetchall()


def check_note(note, dialect, con):
    """[failure messages] for one note on one engine."""
    failures = []
    for k, example in enumerate(note.examples, 1):
        try:
            if dialect == "Pandas":
                header, rows = sql_pandas.run(note, example)
            else:
                header, rows = run_example(con, dialect, note, example)
        except Exception as exc:  # report and keep checking the other notes
            failures.append(f"example {k}: {type(exc).__name__}: {str(exc).strip().splitlines()[0][:300]}")
            if os.environ.get("SQL_CHECK_TRACEBACK"):
                traceback.print_exc()
            continue
        problem = eng.compare(example.header, example.rows, header, rows, note.order == "required",
                              check_header=note.kind != "function")
        if problem:
            failures.append(f"example {k}: {problem}")
    return failures


def main(argv):
    require = "--require" in argv
    only = [a for a in argv[argv.index("--only") + 1:] if not a.startswith("--")] if "--only" in argv else []
    numbers = {int(a) for a in argv if a.isdigit()}
    notes, errors = load()
    if numbers:  # checking a few notes: only their format errors stop the run
        errors = [e for e in errors if any(e.startswith(f"SQL_Problems/{n}.") for n in numbers)]
    if errors:
        print("SQL note format errors (python tools/build_index.py --check):\n  " + "\n  ".join(errors))
        return 1
    notes = [n for n in notes if not numbers or n.number in numbers]
    engines = [d for d in eng.DIALECTS + ("Pandas",) if not only or d in only]
    failed, skipped = [], []
    for dialect in engines:
        if dialect == "Pandas":
            con, reason = (None, None) if sql_pandas.available() else (None, "pandas not installed")
        else:
            con, reason = open_engine(dialect, wait=300 if require else 0)
        if reason:
            skipped.append(f"{dialect}: {reason}")
            continue
        passed = 0
        for note in notes:
            problems = check_note(note, dialect, con)
            for problem in problems:
                failed.append(f"{dialect} #{note.number}: {problem}")
            passed += not problems
        print(f"{dialect}: {passed}/{len(notes)} notes pass")
    for line in failed:
        print(f"FAIL {line}")
    for line in skipped:
        print(f"SKIP {line}")
    if failed or (require and skipped):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
