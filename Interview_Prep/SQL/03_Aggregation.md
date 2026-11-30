# Aggregation, GROUP BY and HAVING

**Subject:** SQL · **Status:** Stub · **Asked by:** service

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### 4. Head-count and average salary per department (including empty departments)

```sql
SELECT d.name AS department, COUNT(e.id) AS employees, ROUND(AVG(e.salary), 2) AS avg_salary
FROM departments d
LEFT JOIN employees e ON e.dept_id = d.id
GROUP BY d.id, d.name
ORDER BY employees DESC, department;
```

**Result**
```text
department | employees | avg_salary
Engineering | 4 | 122500
Sales | 3 | 86666.67
HR | 1 | 60000
Research | 0 | NULL
```

* `COUNT(e.id)` counts matched employees only, so `Research` shows 0. `COUNT(*)` would show 1 for it (the NULL-padded row).

### 5. Departments with more than 2 employees (`HAVING`)

```sql
SELECT d.name AS department, COUNT(*) AS employees
FROM employees e
JOIN departments d ON d.id = e.dept_id
GROUP BY d.id, d.name
HAVING COUNT(*) > 2;
```

**Result**
```text
department | employees
Engineering | 4
Sales | 3
```

* `WHERE` filters rows **before** grouping; `HAVING` filters groups **after** aggregation.

## Interview Questions

### Q: Head-count per department, including departments with nobody.

Not answered yet.

### Q: Departments with more than two employees.

Not answered yet.

### Q: Why must every selected column be grouped, aggregated or functionally dependent on the GROUP BY key (e.g. grouping by a primary key)?

Not answered yet.

### Q: COUNT(DISTINCT x), SUM with CASE, and conditional aggregation.

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [SQL index](README.md)
* Previous: [Joins](02_Joins.md)
* Next: [Subqueries and EXISTS](04_Subqueries_and_EXISTS.md)

## Sources

PostgreSQL documentation, part II (The SQL Language); SQLite documentation for what the checker runs. PostgreSQL docs 7.2.3.
