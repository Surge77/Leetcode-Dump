# CTEs and Recursive Queries

**Subject:** SQL · **Status:** Draft · **Asked by:** product

## One-Minute Answer

A **common table expression** (`WITH name AS (SELECT ...)`) names a subquery so the main query can use it like a
table. It makes multi-step queries readable top to bottom, lets one intermediate result be referenced several
times, and replaces deeply nested subqueries. A **recursive CTE** (`WITH RECURSIVE`) has an anchor query plus a
recursive query that refers to the CTE itself; the database repeats the recursive step on the rows produced by the
previous step until it produces none. That walks hierarchies (org charts, category trees, bill of materials),
graphs, and generates series such as every day in a range for filling gaps.

## Core Idea

```text
WITH RECURSIVE r AS (
    anchor query            -- rows of level 0
    UNION ALL
    recursive query         -- joins r (the previous level's rows) to find the next level
)
SELECT ... FROM r;
```

Each iteration sees only the rows the previous iteration added. The recursion stops when an iteration adds
nothing, so the recursive part needs a condition that eventually fails. The schema is in [the SQL index](README.md).

## Details

### A CTE instead of nested subqueries

```sql
WITH dept_stats AS (
    SELECT dept_id, AVG(salary) AS avg_salary, COUNT(*) AS staff
    FROM employees
    WHERE dept_id IS NOT NULL
    GROUP BY dept_id
),
above_avg AS (
    SELECT e.name, e.dept_id, e.salary
    FROM employees e
    JOIN dept_stats s ON s.dept_id = e.dept_id
    WHERE e.salary > s.avg_salary
)
SELECT d.name AS department, a.name, a.salary
FROM above_avg a
JOIN departments d ON d.id = a.dept_id
ORDER BY d.id, a.salary DESC;
```

**Result**

| department  | name  | salary |
| ----------- | ----- | ------ |
| Engineering | Meera | 160000 |
| Engineering | Asha  | 150000 |
| Sales       | Kiran | 110000 |

### Walking the management hierarchy

```sql
WITH RECURSIVE chain(id, name, manager_id, level, path) AS (
    SELECT id, name, manager_id, 0, name
    FROM employees
    WHERE manager_id IS NULL AND dept_id IS NOT NULL
    UNION ALL
    SELECT e.id, e.name, e.manager_id, c.level + 1, c.path || ' > ' || e.name
    FROM employees e
    JOIN chain c ON e.manager_id = c.id
)
SELECT level, name, path
FROM chain
ORDER BY path;
```

**Result**

| level | name   | path          |
| ----- | ------ | ------------- |
| 0     | Asha   | Asha          |
| 1     | Meera  | Asha > Meera  |
| 1     | Ravi   | Asha > Ravi   |
| 1     | Ravi K | Asha > Ravi K |
| 0     | Divya  | Divya         |
| 0     | Kiran  | Kiran         |
| 1     | Arjun  | Kiran > Arjun |
| 1     | Neha   | Kiran > Neha  |

The anchor picks the top managers; each recursive step finds the people reporting to the previous level. The
`path` column is the usual trick for printing a tree in order and for **cycle detection**: stop when the next name
is already in the path (PostgreSQL 14+ also has a `CYCLE` clause).

### Generating a series and filling gaps

Hires per month in 2024, including months with no hires, which a plain `GROUP BY` would skip:

```sql
WITH RECURSIVE months(m) AS (
    SELECT '2024-01'
    UNION ALL
    SELECT strftime('%Y-%m', m || '-01', '+1 month') FROM months WHERE m < '2024-12'
)
SELECT months.m AS month, COUNT(e.id) AS hires
FROM months
LEFT JOIN employees e ON substr(e.joining_date, 1, 7) = months.m
GROUP BY months.m
ORDER BY months.m;
```

**Result**

| month   | hires |
| ------- | ----- |
| 2024-01 | 0     |
| 2024-02 | 0     |
| 2024-03 | 1     |
| 2024-04 | 0     |
| 2024-05 | 0     |
| 2024-06 | 1     |
| 2024-07 | 0     |
| 2024-08 | 0     |
| 2024-09 | 0     |
| 2024-10 | 0     |
| 2024-11 | 0     |
| 2024-12 | 0     |

PostgreSQL has `generate_series('2024-01-01'::date, '2024-12-01', interval '1 month')` built in; SQLite and MySQL
use a recursive CTE like this one.

### Materialization

Whether a CTE is computed once and stored, or inlined into the main query like a view, depends on the database.
PostgreSQL before 12 always materialized CTEs, which blocked optimizations (an "optimization fence"); from 12 it
inlines a CTE referenced once unless you write `AS MATERIALIZED`. Recursive CTEs are always evaluated iteratively.

## Interview Questions

### Q: What does WITH buy you over a nested subquery?

Readability and reuse. Steps read in order, each with a name, instead of inside-out; one CTE can be referenced
several times in the main query; and you can test each step by selecting from it alone. Performance is usually the
same, because modern optimizers inline non-recursive CTEs, but in some databases (old PostgreSQL) a CTE is
materialized, which can help or hurt.

*Follow-ups:* CTE vs temporary table (a CTE exists only within one statement; a temp table lasts for the session,
can be indexed and reused across statements).

### Q: Walk an employee-manager hierarchy with a recursive CTE.

Anchor: the employees with no manager. Recursive step: join `employees` to the CTE on `e.manager_id = chain.id`,
adding one to the level and appending the name to a path. `UNION ALL` the two. The database repeats the step until
no new reports are found. Order by the path to print the tree.

*Follow-ups:* find all managers above one employee (anchor on that employee and join upward on `chain.manager_id
= e.id`); guard against a cycle (carry the path and stop when the id reappears, or cap the level).

### Q: Generate a date series and fill gaps with it.

A recursive CTE starting at the first date and adding one day (or month) per step until the end date, then `LEFT
JOIN` the facts to it and aggregate. Every period appears, with 0 where nothing happened. PostgreSQL's
`generate_series` does the generation in one call.

*Follow-ups:* why not just `GROUP BY` month (it only produces months that have at least one row).

## Gotchas

* `UNION` instead of `UNION ALL` in a recursive CTE removes duplicates each step; useful for graph walks, slower
  otherwise.
* A recursive CTE with no terminating condition runs until a limit (PostgreSQL loops forever unless you stop it;
  SQL Server defaults to 100 levels via `MAXRECURSION`).
* MySQL supports CTEs only from 8.0.
* The anchor's column types fix the CTE's types: a `path` that starts as a short string may be truncated in some
  databases; cast it to a wide type in the anchor.

## Where I Used It

Not used in a project yet.

## Related

* [SQL index](README.md)
* Previous: [Window Functions](05_Window_Functions.md)
* Next: [Classic Interview Problems](07_Classic_Problems.md)

## Sources

PostgreSQL documentation, section 7.8 (`WITH` Queries, including recursive queries, search order and cycle
detection) and section 9.25 (Set Returning Functions: `generate_series`). SQLite documentation, "The WITH Clause".
