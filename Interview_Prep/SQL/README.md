# SQL

Writing queries on the spot. Every query runs against the shared schema below (the first `sql` block of this README); every `sql` block in a topic page is a query and must be followed by a `**Result**` Markdown table holding SQLite's real output. Do not put a schema in a topic page, and `tools/verify` re-runs them all in CI (`python tools/verify/verify.py SQL`).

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
| 09 | [SQL Basics: Command Families, Filters and Set Operators](09_Basics_Filters_and_Set_Operators.md) | Draft | service |
| 10 | [Built-in Functions and Dialect Differences](10_Functions_and_Dialects.md) | Draft | service |
| 11 | [Support and Troubleshooting Queries](11_Support_Troubleshooting.md) | Draft | service |
| 12 | [Changing Data Safely, Errors and Slow Queries](12_Safe_Changes_and_Errors.md) | Draft | service |

Reading order for support, operations and analyst roles, where the interview asks for basic SQL: 09, 10, 01, 02, 03,
04, 07, 11, 12, then 08. Of 05, the ranking functions are enough; 06 is rarely asked.

## Sample Schema

Every query in this folder runs against this schema. The **Result** under each query is the real output from SQLite, and `tools/verify` re-runs every query in CI, so the results cannot drift. The syntax is standard SQL that also runs on MySQL 8 and PostgreSQL unless a note says otherwise.

The first two tables (`departments`, `employees`) carry the classic interview questions. The last three model a
customer-support desk for a lender: `customers` (one name typed with a lowercase letter and a trailing space, one
missing phone, one missing email), `payments` (a failure retried, a double debit, payments stuck in `PENDING`) and
`tickets` (priorities P1 to P4, some unassigned). Queries that need the current time use the fixed timestamp
`'2025-03-10 18:00:00'` so their results never change.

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

CREATE TABLE customers (
    id    INTEGER PRIMARY KEY,
    name  TEXT NOT NULL,
    phone TEXT,
    city  TEXT NOT NULL,
    email TEXT
);

CREATE TABLE payments (
    id          INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    amount      INTEGER NOT NULL,
    status      TEXT    NOT NULL CHECK (status IN ('SUCCESS', 'FAILED', 'PENDING')),
    ref_no      TEXT,
    paid_at     TEXT    NOT NULL
);

CREATE TABLE tickets (
    id          INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    assignee_id INTEGER REFERENCES employees(id),
    category    TEXT    NOT NULL,
    priority    TEXT    NOT NULL CHECK (priority IN ('P1', 'P2', 'P3', 'P4')),
    status      TEXT    NOT NULL CHECK (status IN ('Open', 'In Progress', 'Resolved', 'Closed')),
    opened_at   TEXT    NOT NULL,
    resolved_at TEXT
);

INSERT INTO customers VALUES
    (1, 'Aarav Shah',   '9876543210', 'Pune',      'aarav@mail.com'),
    (2, 'Priya Nair',   '9822011122', 'Mumbai',    'priya.nair@mail.com'),
    (3, 'Imran Khan',   '9890012345', 'Pune',      NULL),
    (4, 'Sneha Patil',  NULL,         'Nashik',    'sneha@corp.in'),
    (5, 'rohan mehta ', '9811122233', 'Pune',      'rohan@mail.com'),
    (6, 'Kavya Iyer',   '9765432100', 'Bengaluru', 'kavya@mail.com');

INSERT INTO payments VALUES
    (1,  1, 4500, 'SUCCESS', 'UTR1001', '2025-03-01 10:15:00'),
    (2,  2, 7200, 'FAILED',  'UTR1002', '2025-03-02 09:00:00'),
    (3,  2, 7200, 'SUCCESS', 'UTR1003', '2025-03-02 09:20:00'),
    (4,  3, 3100, 'PENDING', 'UTR1004', '2025-03-08 14:05:00'),
    (5,  4, 5600, 'SUCCESS', 'UTR1005', '2025-03-05 11:30:00'),
    (6,  4, 5600, 'SUCCESS', 'UTR1006', '2025-03-05 11:31:00'),
    (7,  5, 2500, 'FAILED',  NULL,      '2025-03-09 20:45:00'),
    (8,  1, 4500, 'SUCCESS', 'UTR1008', '2025-02-01 10:05:00'),
    (9,  3, 3100, 'SUCCESS', 'UTR1009', '2025-02-08 13:00:00'),
    (10, 5, 2500, 'PENDING', 'UTR1010', '2025-03-10 09:30:00');

INSERT INTO tickets VALUES
    (1, 2, 2,    'Payment',   'P2', 'Resolved',    '2025-03-02 10:00:00', '2025-03-02 15:30:00'),
    (2, 3, 5,    'Payment',   'P1', 'Open',        '2025-03-09 09:00:00', NULL),
    (3, 4, 6,    'Payment',   'P1', 'In Progress', '2025-03-06 10:00:00', NULL),
    (4, 1, 2,    'Login',     'P3', 'Closed',      '2025-02-20 11:00:00', '2025-02-21 10:00:00'),
    (5, 5, NULL, 'Statement', 'P4', 'Open',        '2025-03-10 12:00:00', NULL),
    (6, 2, 5,    'KYC',       'P3', 'Resolved',    '2025-03-01 09:30:00', '2025-03-05 17:00:00'),
    (7, 1, NULL, 'Login',     'P2', 'Open',        '2025-03-10 08:00:00', NULL),
    (8, 3, 6,    'Statement', 'P4', 'Closed',      '2025-02-25 16:00:00', '2025-02-26 10:00:00');
```

## Practice on LeetCode

LeetCode's free [Top SQL 50](https://leetcode.com/studyplan/top-sql-50/) study plan plus seven classic database
problems have their own notes in [SQL_Problems](../../SQL_Problems/README.md): each one solved in MySQL,
PostgreSQL, SQL Server, Oracle and Pandas, checked on all five, with a link back to the page here that teaches its
pattern. For a support or fresher interview, start with [1757](../../SQL_Problems/1757.Recyclable_and_Low_Fat_Products.md), [584](../../SQL_Problems/584.Find_Customer_Referee.md), [595](../../SQL_Problems/595.Big_Countries.md), [1683](../../SQL_Problems/1683.Invalid_Tweets.md), [175](../../SQL_Problems/175.Combine_Two_Tables.md), [181](../../SQL_Problems/181.Employees_Earning_More_Than_Their_Managers.md), [183](../../SQL_Problems/183.Customers_Who_Never_Order.md), [182](../../SQL_Problems/182.Duplicate_Emails.md), [176](../../SQL_Problems/176.Second_Highest_Salary.md), [196](../../SQL_Problems/196.Delete_Duplicate_Emails.md), [1667](../../SQL_Problems/1667.Fix_Names_in_a_Table.md), [1527](../../SQL_Problems/1527.Patients_With_a_Condition.md), [197](../../SQL_Problems/197.Rising_Temperature.md), [1141](../../SQL_Problems/1141.User_Activity_for_the_Past_30_Days_I.md).
