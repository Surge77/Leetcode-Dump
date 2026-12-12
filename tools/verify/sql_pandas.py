"""Run a SQL_Problems note's Pandas solution the way LeetCode's Pandas judge does.

Each table becomes a DataFrame with LeetCode's dtypes (Int64, Float64, datetime64[ns], object). The entry point is
the code block's first top-level `def`; it gets the DataFrames in the order the note lists the tables, then the
example's `argument` if there is one. A `kind: delete` note changes its table in place and returns None.
"""
import importlib.util
import re
from decimal import Decimal

from sql_engines import base, typed

DTYPES = {"INT": "Int64", "BIGINT": "Int64", "FLOAT": "Float64", "DECIMAL": "Float64",
          "DATE": "datetime64[ns]", "DATETIME": "datetime64[ns]"}


def available():
    return importlib.util.find_spec("pandas") is not None


def frame(table):
    import pandas as pd  # pyright: ignore[reportMissingImports]
    columns = [name for name, _ in table.columns]
    rows = [[typed(t, c) for (_, t), c in zip(table.columns, row)] for row in table.rows]
    rows = [[float(v) if isinstance(v, Decimal) else v for v in row] for row in rows]
    df = pd.DataFrame(rows, columns=columns, dtype=object)
    return df.astype({name: DTYPES.get(base(t), "object") for name, t in table.columns})


def entry_point(code):
    match = re.search(r"^def (\w+)\(", code, re.M)
    if not match:
        raise ValueError("the Pandas block has no top-level def")
    return match.group(1)


def plain(value):
    """numpy and pandas scalars as plain Python values (NA, NaN and NaT become None)."""
    import pandas as pd  # pyright: ignore[reportMissingImports]
    if value is None or (not isinstance(value, (list, tuple)) and pd.isna(value)):
        return None
    for convert in ("to_pydatetime", "item"):  # pandas Timestamp, then numpy scalars
        method = getattr(value, convert, None)
        if callable(method):
            return method()
    return value


def run(note, example):
    """(header, rows) the Pandas solution returns for one example."""
    import numpy as np  # pyright: ignore[reportMissingImports]
    import pandas as pd  # pyright: ignore[reportMissingImports]
    namespace = {"pd": pd, "np": np, "__name__": "solution"}
    code = note.solutions["Pandas"]
    exec(compile(code, f"<{note.number} Pandas>", "exec"), namespace)
    frames = [frame(t) for t in example.tables]
    args = frames + ([int(example.argument)] if example.argument is not None else [])
    result = namespace[entry_point(code)](*args)
    if note.kind == "delete":
        result = frames[[t.name for t in example.tables].index(note.table)]
    if not isinstance(result, pd.DataFrame):
        raise TypeError(f"returned {type(result).__name__}, not a DataFrame")
    rows = [tuple(plain(v) for v in row) for row in result.itertuples(index=False, name=None)]
    return [str(c) for c in result.columns], rows
