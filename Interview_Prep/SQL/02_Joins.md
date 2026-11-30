# Joins

**Subject:** SQL · **Status:** Stub · **Asked by:** service

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### 3. Employees who earn more than their manager (self join)

```sql
SELECT e.name AS employee, m.name AS manager, e.salary, m.salary AS manager_salary
FROM employees e
JOIN employees m ON e.manager_id = m.id
WHERE e.salary > m.salary;
```

**Result**
```text
employee | manager | salary | manager_salary
Meera | Asha | 160000 | 150000
```

### 9. Employees without a department, and departments without employees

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
```text
kind | name
employee | Sam
department | Research
```

* `LEFT JOIN … WHERE right.id IS NULL` is the standard "anti-join". `UNION ALL` keeps duplicates; `UNION` removes them (and costs a sort/hash).

### Quick theory answers

* **`INNER` / `LEFT` / `RIGHT` / `FULL` join:** matched rows only / all left rows / all right rows / all rows from both, with `NULL` where no match.

## Interview Questions

### Q: INNER, LEFT, RIGHT, FULL and CROSS join: what does each return?

Not answered yet.

### Q: Find employees who earn more than their manager (self join).

Not answered yet.

### Q: Find rows with no match in another table (anti-join), three ways.

Not answered yet.

### Q: Why can a join multiply rows, and how do you spot it?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [SQL index](README.md)
* Previous: [Logical Execution Order and NULLs](01_Execution_Order_and_NULLs.md)
* Next: [Aggregation, GROUP BY and HAVING](03_Aggregation.md)

## Sources

PostgreSQL documentation, part II (The SQL Language); SQLite documentation for what the checker runs. PostgreSQL docs 7.2.1.
