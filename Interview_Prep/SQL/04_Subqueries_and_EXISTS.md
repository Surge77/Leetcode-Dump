# Subqueries and EXISTS

**Subject:** SQL · **Status:** Stub · **Asked by:** both

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### 1. Second highest salary

```sql
SELECT MAX(salary) AS second_highest
FROM employees
WHERE salary < (SELECT MAX(salary) FROM employees);
```

**Result**
```text
second_highest
150000
```

* Works even when the top salary is shared. Returns `NULL` if there is no second value.
* Alternative: `SELECT DISTINCT salary FROM employees ORDER BY salary DESC LIMIT 1 OFFSET 1;`

### 14. Salary above the company average (subquery)

```sql
SELECT name, salary
FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees)
ORDER BY salary DESC;
```

**Result**
```text
name | salary
Meera | 160000
Asha | 150000
Kiran | 110000
```

## Interview Questions

### Q: Second highest salary, with a subquery.

Not answered yet.

### Q: Correlated vs uncorrelated subquery?

Not answered yet.

### Q: IN vs EXISTS, and why NOT IN breaks on NULL.

Not answered yet.

### Q: Salary above the department average.

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [SQL index](README.md)
* Previous: [Aggregation, GROUP BY and HAVING](03_Aggregation.md)
* Next: [Window Functions](05_Window_Functions.md)

## Sources

PostgreSQL documentation, part II (The SQL Language); SQLite documentation for what the checker runs. PostgreSQL docs 9.23.
