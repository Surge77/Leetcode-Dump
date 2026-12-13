"""Site-only rewrites of a staged SQL_Problems note (format: tools/notebook/sql_problems.py).

* solution_tabs: the dialect sections (`## MySQL, PostgreSQL`, `## Oracle`, `## Pandas`) become one `## Solution`
  section with a tab per engine, as on LeetCode. Tabs are linked (`content.tabs.link`), so the engine picked on
  one note stays picked on the next; a tab whose query is shared says which engines share it.
* example_tables: the Markdown tables under `## Example` become HTML input tables side by side, then the output,
  with each table's column types beside its name.
"""
import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from notebook.sql_problems import DIALECT_SEP, DIALECTS, SOLUTIONS  # noqa: E402
from notebook.sql_tables import format_cell, parse_examples  # noqa: E402
from page_transforms import FRONT_RE, section_spans  # noqa: E402

CODE_RE = re.compile(r"^```(sql|python)\n(.*?)^```$", re.M | re.S)
FIELD_RE = re.compile(r"^(kind|table): (\w+)$", re.M)


def is_sql_note(rel):
    return rel.parts[0] == "SQL_Problems" and re.match(r"\d+\.", rel.name) is not None


def spoken_list(names):
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"


def shared_note(dialect, group):
    if len(group) == len(DIALECTS):
        return "The same query runs on all four engines."
    return f"Same query as {spoken_list([d for d in group if d != dialect])}."


def tab(label, body, note=None):
    """A content tab holding a solution section's whole body (code and any prose), indented under its label."""
    while body and not body[0].strip():
        body = body[1:]
    while body and not body[-1].strip():
        body = body[:-1]
    lines = [f'=== "{label}"', ""] + [f"    {b}" if b.strip() else "" for b in body] + [""]
    if note:
        lines += [f'    <p class="nb-dialect-note">{note}</p>', ""]
    return lines


def solution_tabs(text):
    lines = text.split("\n")
    spans = [s for s in section_spans(lines)
             if s[0] == "Pandas" or all(n in DIALECTS for n in s[0].split(DIALECT_SEP))]
    if not spans:
        return text
    body, group = {}, {}
    for heading, start, end in spans:
        if not CODE_RE.search("\n".join(lines[start + 1:end]) + "\n"):
            return text
        for name in heading.split(DIALECT_SEP):
            body[name], group[name] = lines[start + 1:end], heading.split(DIALECT_SEP)
    if set(body) != set(SOLUTIONS):
        return text
    block = ["## Solution", ""]
    for name in SOLUTIONS:
        note = shared_note(name, group[name]) if name != "Pandas" and len(group[name]) > 1 else None
        block += tab(name, body[name], note)
    first, last = spans[0][1], spans[-1][2]
    inside = {i for _, start, end in spans for i in range(start, end)}
    between = [lines[i] for i in range(first, last) if i not in inside]  # other sections among the solutions
    return "\n".join(lines[:first] + block + between + lines[last:])


def cell(value, tag="td"):
    if value is None:
        return f'<{tag} class="nb-null">null</{tag}>'
    return f"<{tag}>{html.escape(format_cell(value))}</{tag}>"


def html_table(header, rows):
    out = ["<table>", "<thead><tr>" + "".join(cell(h, "th") for h in header) + "</tr></thead>", "<tbody>"]
    out += ["<tr>" + "".join(cell(v) for v in row) + "</tr>" for row in rows]
    return out + ["</tbody>", "</table>"]


def input_html(example):
    out = ['<p class="nb-example__label">Input</p>']
    if example.argument is not None:
        out.append(f'<p class="nb-example__name">Argument <code>{html.escape(example.argument)}</code></p>')
    out.append('<div class="nb-example__inputs">')
    for table in example.tables:
        schema = ", ".join(f"{c} {t}" for c, t in table.columns)
        out += ['<div class="nb-example__table">',
                f'<p class="nb-example__name"><code>{table.name}</code> '
                f'<span class="nb-example__schema">{html.escape(schema)}</span></p>']
        out += html_table([c for c, _ in table.columns], table.rows) + ["</div>"]
    return out + ["</div>"]


def output_html(example, fields):
    label = f"{fields['table']} after the query" if fields.get("kind") == "delete" else "Output"
    return [f'<p class="nb-example__label">{html.escape(label)}</p>'] + html_table(example.header, example.rows)


def example_tables(text):
    front = FRONT_RE.match(text)
    fields = dict(FIELD_RE.findall(front.group(1))) if front else {}
    lines = text.split("\n")
    span = next((s for s in section_spans(lines) if s[0] == "Example"), None)
    if span is None:
        return text
    try:
        examples = parse_examples("\n".join(lines[span[1] + 1:span[2]]))
    except ValueError:
        return text  # not in the note format: leave the Markdown as written
    html_lines = [""]
    for k, example in enumerate(examples, 1):
        title = [f'<p class="nb-example__title">Example {k}</p>'] if len(examples) > 1 else []
        html_lines += ['<div class="nb-example">'] + title + input_html(example) + output_html(example, fields)
        html_lines += ["</div>", ""]
    return "\n".join(lines[:span[1] + 1] + html_lines + lines[span[2]:])


def transform(text):
    return solution_tabs(example_tables(text))
