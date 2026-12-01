# SQL

Writing queries on the spot. Every query runs against the shared schema below (the first `sql` block of this README); every `sql` block in a topic page is a query and must be followed by a `**Result**` block holding SQLite's real output. Do not put a schema in a topic page, and `tools/verify` re-runs them all in CI (`python tools/verify/verify.py SQL`).

**Status** is `Stub` (outline, plus any material migrated from the old single page), `Draft` (written in full, not yet reviewed) or `Reviewed` (checked and rewritten in the author's own words). Every note follows [the concept template](../../LeetcodeTemplates/ConceptTemplate.md).

## Topics

| # | Topic | Status | Asked by |
|---|---|---|---|
| 01 | [Logical Execution Order and NULLs](01_Execution_Order_and_NULLs.md) | Draft | both |
| 02 | [Joins](02_Joins.md) | Draft | service |
| 03 | [Aggregation, GROUP BY and HAVING](03_Aggregation.md) | Draft | service |
| 04 | [Subqueries and EXISTS](04_Subqueries_and_EXISTS.md) | Draft | both |
| 05 | [Window Functions](05_Window_Functions.md) | Draft | both |
| 06 | [CTEs and Recursive Queries](06_CTEs_and_Recursion.md) | Draft | product |
| 07 | [Classic Interview Problems](07_Classic_Problems.md) | Draft | service |
| 08 | [DDL, Constraints, Indexes and Transactions](08_DDL_Constraints_Transactions.md) | Draft | service |

## Sample Schema

Every query in this folder runs against this schema. Every query below runs against it. The **Result** under each query is the real output from SQLite, and `tools/verify` re-runs every query in CI, so the results cannot drift. The syntax is standard SQL that also runs on MySQL 8 and PostgreSQL unless a note says otherwise.

```sql
CREATE TABLE departments (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE employees (
    id           INTEGER PRIMARY KEY,
    name         TEXT    NOT NULL,
    email        TEXT    NOT NULL,
    dept_id      INTEGER REFERENCES departments(id),
    manager_id   INTEGER REFERENCES employees(id),
    salary       INTEGER NOT NULL,
    joining_date TEXT    NOT NULL
);

INSERT INTO departments VALUES (1, 'Engineering'), (2, 'Sales'), (3, 'HR'), (4, 'Research');

INSERT INTO employees VALUES
    (1, 'Asha',   'asha@corp.in',   1, NULL, 150000, '2019-04-01'),
    (2, 'Ravi',   'ravi@corp.in',   1, 1,     90000, '2021-07-15'),
    (3, 'Meera',  'meera@corp.in',  1, 1,    160000, '2020-01-10'),
    (4, 'Kiran',  'kiran@corp.in',  2, NULL, 110000, '2018-11-20'),
    (5, 'Neha',   'neha@corp.in',   2, 4,     75000, '2023-02-01'),
    (6, 'Arjun',  'arjun@corp.in',  2, 4,     75000, '2022-09-30'),
    (7, 'Divya',  'divya@corp.in',  3, NULL,  60000, '2024-03-18'),
    (8, 'Ravi K', 'ravi@corp.in',   1, 1,     90000, '2024-06-01'),
    (9, 'Sam',    'sam@corp.in',    NULL, NULL, 50000, '2025-01-05');
```
