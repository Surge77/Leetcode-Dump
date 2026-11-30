# Logical Execution Order and NULLs

**Subject:** SQL · **Status:** Stub · **Asked by:** both

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### 13. Employees who joined after 2022, newest first

```sql
SELECT name, joining_date
FROM employees
WHERE joining_date > '2022-12-31'
ORDER BY joining_date DESC;
```

**Result**
```text
name | joining_date
Sam | 2025-01-05
Ravi K | 2024-06-01
Divya | 2024-03-18
Neha | 2023-02-01
```

* ISO dates (`YYYY-MM-DD`) compare correctly as text; in MySQL/PostgreSQL use a real `DATE` column.

## Interview Questions

### Q: In what order are FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY and LIMIT evaluated?

Not answered yet.

### Q: Why can't WHERE use a column alias defined in SELECT (standard SQL and PostgreSQL; SQLite allows it as an extension)?

Not answered yet.

### Q: How does NULL behave in comparisons, COUNT(*) vs COUNT(col), and NOT IN?

Not answered yet.

### Q: WHERE vs HAVING?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [SQL index](README.md)
* Next: [Joins](02_Joins.md)

## Sources

PostgreSQL documentation, part II (The SQL Language); SQLite documentation for what the checker runs. PostgreSQL docs 7.1-7.3.
