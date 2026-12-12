"""Dialect rules for the SQL_Problems checks: table DDL, typed example values, statement handling, and the
result comparison. No database code here, so tools/tests/test_sql_problems.py covers all of it offline.

Column types are LeetCode's MySQL types; each dialect gets what LeetCode's own setup uses for it (ENUM becomes
VARCHAR outside MySQL, FLOAT(m, d) becomes DECIMAL, DATETIME is TIMESTAMP in PostgreSQL and DATE in Oracle).
"""
import datetime as dt
import math
import re
from decimal import Decimal, InvalidOperation

DIALECTS = ("MySQL", "PostgreSQL", "SQL Server", "Oracle")
NUMBER_RE = re.compile(r"^-?\d+(\.\d+)?$")
FUNCTION_RE = re.compile(r"CREATE\s+(?:OR\s+REPLACE\s+)?FUNCTION\s+(?:dbo\.)?(\w+)", re.I)


def base(mysql_type):
    """'VARCHAR(30)' -> 'VARCHAR'."""
    return mysql_type.split("(", 1)[0].upper()


def column_type(dialect, mysql_type):
    kind, t = base(mysql_type), mysql_type.upper()
    if kind == "ENUM":
        if dialect == "MySQL":
            return mysql_type
        values = re.findall(r"'([^']*)'", mysql_type)
        return f"VARCHAR({max(len(v) for v in values)})"
    if kind == "FLOAT" and "(" in t:
        if dialect == "MySQL":
            return t
        return ("NUMBER" if dialect == "Oracle" else "DECIMAL") + t[len("FLOAT"):]
    if kind == "DATETIME":
        return {"MySQL": "DATETIME", "PostgreSQL": "TIMESTAMP", "SQL Server": "DATETIME", "Oracle": "DATE"}[dialect]
    if kind == "BIGINT" and dialect == "Oracle":
        return "NUMBER(19)"
    return t


def create_table(dialect, table):
    cols = ", ".join(f"{name} {column_type(dialect, t)}" for name, t in table.columns)
    return f"CREATE TABLE {table.name} ({cols})"


def typed(mysql_type, value):
    """A cell's text as the Python value a driver or a DataFrame should get."""
    if value is None:
        return None
    kind = base(mysql_type)
    if kind in ("INT", "BIGINT"):
        return int(value)
    if kind == "FLOAT":
        return float(value)
    if kind == "DECIMAL":
        return Decimal(value)
    if kind == "DATE":
        return dt.date.fromisoformat(value)
    if kind == "DATETIME":
        return dt.datetime.fromisoformat(value)
    return value


def insert(dialect, table):
    """(statement with positional placeholders, [row tuples]) for the dialect's driver."""
    n = len(table.columns)
    marks = ", ".join(f":{i + 1}" for i in range(n)) if dialect == "Oracle" else ", ".join(["%s"] * n)
    rows = [tuple(typed(t, v) for (_, t), v in zip(table.columns, row)) for row in table.rows]
    return f"INSERT INTO {table.name} VALUES ({marks})", rows


def drop_table(table_name):
    return f"DROP TABLE IF EXISTS {table_name}"


def function_name(code):
    match = FUNCTION_RE.search(code)
    return match.group(1) if match else None


def call_function(dialect, name, argument):
    return {"MySQL": f"SELECT {name}({argument})", "PostgreSQL": f"SELECT * FROM {name}({argument})",
            "SQL Server": f"SELECT dbo.{name}({argument})", "Oracle": f"SELECT {name}({argument}) FROM dual"}[dialect]


def statement(dialect, code):
    """The solution as one statement for the driver: no trailing ';' except after a PL/SQL END."""
    code = re.sub(r"\n/\s*$", "", code.strip())
    if dialect == "Oracle" and re.search(r"\bEND(\s+\w+)?\s*;\s*$", code, re.I):
        return code
    return code.rstrip().rstrip(";").rstrip()


def number_text(x):
    """Canonical text for a number, rounded to 5 decimals: 2.50 -> '2.5', 3.0 -> '3'."""
    x = round(float(x), 5)
    if x == 0:
        return "0"
    if x.is_integer():
        return str(int(x))
    return f"{x:.5f}".rstrip("0").rstrip(".")


def canon(value):
    """The text a value is compared by, whatever engine or library produced it."""
    if value is None:
        return "NULL"
    if isinstance(value, float) and math.isnan(value):
        return "NULL"
    if isinstance(value, bool):
        return str(int(value))
    if isinstance(value, dt.datetime):
        return value.date().isoformat() if value.time() == dt.time() else value.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(value, dt.date):
        return value.isoformat()
    if isinstance(value, (int, float, Decimal)):
        return number_text(value)
    text = str(value)
    if NUMBER_RE.match(text):
        try:
            return number_text(Decimal(text))
        except InvalidOperation:
            return text
    return text


def compare(expected_header, expected_rows, header, rows, ordered, check_header=True):
    """None when the result matches the example, else a short explanation."""
    want = [tuple(canon(v) for v in row) for row in expected_rows]
    got = [tuple(canon(v) for v in row) for row in rows]
    if check_header and [h.lower() for h in header] != [h.lower() for h in expected_header]:
        return f"columns {list(header)} != expected {list(expected_header)}"
    if not check_header and len(header) != len(expected_header):
        return f"{len(header)} columns, expected {len(expected_header)}"
    if (got if ordered else sorted(got)) != (want if ordered else sorted(want)):
        return f"rows {got} != expected {want}" + ("" if ordered else " (any order)")
    return None
