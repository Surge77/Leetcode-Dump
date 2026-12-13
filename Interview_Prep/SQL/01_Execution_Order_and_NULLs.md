# Logical Execution Order and NULLs

**Subject:** SQL · **Status:** Draft · **Asked by:** both

## One-Minute Answer

SQL is written `SELECT ... FROM ... WHERE ... GROUP BY ... HAVING ... ORDER BY ... LIMIT`, but it is evaluated
logically as **FROM / JOIN → WHERE → GROUP BY → HAVING → SELECT → DISTINCT → ORDER BY → LIMIT**. That order
explains most surprises: `WHERE` filters rows before grouping, so it cannot use aggregates (that is `HAVING`'s job),
and it runs before `SELECT`, so in standard SQL it cannot use a column alias, while `ORDER BY` can. `NULL` means
"unknown": any comparison with it is unknown rather than true or false, so test it with `IS NULL`; `COUNT(*)` counts
rows while `COUNT(col)` skips `NULL`s; and `NOT IN` against a list containing a `NULL` returns no rows at all.

## Core Idea

| Step | Clause | Sees | Can use |
|---|---|---|---|
| 1 | `FROM`, `JOIN ... ON` | Base tables | Columns of the joined tables |
| 2 | `WHERE` | One row at a time | Columns, not aggregates, not `SELECT` aliases |
| 3 | `GROUP BY` | Filtered rows | Forms groups |
| 4 | `HAVING` | One group at a time | Aggregates (`COUNT(*) > 2`) |
| 5 | `SELECT` | Rows or groups | Computes expressions and names aliases |
| 6 | `DISTINCT` | Selected rows | Removes duplicates |
| 7 | `ORDER BY` | Final rows | Aliases and column positions |
| 8 | `LIMIT` / `OFFSET` | Sorted rows | Keeps a slice |

Every query in this folder runs against the shared schema in [the SQL index](README.md) (departments and
employees, where Sam has no department and Research has no employees).

## Details

### Filtering and sorting

#### Employees who joined after 2022, newest first

```sql
SELECT name, joining_date
FROM employees
WHERE joining_date > '2022-12-31'
ORDER BY joining_date DESC;
```

**Result**

| name   | joining_date |
| ------ | ------------ |
| Sam    | 2025-01-05   |
| Ravi K | 2024-06-01   |
| Divya  | 2024-03-18   |
| Neha   | 2023-02-01   |

* ISO dates (`YYYY-MM-DD`) compare correctly as text; in MySQL/PostgreSQL use a real `DATE` column.

### `WHERE` and `HAVING` in one query

```sql
SELECT dept_id, COUNT(*) AS n, MAX(salary) AS top_salary
FROM employees
WHERE salary > 60000          -- row filter, before grouping
GROUP BY dept_id
HAVING COUNT(*) >= 2          -- group filter, after grouping
ORDER BY n DESC, dept_id;
```

**Result**

| dept_id | n   | top_salary |
| ------- | --- | ---------- |
| 1       | 4   | 160000     |
| 2       | 3   | 110000     |

### Three-valued logic

`NULL = NULL` is not true; it is unknown. `WHERE` keeps only rows where the condition is true, so unknown rows are
dropped. Truth tables with U for unknown: `TRUE AND U = U`, `FALSE AND U = FALSE`, `TRUE OR U = TRUE`,
`FALSE OR U = U`, `NOT U = U`.

```sql
SELECT
    (SELECT COUNT(*) FROM employees WHERE dept_id = NULL)  AS equals_null,
    (SELECT COUNT(*) FROM employees WHERE dept_id IS NULL) AS is_null,
    COUNT(*)          AS all_rows,
    COUNT(dept_id)    AS with_dept,
    COUNT(manager_id) AS with_manager
FROM employees;
```

**Result**

| equals_null | is_null | all_rows | with_dept | with_manager |
| ----------- | ------- | -------- | --------- | ------------ |
| 0           | 1       | 9        | 8         | 5            |

`= NULL` matches nothing; `IS NULL` finds Sam. `COUNT(column)` skips `NULL`s, and so do `SUM`, `AVG`, `MIN` and
`MAX`, which means `AVG` divides by the number of non-null values.

### The `NOT IN` trap

Which departments have no employees? Research should come back:

```sql
SELECT name FROM departments
WHERE id NOT IN (SELECT dept_id FROM employees);
```

**Result**

| name |
| ---- |

No rows. Sam's `dept_id` is `NULL`, so for Research the test becomes `4 <> 1 AND ... AND 4 <> NULL`, which is
unknown, never true. Use `NOT EXISTS`, which only asks whether a matching row exists:

```sql
SELECT d.name FROM departments d
WHERE NOT EXISTS (SELECT 1 FROM employees e WHERE e.dept_id = d.id);
```

**Result**

| name     |
| -------- |
| Research |

### Replacing `NULL`s

```sql
SELECT name, COALESCE(dept_id, 0) AS dept, COALESCE(manager_id, id) AS reports_to
FROM employees
WHERE manager_id IS NULL
ORDER BY id;
```

**Result**

| name  | dept | reports_to |
| ----- | ---- | ---------- |
| Asha  | 1    | 1          |
| Kiran | 2    | 4          |
| Divya | 3    | 7          |
| Sam   | 0    | 9          |

`COALESCE(a, b, ...)` returns the first non-null argument. `NULLIF(a, b)` returns `NULL` when `a = b`, handy for
avoiding division by zero: `total / NULLIF(count, 0)`.

## Interview Questions

### Q: In what order are FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY and LIMIT evaluated?

Logically: FROM and joins, then WHERE, GROUP BY, HAVING, SELECT (including window functions), DISTINCT, ORDER BY,
and finally LIMIT/OFFSET. The optimizer may physically reorder work, but results must match this order, so it is
the right model for reasoning about what each clause can see.

*Follow-ups:* where do window functions run (after `HAVING`, during `SELECT`, which is why you cannot filter on
them in `WHERE` and need a subquery or CTE).

### Q: Why can't WHERE use a column alias defined in SELECT (standard SQL and PostgreSQL; SQLite allows it as an extension)?

Because `WHERE` is evaluated before `SELECT` creates the alias; at that point the alias does not exist yet.
`ORDER BY` runs after `SELECT`, so it can use aliases. Repeat the expression in `WHERE`, or wrap the query in a
subquery or CTE and filter on the alias outside. MySQL and SQLite accept some alias references as an extension, so
the portable habit is to not rely on it.

*Follow-ups:* can `GROUP BY` use an alias (not in standard SQL; PostgreSQL and MySQL allow it).

### Q: How does NULL behave in comparisons, COUNT(*) vs COUNT(col), and NOT IN?

Any comparison with `NULL` yields unknown, and `WHERE` drops unknown rows, so `col = NULL` never matches; use
`IS NULL` / `IS NOT NULL`. `COUNT(*)` counts rows, `COUNT(col)` counts non-null values, and other aggregates skip
`NULL`s too. `x NOT IN (list)` is unknown whenever the list contains a `NULL`, so the query silently returns
nothing; `NOT EXISTS` does not have this problem.

*Follow-ups:* does `NULL` sort first or last (database-specific: last in PostgreSQL for ascending order, first in
SQLite and MySQL; control it with `NULLS FIRST`/`NULLS LAST`); is `NULL = NULL` in a `UNIQUE` column a duplicate
(no, so several `NULL`s are allowed).

### Q: WHERE vs HAVING?

`WHERE` filters individual rows before grouping and cannot use aggregates. `HAVING` filters groups after
aggregation and is where conditions like `COUNT(*) > 2` go. Put row conditions in `WHERE` even when there is a
`GROUP BY`: filtering early means fewer rows to group.

*Follow-ups:* can `HAVING` exist without `GROUP BY` (yes, the whole table is one group).

## Gotchas

* `WHERE col <> 'x'` also drops rows where `col` is `NULL`.
* `LIMIT` without `ORDER BY` returns an arbitrary slice.
* `COUNT(DISTINCT col)` ignores `NULL`s; `SELECT DISTINCT col` keeps one `NULL` row.
* String concatenation with `NULL` gives `NULL` in standard SQL (`'a' || NULL`); MySQL's `CONCAT` does too, while
  `CONCAT_WS` skips nulls.

## Where I Used It

Not used in a project yet beyond everyday queries.

## Related

* [SQL index](README.md)
* Next: [Joins](02_Joins.md)
* [Subqueries and EXISTS](04_Subqueries_and_EXISTS.md) for more on `NOT EXISTS`.

## Sources

PostgreSQL documentation, ch. 7 (Queries: table expressions, `WHERE`, `GROUP BY`/`HAVING`, select lists, sorting)
and section 9.2 (Comparison Functions and Operators). SQLite documentation, "NULL Handling in SQLite".
