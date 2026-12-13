# Subqueries and EXISTS

**Subject:** SQL · **Status:** Draft · **Asked by:** both

## One-Minute Answer

A subquery is a query inside another. A **scalar** subquery returns one value and can sit anywhere a value can
(`WHERE salary > (SELECT AVG(salary) ...)`). A **table** subquery in `FROM` (a derived table) acts like a temporary
table. An **uncorrelated** subquery runs once on its own; a **correlated** one references the outer row
(`WHERE e.salary > (SELECT AVG(salary) FROM employees WHERE dept_id = e.dept_id)`) and is logically re-evaluated per
outer row. `IN` tests membership in a list; `EXISTS` tests whether at least one row matches and stops at the first.
Prefer `NOT EXISTS` over `NOT IN`, which returns nothing when the list contains a `NULL`.

## Core Idea

| Kind | Returns | Example |
|---|---|---|
| Scalar | One value | `(SELECT MAX(salary) FROM employees)` |
| Row/list (with `IN`, `ANY`, `ALL`) | One column, many rows | `dept_id IN (SELECT id FROM departments WHERE ...)` |
| Table (derived table, in `FROM`) | A whole result set | `FROM (SELECT dept_id, AVG(salary) AS avg_sal ...) a` |
| Correlated | Re-evaluated per outer row | `WHERE EXISTS (SELECT 1 FROM ... WHERE x = outer.x)` |

The schema is in [the SQL index](README.md).

## Details

### Second highest salary

```sql
SELECT MAX(salary) AS second_highest
FROM employees
WHERE salary < (SELECT MAX(salary) FROM employees);
```

**Result**

| second_highest |
| -------------- |
| 150000         |

* Works even when the top salary is shared. Returns `NULL` if there is no second value.
* Alternative: `SELECT DISTINCT salary FROM employees ORDER BY salary DESC LIMIT 1 OFFSET 1;`

### Salary above the company average (subquery)

```sql
SELECT name, salary
FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees)
ORDER BY salary DESC;
```

**Result**

| name  | salary |
| ----- | ------ |
| Meera | 160000 |
| Asha  | 150000 |
| Kiran | 110000 |

### Correlated subquery: above the department average

```sql
SELECT e.name, e.dept_id, e.salary
FROM employees e
WHERE e.salary > (SELECT AVG(x.salary) FROM employees x WHERE x.dept_id = e.dept_id)
ORDER BY e.dept_id, e.salary DESC;
```

**Result**

| name  | dept_id | salary |
| ----- | ------- | ------ |
| Meera | 1       | 160000 |
| Asha  | 1       | 150000 |
| Kiran | 2       | 110000 |

The inner query refers to `e.dept_id`, so it depends on the outer row. Sam is never compared: his department is
`NULL`, so the inner `WHERE x.dept_id = NULL` matches nothing and the average is `NULL`.

The same result with a derived table, which computes each average once:

```sql
SELECT e.name, e.dept_id, e.salary
FROM employees e
JOIN (SELECT dept_id, AVG(salary) AS avg_salary FROM employees GROUP BY dept_id) a
  ON a.dept_id = e.dept_id
WHERE e.salary > a.avg_salary
ORDER BY e.dept_id, e.salary DESC;
```

**Result**

| name  | dept_id | salary |
| ----- | ------- | ------ |
| Meera | 1       | 160000 |
| Asha  | 1       | 150000 |
| Kiran | 2       | 110000 |

### `IN` vs `EXISTS`

Departments that have someone earning at least 100,000:

```sql
SELECT name FROM departments
WHERE id IN (SELECT dept_id FROM employees WHERE salary >= 100000)
ORDER BY id;
```

**Result**

| name        |
| ----------- |
| Engineering |
| Sales       |

```sql
SELECT d.name FROM departments d
WHERE EXISTS (SELECT 1 FROM employees e WHERE e.dept_id = d.id AND e.salary >= 100000)
ORDER BY d.id;
```

**Result**

| name        |
| ----------- |
| Engineering |
| Sales       |

For the positive case both give the same answer, and modern optimizers plan them the same way (a semi-join).
They differ for the negative case: `NOT IN` breaks on `NULL`s, `NOT EXISTS` does not
([details](01_Execution_Order_and_NULLs.md)).

### `ALL` and `ANY`

```postgresql
SELECT name, salary FROM employees
WHERE salary > ALL (SELECT salary FROM employees WHERE dept_id = 2)
ORDER BY salary DESC;
```

```text
name | salary
Meera | 160000
Asha | 150000
```

Above is the answer in PostgreSQL and MySQL; SQLite has no `ALL`/`ANY`, so write `salary > (SELECT MAX(salary) ...)`
instead. `> ANY (...)` means "greater than at least one", the same as `> (SELECT MIN(...))`. Beware `> ALL` over an
empty subquery: it is true for every row.

### Scalar subquery in `SELECT`

```sql
SELECT d.name,
       (SELECT COUNT(*) FROM employees e WHERE e.dept_id = d.id) AS staff,
       (SELECT MAX(e.salary) FROM employees e WHERE e.dept_id = d.id) AS top_salary
FROM departments d
ORDER BY d.id;
```

**Result**

| name        | staff | top_salary |
| ----------- | ----- | ---------- |
| Engineering | 4     | 160000     |
| Sales       | 3     | 110000     |
| HR          | 1     | 60000      |
| Research    | 0     | NULL       |

Readable for one or two values; for many it repeats work that one `LEFT JOIN ... GROUP BY` does in a single pass.

## Interview Questions

### Q: Second highest salary, with a subquery.

Take the maximum of the salaries below the overall maximum: `SELECT MAX(salary) FROM employees WHERE salary <
(SELECT MAX(salary) FROM employees)`. It handles ties at the top and returns `NULL` when there is no second value.
For the N-th highest, `DENSE_RANK()` generalizes better ([window functions](05_Window_Functions.md)).

*Follow-ups:* `LIMIT 1 OFFSET 1` with `DISTINCT` also works but returns no row instead of `NULL` when there is no
second salary.

### Q: Correlated vs uncorrelated subquery?

An uncorrelated subquery does not refer to the outer query, so it can be computed once and its result reused. A
correlated subquery refers to columns of the outer row, so logically it runs once per outer row. Optimizers often
rewrite correlated subqueries into joins, but when they cannot, a correlated subquery over a large table can be very
slow; rewriting it as a derived table or window function computes each aggregate once.

*Follow-ups:* which is the department-average query (correlated: the inner `WHERE` uses `e.dept_id`).

### Q: IN vs EXISTS, and why NOT IN breaks on NULL.

`IN` compares a value with a list; `EXISTS` asks whether a correlated subquery returns any row, and stops at the
first. For positive tests they are equivalent and usually planned the same. `x NOT IN (a, b, NULL)` expands to
`x <> a AND x <> b AND x <> NULL`; the last term is unknown, so the whole condition is never true and no rows come
back. `NOT EXISTS` only checks for matching rows, so `NULL`s do not affect it.

*Follow-ups:* when is `NOT IN` safe (when the subquery's column is declared `NOT NULL`, or filtered with `IS NOT
NULL`).

### Q: Salary above the department average.

Correlated version: `WHERE e.salary > (SELECT AVG(salary) FROM employees x WHERE x.dept_id = e.dept_id)`. Join
version: compute averages per department in a derived table and join on `dept_id`. Window version: `AVG(salary)
OVER (PARTITION BY dept_id)` in a subquery, then filter. All return Meera, Asha and Kiran here.

*Follow-ups:* which is fastest on a big table (the derived table or window function, which compute each average
once).

## Gotchas

* A scalar subquery that returns more than one row is an error (PostgreSQL) or silently uses the first row
  (SQLite).
* `> ALL` over an empty set is true for every row; `> ANY` over an empty set is false.
* A derived table needs an alias in PostgreSQL and MySQL (`FROM (...) AS a`).
* Correlated subqueries in `SELECT` hide an N+1 pattern inside the database.

## Where I Used It

Not used in a project yet as a standalone exercise.

## Related

* [SQL index](README.md)
* Previous: [Aggregation, GROUP BY and HAVING](03_Aggregation.md)
* Next: [Window Functions](05_Window_Functions.md)
* [CTEs and Recursive Queries](06_CTEs_and_Recursion.md) name subqueries for readability.

## Sources

PostgreSQL documentation, section 9.23 (Subquery Expressions: `EXISTS`, `IN`, `NOT IN`, `ANY`, `ALL`) and section
7.2.1.3 (subqueries in `FROM`). SQLite documentation, "SELECT" and "Subquery expressions".
