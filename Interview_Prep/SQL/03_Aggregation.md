# Aggregation, GROUP BY and HAVING

**Subject:** SQL · **Status:** Draft · **Asked by:** service

## One-Minute Answer

Aggregate functions (`COUNT`, `SUM`, `AVG`, `MIN`, `MAX`) collapse many rows into one value. `GROUP BY` splits rows
into groups that share the grouping columns and computes the aggregates per group, giving one output row per
group. Every selected column must be in the `GROUP BY`, inside an aggregate, or functionally dependent on the
grouping key. `HAVING` filters groups after aggregation, while `WHERE` filters rows before it. **Conditional
aggregation** (`SUM(CASE WHEN ... THEN 1 ELSE 0 END)`) computes several counts in one pass, which turns rows into
columns. To include groups with no rows, such as an empty department, start from that table and `LEFT JOIN` the
facts.

## Core Idea

```text
rows --WHERE--> kept rows --GROUP BY--> groups --aggregates--> one row per group --HAVING--> kept groups
```

Aggregates skip `NULL`s (except `COUNT(*)`), and over zero rows `COUNT` returns 0 while `SUM`, `AVG`, `MIN` and
`MAX` return `NULL`. The schema is in [the SQL index](README.md).

## Details

### Head-count and average salary per department (including empty departments)

```sql
SELECT d.name AS department, COUNT(e.id) AS employees, ROUND(AVG(e.salary), 2) AS avg_salary
FROM departments d
LEFT JOIN employees e ON e.dept_id = d.id
GROUP BY d.id, d.name
ORDER BY employees DESC, department;
```

**Result**

| department  | employees | avg_salary |
| ----------- | --------- | ---------- |
| Engineering | 4         | 122500     |
| Sales       | 3         | 86666.67   |
| HR          | 1         | 60000      |
| Research    | 0         | NULL       |

* `COUNT(e.id)` counts matched employees only, so `Research` shows 0. `COUNT(*)` would show 1 for it (the NULL-padded row).

### Departments with more than 2 employees (`HAVING`)

```sql
SELECT d.name AS department, COUNT(*) AS employees
FROM employees e
JOIN departments d ON d.id = e.dept_id
GROUP BY d.id, d.name
HAVING COUNT(*) > 2;
```

**Result**

| department  | employees |
| ----------- | --------- |
| Engineering | 4         |
| Sales       | 3         |

* `WHERE` filters rows **before** grouping; `HAVING` filters groups **after** aggregation.

### Counting distinct values

```sql
SELECT COUNT(*) AS employees,
       COUNT(DISTINCT salary) AS distinct_salaries,
       COUNT(DISTINCT dept_id) AS departments_used,
       COUNT(DISTINCT email) AS distinct_emails
FROM employees;
```

**Result**

| employees | distinct_salaries | departments_used | distinct_emails |
| --------- | ----------------- | ---------------- | --------------- |
| 9         | 7                 | 3                | 8               |

Nine employees share seven salaries, `COUNT(DISTINCT dept_id)` ignores Sam's `NULL`, and two employees share an
email (see [duplicates](07_Classic_Problems.md)).

### Conditional aggregation (pivoting rows into columns)

```sql
SELECT d.name,
       COUNT(e.id) AS staff,
       SUM(CASE WHEN e.salary >= 100000 THEN 1 ELSE 0 END) AS earning_100k_plus,
       SUM(CASE WHEN e.joining_date >= '2023-01-01' THEN 1 ELSE 0 END) AS joined_since_2023
FROM departments d
LEFT JOIN employees e ON e.dept_id = d.id
GROUP BY d.id, d.name
ORDER BY d.id;
```

**Result**

| name        | staff | earning_100k_plus | joined_since_2023 |
| ----------- | ----- | ----------------- | ----------------- |
| Engineering | 4     | 2                 | 1                 |
| Sales       | 3     | 1                 | 1                 |
| HR          | 1     | 0                 | 1                 |
| Research    | 0     | 0                 | 0                 |

PostgreSQL also has `COUNT(*) FILTER (WHERE salary >= 100000)`, which reads better; the `CASE` form works
everywhere.

### Grouping by several columns

```sql
SELECT dept_id, substr(joining_date, 1, 4) AS year, COUNT(*) AS hires
FROM employees
WHERE dept_id IS NOT NULL
GROUP BY dept_id, year
ORDER BY dept_id, year;
```

**Result**

| dept_id | year | hires |
| ------- | ---- | ----- |
| 1       | 2019 | 1     |
| 1       | 2020 | 1     |
| 1       | 2021 | 1     |
| 1       | 2024 | 1     |
| 2       | 2018 | 1     |
| 2       | 2022 | 1     |
| 2       | 2023 | 1     |
| 3       | 2024 | 1     |

One row per (department, year) pair that has at least one hire. Subtotals and a grand total per level come from
`GROUP BY ROLLUP (dept_id, year)` in PostgreSQL, MySQL (`WITH ROLLUP`) and SQL Server; SQLite has no `ROLLUP`, so you
`UNION ALL` the levels yourself.

### Group-wise maximum: what not to write

`SELECT dept_id, name, MAX(salary) FROM employees GROUP BY dept_id` is rejected by PostgreSQL and by MySQL in its
default `ONLY_FULL_GROUP_BY` mode, because `name` is neither grouped nor aggregated: which employee's name should a
group of four return? SQLite accepts it and happens to take the name from the row with the maximum, but that is an
SQLite-specific rule. The portable answers are a window function or a join back to the per-group maximum; see
[Highest-paid employee in each department](07_Classic_Problems.md).

## Interview Questions

### Q: Head-count per department, including departments with nobody.

Start from `departments` and `LEFT JOIN employees`, then `GROUP BY` the department and count `e.id`, not `*`.
`COUNT(*)` would count the one `NULL`-filled row and report 1 for Research; `COUNT(e.id)` skips it and reports 0.
Starting from `employees` instead would lose Research entirely.

*Follow-ups:* average salary for the empty department (`NULL`; wrap in `COALESCE(AVG(...), 0)` if the report needs a
number).

### Q: Departments with more than two employees.

`GROUP BY dept_id HAVING COUNT(*) > 2`. The condition is on an aggregate, so it must be in `HAVING`; `WHERE`
runs before groups exist. Join to `departments` if the name is needed.

*Follow-ups:* departments whose average salary is above the company average (`HAVING AVG(salary) > (SELECT
AVG(salary) FROM employees)`).

### Q: Why must every selected column be grouped, aggregated or functionally dependent on the GROUP BY key (e.g. grouping by a primary key)?

Each output row represents a whole group. A column that is not grouped and not aggregated can hold different values
across the group's rows, so the result would be ambiguous. The exception is a column that the grouping key
determines: if you `GROUP BY departments.id`, the primary key, then `departments.name` has exactly one value per
group, and PostgreSQL and MySQL accept it.

*Follow-ups:* why did old MySQL accept ambiguous queries (before 5.7.5, `ONLY_FULL_GROUP_BY` was off by default and
it returned a value from an arbitrary row).

### Q: COUNT(DISTINCT x), SUM with CASE, and conditional aggregation.

`COUNT(DISTINCT x)` counts unique non-null values. `SUM(CASE WHEN cond THEN 1 ELSE 0 END)` counts rows matching a
condition, and several such expressions in one `SELECT` give several counts in one scan, which is how you pivot
categories into columns. The same pattern with `THEN amount` sums amounts per category.

*Follow-ups:* `COUNT(CASE WHEN cond THEN 1 END)` also works (no `ELSE` gives `NULL`, which `COUNT` skips).

## Gotchas

* `COUNT(*)` after a `LEFT JOIN` counts the unmatched row; count a column from the right table.
* `SUM` over no rows is `NULL`, not 0.
* `AVG` of an integer column is an integer in some databases (SQL Server, older MySQL behaviour with `DIV`); cast
  when you need decimals.
* `GROUP BY 1, 2` (by position) is convenient but breaks silently when someone reorders the select list.

## Where I Used It

Not used in a project yet as a standalone exercise.

## Related

* [SQL index](README.md)
* Previous: [Joins](02_Joins.md)
* Next: [Subqueries and EXISTS](04_Subqueries_and_EXISTS.md)
* [Window Functions](05_Window_Functions.md) aggregate without collapsing rows.

## Sources

PostgreSQL documentation, section 7.2.3 (`GROUP BY` and `HAVING`), section 4.2.7 (aggregate expressions and
`FILTER`) and section 9.21 (Aggregate Functions). MySQL Reference Manual, "MySQL Handling of GROUP BY". SQLite
documentation, "SELECT" (bare columns in an aggregate query).
