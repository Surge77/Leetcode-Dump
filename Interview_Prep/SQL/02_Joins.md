# Joins

**Subject:** SQL · **Status:** Draft · **Asked by:** service

## One-Minute Answer

A join combines rows of two tables on a condition. **INNER JOIN** keeps only pairs that match. **LEFT JOIN** keeps
every row of the left table, filling the right side with `NULL` where nothing matches (**RIGHT JOIN** is the mirror
image). **FULL OUTER JOIN** keeps unmatched rows from both sides. **CROSS JOIN** pairs every row with every row (the
Cartesian product). A **self join** joins a table to itself, for example employees to their managers. To find rows
with **no** match (an anti-join), use `LEFT JOIN ... WHERE right.key IS NULL` or `NOT EXISTS`. A join multiplies
rows whenever a key matches more than one row, so aggregates after a join can double-count.

## Core Idea

| Join | Departments x employees in our schema | Rows |
|---|---|---|
| `INNER` | Employees who have a department | 8 |
| `LEFT` (employees first) | All 9 employees, Sam with a `NULL` department | 9 |
| `LEFT` (departments first) | All 4 departments, Research with `NULL` employee columns | 9 |
| `FULL OUTER` | Both of the above: Sam and Research each appear once unmatched | 10 |
| `CROSS` | Every department with every employee | 36 |

The schema is in [the SQL index](README.md).

## Details

### Inner and left joins

```sql
SELECT e.name, d.name AS dept
FROM employees e
LEFT JOIN departments d ON d.id = e.dept_id
ORDER BY e.id;
```

**Result**

| name   | dept        |
| ------ | ----------- |
| Asha   | Engineering |
| Ravi   | Engineering |
| Meera  | Engineering |
| Kiran  | Sales       |
| Neha   | Sales       |
| Arjun  | Sales       |
| Divya  | HR          |
| Ravi K | Engineering |
| Sam    | NULL        |

With `INNER JOIN` instead, Sam's row disappears, because nothing matches his `NULL` `dept_id`.

### `ON` vs `WHERE` in an outer join

The condition on the right-hand table must go in `ON` to keep unmatched left rows. In `WHERE`, it runs after the
join, the `NULL`-filled rows fail it, and the `LEFT JOIN` silently becomes an inner join:

```sql
SELECT d.name, COUNT(e.id) AS high_earners
FROM departments d
LEFT JOIN employees e ON e.dept_id = d.id AND e.salary >= 100000
GROUP BY d.id, d.name
ORDER BY d.id;
```

**Result**

| name        | high_earners |
| ----------- | ------------ |
| Engineering | 2            |
| Sales       | 1            |
| HR          | 0            |
| Research    | 0            |

```sql
SELECT d.name, COUNT(e.id) AS high_earners
FROM departments d
LEFT JOIN employees e ON e.dept_id = d.id
WHERE e.salary >= 100000
GROUP BY d.id, d.name
ORDER BY d.id;
```

**Result**

| name        | high_earners |
| ----------- | ------------ |
| Engineering | 2            |
| Sales       | 1            |

The second query lost HR and Research.

### Self join

#### Employees who earn more than their manager (self join)

```sql
SELECT e.name AS employee, m.name AS manager, e.salary, m.salary AS manager_salary
FROM employees e
JOIN employees m ON e.manager_id = m.id
WHERE e.salary > m.salary;
```

**Result**

| employee | manager | salary | manager_salary |
| -------- | ------- | ------ | -------------- |
| Meera    | Asha    | 160000 | 150000         |

### Anti-join, three ways

Departments with no employees:

```sql
SELECT d.name FROM departments d
LEFT JOIN employees e ON e.dept_id = d.id
WHERE e.id IS NULL;
```

**Result**

| name     |
| -------- |
| Research |

```sql
SELECT d.name FROM departments d
WHERE NOT EXISTS (SELECT 1 FROM employees e WHERE e.dept_id = d.id);
```

**Result**

| name     |
| -------- |
| Research |

```sql
SELECT name FROM departments
WHERE id IN (SELECT id FROM departments EXCEPT SELECT dept_id FROM employees);
```

**Result**

| name     |
| -------- |
| Research |

`NOT IN (SELECT dept_id FROM employees)` would return nothing here, because of Sam's `NULL`; see
[the NOT IN trap](01_Execution_Order_and_NULLs.md).

### Full outer join

PostgreSQL, SQL Server and SQLite 3.39+ support `FULL OUTER JOIN`; MySQL does not. The portable version is a left
join plus the unmatched rows of the right table.

```postgresql
SELECT e.name, d.name AS dept
FROM employees e
FULL OUTER JOIN departments d ON d.id = e.dept_id;   -- PostgreSQL, SQL Server, SQLite 3.39+
```

```sql
SELECT e.name, d.name AS dept
FROM employees e LEFT JOIN departments d ON d.id = e.dept_id
UNION ALL
SELECT NULL, d.name
FROM departments d
WHERE NOT EXISTS (SELECT 1 FROM employees e WHERE e.dept_id = d.id)
ORDER BY dept, name;
```

**Result**

| name   | dept        |
| ------ | ----------- |
| Sam    | NULL        |
| Asha   | Engineering |
| Ravi   | Engineering |
| Meera  | Engineering |
| Ravi K | Engineering |
| Divya  | HR          |
| NULL   | Research    |
| Kiran  | Sales       |
| Neha   | Sales       |
| Arjun  | Sales       |

### Row multiplication

A join returns one row per matching pair, so counting the "one" side after joining the "many" side overcounts:

```sql
SELECT COUNT(d.id) AS naive, COUNT(DISTINCT d.id) AS departments_with_staff
FROM departments d
JOIN employees e ON e.dept_id = d.id;
```

**Result**

| naive | departments_with_staff |
| ----- | ---------------------- |
| 8     | 3                      |

Spot it by comparing `COUNT(*)` before and after adding a join. Fix it by aggregating the many side first in a
subquery, then joining, or by using `EXISTS` when you only need to know whether a match exists.

### Unmatched rows on both sides

#### Employees without a department, and departments without employees

```sql
SELECT 'employee' AS kind, e.name AS name
FROM employees e
LEFT JOIN departments d ON d.id = e.dept_id
WHERE d.id IS NULL
UNION ALL
SELECT 'department', d.name
FROM departments d
LEFT JOIN employees e ON e.dept_id = d.id
WHERE e.id IS NULL;
```

**Result**

| kind       | name     |
| ---------- | -------- |
| employee   | Sam      |
| department | Research |

* `LEFT JOIN … WHERE right.id IS NULL` is the standard "anti-join". `UNION ALL` keeps duplicates; `UNION` removes them (and costs a sort/hash).

### Quick theory answers

* **`INNER` / `LEFT` / `RIGHT` / `FULL` join:** matched rows only / all left rows / all right rows / all rows from both, with `NULL` where no match.
* **Natural join** joins on every column with the same name; avoid it, because adding a column later silently
  changes the join. **`USING (dept_id)`** names the shared column explicitly.
* **Equi-join** uses `=`; a **non-equi join** uses ranges, such as matching salaries to bands with `BETWEEN`.

## Interview Questions

### Q: INNER, LEFT, RIGHT, FULL and CROSS join: what does each return?

INNER returns only rows with a match on both sides. LEFT returns every left row, plus matching right columns or
`NULL`s. RIGHT is the same with the sides swapped. FULL returns every row from both sides, matched where possible.
CROSS returns every combination, `m x n` rows, with no condition.

*Follow-ups:* how many rows does a LEFT JOIN return at least (as many as the left table; more if keys match
several right rows); when is CROSS JOIN useful (generating combinations, such as every store x every day).

### Q: Find employees who earn more than their manager (self join).

Join `employees` to itself with two aliases, matching the employee's `manager_id` to the manager's `id`, and compare
salaries: `FROM employees e JOIN employees m ON e.manager_id = m.id WHERE e.salary > m.salary`. In our data only
Meera (160,000) out-earns Asha (150,000).

*Follow-ups:* list every employee with their manager's name, including those without one (make it a `LEFT JOIN`);
walk the whole chain of managers (a [recursive CTE](06_CTEs_and_Recursion.md)).

### Q: Find rows with no match in another table (anti-join), three ways.

`LEFT JOIN ... WHERE right.id IS NULL`; `WHERE NOT EXISTS (SELECT 1 ... correlated)`; or a set difference with
`EXCEPT`. All three return Research. Avoid `NOT IN` with a subquery unless the column is `NOT NULL`: a single `NULL`
makes it return nothing. Optimizers usually turn `NOT EXISTS` and the `LEFT JOIN` form into the same anti-join plan.

*Follow-ups:* which do you write by default (`NOT EXISTS`: clearest intent and immune to the `NULL` trap).

### Q: Why can a join multiply rows, and how do you spot it?

Each left row is repeated once per matching right row, so joining departments to employees gives a department
three or four times. Aggregating a department column after such a join (summing budgets, counting departments)
inflates the result. Spot it by checking row counts before and after the join; fix it by pre-aggregating the many
side or using `COUNT(DISTINCT ...)` / `EXISTS`.

*Follow-ups:* what happens when you join two independent "many" tables to one parent (a fan-out: orders x payments
per customer multiplies both; aggregate each separately first).

## Gotchas

* A `WHERE` filter on the right table of a `LEFT JOIN` turns it into an inner join.
* Joining on nullable columns: `NULL = NULL` is never true, so rows with `NULL` keys never match.
* `NATURAL JOIN` silently changes when someone adds a same-named column (`created_at`).
* `RIGHT JOIN` can always be rewritten as a `LEFT JOIN` with the tables swapped; most teams only use `LEFT`.

## Where I Used It

Not used in a project yet as a standalone exercise; everyday joins appear in every backend I have built.

## Related

* [SQL index](README.md)
* Previous: [Logical Execution Order and NULLs](01_Execution_Order_and_NULLs.md)
* Next: [Aggregation, GROUP BY and HAVING](03_Aggregation.md)
* [DBMS: Query Processing and Join Algorithms](../DBMS/08_Query_Processing_and_Joins.md) for how joins execute.

## Sources

PostgreSQL documentation, section 7.2.1 (Table Expressions: the `FROM` clause and joined tables). SQLite
documentation, "SELECT" (join operators; `RIGHT` and `FULL OUTER JOIN` since 3.39.0).
