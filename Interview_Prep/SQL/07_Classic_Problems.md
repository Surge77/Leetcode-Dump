# Classic Interview Problems

**Subject:** SQL · **Status:** Draft · **Asked by:** service

## One-Minute Answer

Most SQL interview questions are a handful of patterns in disguise. **N-th highest**: `DENSE_RANK()` in a subquery,
filter on the rank. **Top N per group**: `ROW_NUMBER() OVER (PARTITION BY group ORDER BY value DESC)`, keep `rn <=
N`. **Duplicates**: `GROUP BY` the columns `HAVING COUNT(*) > 1`; to delete them, keep `MIN(id)` per group.
**Missing matches**: `LEFT JOIN ... IS NULL` or `NOT EXISTS`. **Comparing rows of one table**: a self join.
**Bucketing**: `CASE`. Say which pattern you are using, write it, then mention ties and `NULL`s, because that is
what the follow-up questions test.

## Core Idea

| Question shape | Pattern | Where |
|---|---|---|
| Second / N-th highest value | `MAX` below the max, or `DENSE_RANK` | [Subqueries](04_Subqueries_and_EXISTS.md), [Window Functions](05_Window_Functions.md) |
| Top N or the best one per group | `ROW_NUMBER` / `RANK` partitioned by the group | below, [Window Functions](05_Window_Functions.md) |
| Duplicates, delete duplicates | `GROUP BY ... HAVING COUNT(*) > 1`, keep `MIN(id)` | below |
| Rows with no match | `LEFT JOIN ... IS NULL`, `NOT EXISTS` | [Joins](02_Joins.md) |
| Row vs another row of the same table | Self join | [Joins](02_Joins.md) |
| Running totals, streaks, day-over-day | `SUM() OVER`, `LAG`, gaps and islands | [Window Functions](05_Window_Functions.md) |
| Bands and categories | `CASE` | below |

The schema is in [the SQL index](README.md).

## Details

### Highest-paid employee in each department

```sql
SELECT department, name, salary
FROM (
    SELECT d.name AS department, e.name, e.salary,
           RANK() OVER (PARTITION BY e.dept_id ORDER BY e.salary DESC) AS rnk
    FROM employees e
    JOIN departments d ON d.id = e.dept_id
) ranked
WHERE rnk = 1
ORDER BY department;
```

**Result**

| department  | name  | salary |
| ----------- | ----- | ------ |
| Engineering | Meera | 160000 |
| HR          | Divya | 60000  |
| Sales       | Kiran | 110000 |

### Second-highest salary in each department

```sql
SELECT department, salary
FROM (
    SELECT d.name AS department, e.salary,
           DENSE_RANK() OVER (PARTITION BY e.dept_id ORDER BY e.salary DESC) AS dr
    FROM employees e
    JOIN departments d ON d.id = e.dept_id
) ranked
WHERE dr = 2
GROUP BY department, salary
ORDER BY department;
```

**Result**

| department  | salary |
| ----------- | ------ |
| Engineering | 150000 |
| Sales       | 75000  |

HR has one employee, so it has no second-highest salary and drops out. Sales' 75,000 appears once even though
Neha and Arjun both earn it, because of the `GROUP BY`. To show HR with `NULL`, start from `departments` and `LEFT
JOIN` the ranked rows.

### Duplicate emails

```sql
SELECT email, COUNT(*) AS copies
FROM employees
GROUP BY email
HAVING COUNT(*) > 1;
```

**Result**

| email        | copies |
| ------------ | ------ |
| ravi@corp.in | 2      |

### Delete duplicates, keep the lowest id

```sql
DELETE FROM employees
WHERE id NOT IN (SELECT MIN(id) FROM employees GROUP BY email);

SELECT COUNT(*) AS remaining FROM employees;
```

**Result**

| remaining |
| --------- |
| 8         |

* MySQL refuses a subquery on the table being deleted from; wrap it: `... NOT IN (SELECT id FROM (SELECT MIN(id) AS id FROM employees GROUP BY email) keep)`.

### Pairs of employees with the same salary

```sql
SELECT a.name AS first, b.name AS second, a.salary
FROM employees a
JOIN employees b ON a.salary = b.salary AND a.id < b.id
ORDER BY a.salary DESC;
```

**Result**

| first | second | salary |
| ----- | ------ | ------ |
| Ravi  | Ravi K | 90000  |
| Neha  | Arjun  | 75000  |

`a.id < b.id` keeps each pair once and stops a row pairing with itself.

### Each department's share of the payroll

```sql
SELECT d.name AS department,
       SUM(e.salary) AS payroll,
       ROUND(100.0 * SUM(e.salary) / (SELECT SUM(salary) FROM employees WHERE dept_id IS NOT NULL), 1) AS pct
FROM departments d
JOIN employees e ON e.dept_id = d.id
GROUP BY d.id, d.name
ORDER BY payroll DESC;
```

**Result**

| department  | payroll | pct  |
| ----------- | ------- | ---- |
| Engineering | 490000  | 60.5 |
| Sales       | 260000  | 32.1 |
| HR          | 60000   | 7.4  |

`100.0` forces decimal division; `100 * SUM(...) / total` would be integer division in SQLite and PostgreSQL. The
window form `SUM(SUM(e.salary)) OVER ()` gives the total without a second scan.

### Salary bands with `CASE`

```sql
SELECT CASE
           WHEN salary >= 150000 THEN 'A'
           WHEN salary >= 90000  THEN 'B'
           ELSE 'C'
       END AS band,
       COUNT(*) AS employees
FROM employees
GROUP BY band
ORDER BY band;
```

**Result**

| band | employees |
| ---- | --------- |
| A    | 2         |
| B    | 3         |
| C    | 4         |

## Interview Questions

### Q: Second and N-th highest salary.

Second highest: `SELECT MAX(salary) FROM employees WHERE salary < (SELECT MAX(salary) FROM employees)`. N-th
highest: `DENSE_RANK() OVER (ORDER BY salary DESC)` in a subquery and `WHERE dr = N` outside. Say how ties are
treated: `DENSE_RANK` counts distinct salaries, so two people at 160,000 do not push the next salary to third.

*Follow-ups:* per department (add `PARTITION BY dept_id`); return `NULL` when there is no N-th salary (wrap in
`SELECT (subquery) AS nth`, which yields `NULL` for an empty result).

### Q: Duplicate emails, and deleting duplicates while keeping the lowest id.

Find them with `GROUP BY email HAVING COUNT(*) > 1`. Delete with `DELETE FROM employees WHERE id NOT IN (SELECT
MIN(id) FROM employees GROUP BY email)`; the subquery is safe from the `NOT IN` trap because `MIN(id)` is never
`NULL`. Then add a `UNIQUE` constraint so it cannot happen again.

*Follow-ups:* MySQL rejects deleting from a table you select from in a subquery (wrap it in a derived table, or use
a self-join `DELETE e1 FROM employees e1 JOIN employees e2 ON e1.email = e2.email AND e1.id > e2.id`); case-
insensitive duplicates (group by `lower(email)`).

### Q: Highest-paid employee and top two earners per department.

Number rows inside each department by salary descending and keep `rn = 1` (or `rn <= 2`). Choose the function by
what ties should do: `ROW_NUMBER` returns exactly one or two rows, `RANK`/`DENSE_RANK` return everyone tied. The
pre-window answer joins each department to its `MAX(salary)`, which returns all tied employees.

*Follow-ups:* departments with no employees (start from `departments` with a `LEFT JOIN`).

### Q: Employees without a department and departments without employees.

Two anti-joins combined with `UNION ALL`: employees `LEFT JOIN` departments where the department is `NULL` (Sam),
and departments `LEFT JOIN` employees where the employee is `NULL` (Research). A `FULL OUTER JOIN` filtered to rows
where either side is `NULL` does it in one query where supported.

*Follow-ups:* why not `NOT IN` for the second half (Sam's `NULL` `dept_id` would make it return nothing).

## Gotchas

* Always ask how ties should be handled; it changes `ROW_NUMBER` into `RANK`.
* `LIMIT 1` to find "the highest" returns one arbitrary row when there are ties.
* Integer division silently truncates percentages; multiply by `100.0` first.
* Deleting duplicates without a backup or transaction is how data is lost in interviews and in production.

## Where I Used It

Not used in a project yet as a standalone exercise.

## Related

* [SQL index](README.md)
* Previous: [CTEs and Recursive Queries](06_CTEs_and_Recursion.md)
* Next: [DDL, Constraints, Indexes and Transactions](08_DDL_Constraints_Transactions.md)
* [COMPANIES.md](../../COMPANIES.md) lists the LeetCode SQL problems companies ask most.

## Sources

PostgreSQL documentation, ch. 7 (Queries) and section 9.22 (Window Functions). LeetCode's database problem set
(Second Highest Salary, Department Top Three Salaries, Duplicate Emails, Delete Duplicate Emails) for the question
shapes, answered here on this repo's own schema.
