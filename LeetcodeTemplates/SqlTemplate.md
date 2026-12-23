---
difficulty: {{difficulty}}
order: any
---

# {{number}}. {{title}}

**Link:** [LeetCode {{number}}](https://leetcode.com/problems/{{slug}}/)

**Theory:** [{{theory_title}}](../Interview_Prep/SQL/{{theory}})

<!-- Created by `python tools/new_note.py sql N`. order: any (rows compared as a set) | required (the problem
     fixes the row order). For a DELETE problem add `kind: delete` and `table: Name`; for a CREATE FUNCTION
     problem add `kind: function` and a "**Argument:** `N`" line after each **Input**.
     ## Example holds only examples: LeetCode's Example 1 (repeat Input/Output under `### Example N` headings
     for more). Each input table is a `Name (col TYPE, ...)` schema line with the MySQL types LeetCode lists,
     then a Markdown table whose header repeats the column names; NULL is SQL NULL.
     Dialects whose queries are identical share one heading (`## MySQL, PostgreSQL, SQL Server, Oracle`); give a
     dialect its own heading only when its query differs.
     The clause table covers every word of the first query: FROM and JOIN, WHERE, GROUP BY, HAVING, SELECT, ORDER BY,
     LIMIT; an inner query comes before the outer one. `…` stands for a part that another row explains.
     `python tools/build_index.py --check` enforces the format; `python tools/verify/sql_check.py N` runs it.
     Delete this comment. -->

## Problem

Two or three sentences in your own words. Never copy LeetCode's wording.

## Example

**Input**

`TableName (id INT, name VARCHAR(20))`

| id  | name  |
| --- | ----- |
| 1   | Alice |
| 2   | NULL  |

**Output**

| id  |
| --- |
| 1   |

## How It Works

At least 25 plain words that walk through the whole query: what one row means after each step, and why the result is
the answer. Say why the less obvious part is there (the LEFT JOIN, the DISTINCT, the inner query).

## MySQL, PostgreSQL, SQL Server

```sql
SELECT 1;
```

## Oracle

```sql
SELECT 1 FROM dual;
```

## Pandas

```python
import pandas as pd


def solution(table_name: pd.DataFrame) -> pd.DataFrame:
    return table_name
```

## Query, clause by clause

| Clause | What it does |
|---|---|
| `SELECT 1` | One row per clause of the first query above, in the order the database runs them. |

## Dialect Differences

> [!NOTE]
> * What had to change between the four SQL versions, and why.

## Traps

> [!WARNING]
> * The mistake that gets a wrong answer (NULL in NOT IN, COUNT(*) vs COUNT(col), integer division...).
