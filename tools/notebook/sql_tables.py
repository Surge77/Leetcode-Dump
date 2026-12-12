"""The ```tables and ```result blocks of a SQL_Problems note (format: tools/notebook/sql_problems.py)."""
import json
import re
from dataclasses import dataclass

TABLE_HEAD_RE = re.compile(r"^(\w+) \((.+)\)$")
COLUMN_RE = re.compile(r"^(\w+) ([A-Z]+(?:\(.*\))?)$")


@dataclass(frozen=True)
class Table:
    name: str
    columns: tuple  # ((name, MySQL type), ...)
    rows: tuple  # ((str | None, ...), ...)


@dataclass(frozen=True)
class Example:
    tables: tuple
    argument: str | None
    header: tuple
    rows: tuple


def split_cells(line):
    """`a | "b | c" | NULL` -> ['a', 'b | c', None]."""
    cells, rest = [], line
    while True:
        rest = rest.strip()
        if rest.startswith('"'):
            end = 1
            while end < len(rest) and (rest[end] != '"' or rest[end - 1] == "\\"):
                end += 1
            cells.append(json.loads(rest[:end + 1]))
            rest = rest[end + 1:].strip()
        else:
            cell, _, tail = rest.partition("|")
            cells.append(None if cell.strip() == "NULL" else cell.strip())
            rest = "|" + tail if _ else ""
        if not rest:
            return cells
        if not rest.startswith("|"):
            raise ValueError(f"expected '|' in {line!r}")
        rest = rest[1:]


def format_cell(value):
    if value is None:
        return "NULL"
    if value != value.strip() or "|" in value or value in ("NULL", "") or value.startswith('"'):
        return json.dumps(value)
    return value


def split_columns(spec):
    """'a INT, b ENUM('x', 'y')' -> ['a INT', "b ENUM('x', 'y')"] (commas inside parentheses stay)."""
    parts, depth, start = [], 0, 0
    for i, ch in enumerate(spec):
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            parts.append(spec[start:i].strip())
            start = i + 1
    return parts + [spec[start:].strip()]


def parse_tables(block):
    """(tables, argument) from a ```tables block; raises ValueError."""
    lines = block.rstrip("\n").split("\n")
    argument = None
    if lines and lines[0].startswith("argument = "):
        argument = lines.pop(0)[len("argument = "):].strip()
    tables, chunk = [], []
    for line in lines + [""]:
        if line.strip():
            chunk.append(line)
            continue
        if not chunk:
            continue
        head = TABLE_HEAD_RE.match(chunk[0])
        if not head:
            raise ValueError(f"table header must read 'Name (col TYPE, ...)', got {chunk[0]!r}")
        columns = []
        for col in split_columns(head.group(2)):
            match = COLUMN_RE.match(col)
            if not match:
                raise ValueError(f"bad column {col!r} in {head.group(1)}")
            columns.append((match.group(1), match.group(2)))
        rows = tuple(tuple(split_cells(r)) for r in chunk[1:])
        for row in rows:
            if len(row) != len(columns):
                raise ValueError(f"{head.group(1)}: row {row} has {len(row)} cells for {len(columns)} columns")
        tables.append(Table(head.group(1), tuple(columns), rows))
        chunk = []
    if not tables:
        raise ValueError("a tables block needs at least one table")
    return tuple(tables), argument


def parse_result(block):
    lines = [line for line in block.rstrip("\n").split("\n") if line.strip()]
    if not lines:
        raise ValueError("empty result block")
    header = tuple(split_cells(lines[0]))
    rows = tuple(tuple(split_cells(r)) for r in lines[1:])
    for row in rows:
        if len(row) != len(header):
            raise ValueError(f"result row {row} has {len(row)} cells for {len(header)} columns")
    return header, rows


def format_tables(tables, argument=None):
    out = [f"argument = {argument}"] if argument is not None else []
    for k, table in enumerate(tables):
        if k:
            out.append("")
        out.append(f"{table.name} ({', '.join(f'{c} {t}' for c, t in table.columns)})")
        out += [" | ".join(format_cell(v) for v in row) for row in table.rows]
    return "\n".join(out) + "\n"


def format_result(header, rows):
    return "\n".join(" | ".join(format_cell(v) for v in line) for line in (header, *rows)) + "\n"
