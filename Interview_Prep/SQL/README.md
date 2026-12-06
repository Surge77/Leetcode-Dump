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
problems, grouped by the page that teaches the pattern. LeetCode accepts MySQL, Oracle, SQL Server and PostgreSQL:
solve in MySQL first, then switch to the dialect the employer uses and redo the problems that need `LIMIT`, dates or
string functions. Problems marked (classic) are not in the study plan. For a support or fresher interview, start
with 1757, 584, 595, 1683, 175, 181, 183, 182, 176, 196, 1667, 1527, 197 and 1141.

**Basics and filters** ([01](01_Execution_Order_and_NULLs.md), [09](09_Basics_Filters_and_Set_Operators.md))

* [1757. Recyclable and Low Fat Products](https://leetcode.com/problems/recyclable-and-low-fat-products/)
* [584. Find Customer Referee](https://leetcode.com/problems/find-customer-referee/)
* [595. Big Countries](https://leetcode.com/problems/big-countries/)
* [1148. Article Views I](https://leetcode.com/problems/article-views-i/)
* [1683. Invalid Tweets](https://leetcode.com/problems/invalid-tweets/)
* [620. Not Boring Movies](https://leetcode.com/problems/not-boring-movies/)
* [610. Triangle Judgement](https://leetcode.com/problems/triangle-judgement/)

**Joins** ([02](02_Joins.md))

* [175. Combine Two Tables](https://leetcode.com/problems/combine-two-tables/) (classic)
* [181. Employees Earning More Than Their Managers](https://leetcode.com/problems/employees-earning-more-than-their-managers/) (classic)
* [183. Customers Who Never Order](https://leetcode.com/problems/customers-who-never-order/) (classic)
* [1378. Replace Employee ID With The Unique Identifier](https://leetcode.com/problems/replace-employee-id-with-the-unique-identifier/)
* [1068. Product Sales Analysis I](https://leetcode.com/problems/product-sales-analysis-i/)
* [1581. Customer Who Visited but Did Not Make Any Transactions](https://leetcode.com/problems/customer-who-visited-but-did-not-make-any-transactions/)
* [197. Rising Temperature](https://leetcode.com/problems/rising-temperature/)
* [1661. Average Time of Process per Machine](https://leetcode.com/problems/average-time-of-process-per-machine/)
* [577. Employee Bonus](https://leetcode.com/problems/employee-bonus/)
* [1280. Students and Examinations](https://leetcode.com/problems/students-and-examinations/)
* [570. Managers with at Least 5 Direct Reports](https://leetcode.com/problems/managers-with-at-least-5-direct-reports/)
* [1731. The Number of Employees Which Report to Each Employee](https://leetcode.com/problems/the-number-of-employees-which-report-to-each-employee/)
* [1789. Primary Department for Each Employee](https://leetcode.com/problems/primary-department-for-each-employee/)

**Aggregation, GROUP BY and HAVING** ([03](03_Aggregation.md))

* [1251. Average Selling Price](https://leetcode.com/problems/average-selling-price/)
* [1075. Project Employees I](https://leetcode.com/problems/project-employees-i/)
* [1633. Percentage of Users Attended a Contest](https://leetcode.com/problems/percentage-of-users-attended-a-contest/)
* [1211. Queries Quality and Percentage](https://leetcode.com/problems/queries-quality-and-percentage/)
* [1193. Monthly Transactions I](https://leetcode.com/problems/monthly-transactions-i/)
* [2356. Number of Unique Subjects Taught by Each Teacher](https://leetcode.com/problems/number-of-unique-subjects-taught-by-each-teacher/)
* [1141. User Activity for the Past 30 Days I](https://leetcode.com/problems/user-activity-for-the-past-30-days-i/)
* [596. Classes With at Least 5 Students](https://leetcode.com/problems/classes-with-at-least-5-students/)
* [1729. Find Followers Count](https://leetcode.com/problems/find-followers-count/)
* [619. Biggest Single Number](https://leetcode.com/problems/biggest-single-number/)
* [1045. Customers Who Bought All Products](https://leetcode.com/problems/customers-who-bought-all-products/)
* [1907. Count Salary Categories](https://leetcode.com/problems/count-salary-categories/)
* [1934. Confirmation Rate](https://leetcode.com/problems/confirmation-rate/)

**Subqueries and EXISTS** ([04](04_Subqueries_and_EXISTS.md))

* [176. Second Highest Salary](https://leetcode.com/problems/second-highest-salary/)
* [1978. Employees Whose Manager Left the Company](https://leetcode.com/problems/employees-whose-manager-left-the-company/)
* [1174. Immediate Food Delivery II](https://leetcode.com/problems/immediate-food-delivery-ii/)
* [550. Game Play Analysis IV](https://leetcode.com/problems/game-play-analysis-iv/)
* [585. Investments in 2016](https://leetcode.com/problems/investments-in-2016/)
* [1070. Product Sales Analysis III](https://leetcode.com/problems/product-sales-analysis-iii/)
* [1164. Product Price at a Given Date](https://leetcode.com/problems/product-price-at-a-given-date/)

**Window functions** ([05](05_Window_Functions.md))

* [177. Nth Highest Salary](https://leetcode.com/problems/nth-highest-salary/) (classic)
* [178. Rank Scores](https://leetcode.com/problems/rank-scores/) (classic)
* [180. Consecutive Numbers](https://leetcode.com/problems/consecutive-numbers/)
* [185. Department Top Three Salaries](https://leetcode.com/problems/department-top-three-salaries/)
* [626. Exchange Seats](https://leetcode.com/problems/exchange-seats/)
* [1204. Last Person to Fit in the Bus](https://leetcode.com/problems/last-person-to-fit-in-the-bus/)
* [1321. Restaurant Growth](https://leetcode.com/problems/restaurant-growth/)

**Classic problems** ([07](07_Classic_Problems.md))

* [182. Duplicate Emails](https://leetcode.com/problems/duplicate-emails/) (classic)
* [184. Department Highest Salary](https://leetcode.com/problems/department-highest-salary/) (classic)
* [196. Delete Duplicate Emails](https://leetcode.com/problems/delete-duplicate-emails/)
* [602. Friend Requests II: Who Has the Most Friends](https://leetcode.com/problems/friend-requests-ii-who-has-the-most-friends/)
* [1341. Movie Rating](https://leetcode.com/problems/movie-rating/)

**String and date functions** ([10](10_Functions_and_Dialects.md))

* [1667. Fix Names in a Table](https://leetcode.com/problems/fix-names-in-a-table/)
* [1527. Patients With a Condition](https://leetcode.com/problems/patients-with-a-condition/)
* [1484. Group Sold Products By The Date](https://leetcode.com/problems/group-sold-products-by-the-date/)
* [1327. List the Products Ordered in a Period](https://leetcode.com/problems/list-the-products-ordered-in-a-period/)
* [1517. Find Users With Valid E-Mails](https://leetcode.com/problems/find-users-with-valid-e-mails/)
