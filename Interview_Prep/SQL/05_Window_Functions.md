# Window Functions

**Subject:** SQL · **Status:** Stub · **Asked by:** both

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### 2. N-th highest salary (here N = 3) with `DENSE_RANK`

```sql
SELECT DISTINCT salary
FROM (
    SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk
    FROM employees
) ranked
WHERE rnk = 3;
```

**Result**
```text
salary
110000
```

* `DENSE_RANK` gives tied salaries the same rank and leaves **no gaps**; `RANK` would skip numbers after ties; `ROW_NUMBER` never ties.

### 10. Running total of salaries by joining date

```sql
SELECT name, joining_date, salary,
       SUM(salary) OVER (ORDER BY joining_date) AS running_total
FROM employees
ORDER BY joining_date
LIMIT 4;
```

**Result**
```text
name | joining_date | salary | running_total
Kiran | 2018-11-20 | 110000 | 110000
Asha | 2019-04-01 | 150000 | 260000
Meera | 2020-01-10 | 160000 | 420000
Ravi | 2021-07-15 | 90000 | 510000
```

### 11. Top 2 earners per department (`ROW_NUMBER`)

```sql
SELECT department, name, salary
FROM (
    SELECT d.name AS department, e.name, e.salary,
           ROW_NUMBER() OVER (PARTITION BY e.dept_id ORDER BY e.salary DESC, e.id) AS rn
    FROM employees e
    JOIN departments d ON d.id = e.dept_id
) ranked
WHERE rn <= 2
ORDER BY department, salary DESC;
```

**Result**
```text
department | name | salary
Engineering | Meera | 160000
Engineering | Asha | 150000
HR | Divya | 60000
Sales | Kiran | 110000
Sales | Neha | 75000
```

## Interview Questions

### Q: ROW_NUMBER vs RANK vs DENSE_RANK on ties.

Not answered yet.

### Q: N-th highest salary and top N per group.

Not answered yet.

### Q: Running total and moving average with a frame clause.

Not answered yet.

### Q: LAG and LEAD: day-over-day change, and consecutive-day streaks.

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [SQL index](README.md)
* Previous: [Subqueries and EXISTS](04_Subqueries_and_EXISTS.md)
* Next: [CTEs and Recursive Queries](06_CTEs_and_Recursion.md)

## Sources

PostgreSQL documentation, part II (The SQL Language); SQLite documentation for what the checker runs. PostgreSQL docs 3.5 and 9.22.
