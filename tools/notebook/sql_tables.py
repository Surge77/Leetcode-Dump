"""The `## Example` section of a SQL_Problems note: Markdown tables that GitHub and the site both draw.

Per example (`### Example N` headings only when there are several):

    **Input**

    **Argument:** `2`                      (kind: function only)

    `Employee (id INT, salary INT)`        (one schema line per table, MySQL types as LeetCode lists them)

    | id | salary |                        (its header row repeats the schema's column names)
    | --- | --- |
    | 1  | 100    |

    **Output**

    | SecondHighestSalary |
    | --- |
    | NULL |

A cell is `NULL` for SQL NULL; a value with outer spaces, a literal NULL or an empty string is written as a JSON
string (`" x "`, `"NULL"`, `""`), and a `|` inside a cell is escaped as `\\|`.
"""
import json
import re
from dataclasses import dataclass

TABLE_HEAD_RE = re.compile(r"^(\w+) \((.+)\)$")
COLUMN_RE = re.compile(r"^(\w+) ([A-Z]+(?:\(.*\))?)$")
SCHEMA_LINE_RE = re.compile(r"^`(\w+ \(.+\))`$")
ARGUMENT_RE = re.compile(r"^\*\*Argument:\*\* `(.+)`$")
EXAMPLE_HEAD_RE = re.compile(r"^### Example (\d+)$")
SEPARATOR_RE = re.compile(r"^\|(\s*:?-{3,}:?\s*\|)+$")
PIPE_RE = re.compile(r"(?<!\\)\|")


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


def format_cell(value):
    if value is None:
        return "NULL"
    if value != value.strip() or value in ("NULL", "") or value.startswith('"'):
        return json.dumps(value)
    return value


def read_cell(text):
    text = text.strip().replace("\\|", "|")
    if text.startswith('"'):
        return json.loads(text)
    return None if text == "NULL" else text


def row_cells(line):
    """'| a | "b \\| c" | NULL |' -> ['a', 'b | c', None]."""
    line = line.strip()
    if not (line.startswith("|") and line.endswith("|") and len(line) > 1):
        raise ValueError(f"a table row starts and ends with '|': {line!r}")
    return [read_cell(cell) for cell in PIPE_RE.split(line[1:-1])]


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


def parse_schema(text):
    """'Employee (id INT, salary INT)' -> ('Employee', (('id', 'INT'), ('salary', 'INT')))."""
    head = TABLE_HEAD_RE.match(text)
    if not head:
        raise ValueError(f"a schema line reads '`Name (col TYPE, ...)`', got {text!r}")
    columns = []
    for col in split_columns(head.group(2)):
        match = COLUMN_RE.match(col)
        if not match:
            raise ValueError(f"bad column {col!r} in {head.group(1)}")
        columns.append((match.group(1), match.group(2)))
    return head.group(1), tuple(columns)


def parse_table(lines, at, what):
    """(header, rows, next index) for the Markdown table starting at the first non-blank line from `at`."""
    while at < len(lines) and not lines[at].strip():
        at += 1
    rows = []
    while at < len(lines) and lines[at].startswith("|"):
        rows.append(lines[at])
        at += 1
    if len(rows) < 2 or not SEPARATOR_RE.match(rows[1].replace(" ", "")):
        raise ValueError(f"{what} needs a Markdown table: a header row, a '| --- |' row, then the rows")
    header = tuple(row_cells(rows[0]))
    body = tuple(tuple(row_cells(r)) for r in rows[2:])
    for row in body:
        if len(row) != len(header):
            raise ValueError(f"{what}: row {row} has {len(row)} cells for {len(header)} columns")
    return header, body, at


def parse_examples(text):
    """Every example in a `## Example` section; raises ValueError on anything else in it."""
    lines = text.strip("\n").split("\n")
    examples, current, at = [], None, 0
    while at < len(lines):
        line = lines[at].rstrip()
        schema, argument = SCHEMA_LINE_RE.match(line), ARGUMENT_RE.match(line)
        if not line or EXAMPLE_HEAD_RE.match(line):
            at += 1
        elif line == "**Input**":
            current = {"tables": [], "argument": None}
            at += 1
        elif current is None:
            raise ValueError(f"## Example: expected '**Input**', got {line!r}")
        elif argument and not current["tables"]:
            current["argument"] = argument.group(1)
            at += 1
        elif schema:
            name, columns = parse_schema(schema.group(1))
            header, rows, at = parse_table(lines, at + 1, name)
            if header != tuple(c for c, _ in columns):
                raise ValueError(f"{name}: the table's header {list(header)} must repeat the schema's columns")
            current["tables"].append(Table(name, columns, rows))
        elif line == "**Output**" and current["tables"]:
            header, rows, at = parse_table(lines, at + 1, "**Output**")
            examples.append(Example(tuple(current["tables"]), current["argument"], header, rows))
            current = None
        else:
            raise ValueError(f"## Example: unexpected line {line!r}")
    if current is not None or not examples:
        raise ValueError("## Example needs '**Input**' (schema lines and tables) then '**Output**' and its table")
    return tuple(examples)


def markdown_table(header, rows):
    grid = [[format_cell(v).replace("|", "\\|") for v in row] for row in (header, *rows)]
    widths = [max(3, *(len(row[i]) for row in grid)) for i in range(len(header))]

    def line(cells):
        return "| " + " | ".join(c.ljust(w) for c, w in zip(cells, widths)) + " |"

    return [line(grid[0]), line(["-" * w for w in widths])] + [line(r) for r in grid[1:]]


def format_examples(examples):
    """The `## Example` section body for `examples` (inverse of parse_examples)."""
    out = []
    for k, example in enumerate(examples, 1):
        out += [f"### Example {k}", ""] if len(examples) > 1 else []
        out += ["**Input**", ""]
        if example.argument is not None:
            out += [f"**Argument:** `{example.argument}`", ""]
        for table in example.tables:
            out += [f"`{table.name} ({', '.join(f'{c} {t}' for c, t in table.columns)})`", ""]
            out += markdown_table([c for c, _ in table.columns], table.rows) + [""]
        out += ["**Output**", ""] + markdown_table(example.header, example.rows) + [""]
    return "\n".join(out)
