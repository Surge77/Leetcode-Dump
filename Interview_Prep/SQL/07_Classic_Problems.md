# Classic Interview Problems

**Subject:** SQL · **Status:** Stub · **Asked by:** service

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### 6. Highest-paid employee in each department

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
```text
department | name | salary
Engineering | Meera | 160000
HR | Divya | 60000
Sales | Kiran | 110000
```

### 7. Duplicate emails

```sql
SELECT email, COUNT(*) AS copies
FROM employees
GROUP BY email
HAVING COUNT(*) > 1;
```

**Result**
```text
email | copies
ravi@corp.in | 2
```

### 8. Delete duplicates, keep the lowest id

```sql
DELETE FROM employees
WHERE id NOT IN (SELECT MIN(id) FROM employees GROUP BY email);

SELECT COUNT(*) AS remaining FROM employees;
```

**Result**
```text
remaining
8
```

* MySQL refuses a subquery on the table being deleted from; wrap it: `... NOT IN (SELECT id FROM (SELECT MIN(id) AS id FROM employees GROUP BY email) keep)`.

### 12. Salary bands with `CASE`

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
```text
band | employees
A | 2
B | 3
C | 4
```

## Interview Questions

### Q: Second and N-th highest salary.

Not answered yet.

### Q: Duplicate emails, and deleting duplicates while keeping the lowest id.

Not answered yet.

### Q: Highest-paid employee and top two earners per department.

Not answered yet.

### Q: Employees without a department and departments without employees.

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [SQL index](README.md)
* Previous: [CTEs and Recursive Queries](06_CTEs_and_Recursion.md)
* Next: [DDL, Constraints, Indexes and Transactions](08_DDL_Constraints_Transactions.md)

## Sources

PostgreSQL documentation, part II (The SQL Language); SQLite documentation for what the checker runs. SQLite and PostgreSQL docs.
