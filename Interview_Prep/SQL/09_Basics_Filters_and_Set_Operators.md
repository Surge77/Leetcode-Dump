# SQL Basics: Command Families, Filters and Set Operators

**Subject:** SQL · **Status:** Draft · **Asked by:** service

## One-Minute Answer

SQL statements fall into five families. **DDL** defines structure (`CREATE`, `ALTER`, `DROP`, `TRUNCATE`, `RENAME`),
**DML** changes rows (`INSERT`, `UPDATE`, `DELETE`, `MERGE`), **DQL** reads them (`SELECT`), **DCL** controls access
(`GRANT`, `REVOKE`) and **TCL** groups changes into transactions (`COMMIT`, `ROLLBACK`, `SAVEPOINT`). Fresher and
support interviews then test whether a `SELECT` filters correctly: `IN` for a list, `BETWEEN` for an inclusive
range, `LIKE` with `%` (any run of characters) and `_` (exactly one character), `IS NULL` for missing values,
parentheses because `AND` binds tighter than `OR`, `ORDER BY` for the sort and a row limit that each database spells
differently. Set operators stack two results with the same columns: `UNION` removes duplicate rows, `UNION ALL`
keeps them (and skips the sort, so it is cheaper), `INTERSECT` keeps rows in both, and `EXCEPT` (Oracle: `MINUS`)
keeps rows of the first result that the second lacks.

## Core Idea

| Family | Commands | Transaction behaviour |
|---|---|---|
| DDL | `CREATE`, `ALTER`, `DROP`, `TRUNCATE`, `RENAME` | Implicit commit in Oracle and MySQL; transactional in PostgreSQL, SQL Server and SQLite |
| DML | `INSERT`, `UPDATE`, `DELETE`, `MERGE` | Needs `COMMIT` unless autocommit is on (MySQL's default) |
| DQL | `SELECT` (some textbooks file it under DML) | Reads only |
| DCL | `GRANT`, `REVOKE` | Changes who may run what |
| TCL | `COMMIT`, `ROLLBACK`, `SAVEPOINT`, `ROLLBACK TO` | Ends or partly undoes a transaction |

| Filter | Meaning | Trap |
|---|---|---|
| `col IN ('a', 'b')` | Equals any item | `NOT IN` with a `NULL` in the list returns nothing ([NULLs](01_Execution_Order_and_NULLs.md)) |
| `col BETWEEN x AND y` | `x <= col AND col <= y`, both ends included | A date-only upper bound cuts off that day's timestamps |
| `col LIKE 'P%'`, `'_a%'` | `%` any run, `_` one character | Case sensitivity depends on the database |
| `col IS NULL` | Value missing | `col = NULL` is never true |
| `a OR b AND c` | Read as `a OR (b AND c)` | Add parentheses |

The queries use the support tables of [the SQL index](README.md): `customers`, `payments` and `tickets`.

## Details

### `BETWEEN` on timestamps

Payments from 1 to 5 March, written the obvious way:

```sql
SELECT id, paid_at
FROM payments
WHERE paid_at BETWEEN '2025-03-01' AND '2025-03-05'
ORDER BY id;
```

**Result**

| id  | paid_at             |
| --- | ------------------- |
| 1   | 2025-03-01 10:15:00 |
| 2   | 2025-03-02 09:00:00 |
| 3   | 2025-03-02 09:20:00 |

Payments 5 and 6 were made on 5 March at 11:30, which is later than `'2025-03-05'` (midnight), so `BETWEEN` drops
them. A half-open range includes the whole last day and works the same for `DATE`, `DATETIME` and `TIMESTAMP`:

```sql
SELECT id, paid_at
FROM payments
WHERE paid_at >= '2025-03-01' AND paid_at < '2025-03-06'
ORDER BY id;
```

**Result**

| id  | paid_at             |
| --- | ------------------- |
| 1   | 2025-03-01 10:15:00 |
| 2   | 2025-03-02 09:00:00 |
| 3   | 2025-03-02 09:20:00 |
| 5   | 2025-03-05 11:30:00 |
| 6   | 2025-03-05 11:31:00 |

### `LIKE` patterns

```sql
SELECT id, name, email
FROM customers
WHERE email LIKE '%@mail.com' AND name LIKE '_a%'
ORDER BY id;
```

**Result**

| id  | name       | email          |
| --- | ---------- | -------------- |
| 1   | Aarav Shah | aarav@mail.com |
| 6   | Kavya Iyer | kavya@mail.com |

`'_a%'` means "any one character, then `a`, then anything". SQLite, and MySQL and SQL Server with their default
collations, compare `LIKE` case-insensitively; Oracle and PostgreSQL are case-sensitive (PostgreSQL adds `ILIKE`). To match a literal `%` or
`_`, escape it: `LIKE '%50\%%' ESCAPE '\'`.

### `AND` before `OR`

The request: open or in-progress tickets that are P1.

```sql
SELECT id, priority, status
FROM tickets
WHERE status = 'Open' OR status = 'In Progress' AND priority = 'P1'
ORDER BY id;
```

**Result**

| id  | priority | status      |
| --- | -------- | ----------- |
| 2   | P1       | Open        |
| 3   | P1       | In Progress |
| 5   | P4       | Open        |
| 7   | P2       | Open        |

`AND` is evaluated first, so this returns every open ticket plus in-progress P1s, including P2 and P4 tickets.
Parentheses, or `IN`, say what was meant:

```sql
SELECT id, priority, status
FROM tickets
WHERE status IN ('Open', 'In Progress') AND priority = 'P1'
ORDER BY id;
```

**Result**

| id  | priority | status      |
| --- | -------- | ----------- |
| 2   | P1       | Open        |
| 3   | P1       | In Progress |

### Sorting by several keys and keeping the first rows

The work queue: unresolved tickets, highest priority first, oldest first within a priority.

```sql
SELECT id, priority, opened_at
FROM tickets
WHERE status IN ('Open', 'In Progress')
ORDER BY priority, opened_at
LIMIT 3;
```

**Result**

| id  | priority | opened_at           |
| --- | -------- | ------------------- |
| 3   | P1       | 2025-03-06 10:00:00 |
| 2   | P1       | 2025-03-09 09:00:00 |
| 7   | P2       | 2025-03-10 08:00:00 |

| Database | First three rows |
|---|---|
| MySQL, PostgreSQL, SQLite | `... ORDER BY priority LIMIT 3` |
| SQL Server | `SELECT TOP 3 ... ORDER BY priority` or `ORDER BY priority OFFSET 0 ROWS FETCH NEXT 3 ROWS ONLY` |
| Oracle 12c and later, PostgreSQL | `... ORDER BY priority FETCH FIRST 3 ROWS ONLY` |
| Oracle before 12c | `SELECT * FROM (SELECT ... ORDER BY priority) WHERE ROWNUM <= 3` |

`ROWNUM` is assigned before `ORDER BY` runs, so `WHERE ROWNUM <= 3 ORDER BY ...` returns three arbitrary rows
sorted, not the top three; sort in a subquery first. `NULL`s sort first in ascending order in MySQL, SQL Server and
SQLite, and last in Oracle and PostgreSQL; write `NULLS FIRST` or `NULLS LAST` where it is supported.

### `UNION`, `UNION ALL`, `INTERSECT` and `EXCEPT`

Customers who need attention: a failed payment, or an open ticket.

```sql
SELECT customer_id FROM payments WHERE status = 'FAILED'
UNION
SELECT customer_id FROM tickets WHERE status = 'Open'
ORDER BY customer_id;
```

**Result**

| customer_id |
| ----------- |
| 1           |
| 2           |
| 3           |
| 5           |

Swap in `UNION ALL` and customer 5 appears twice (1, 2, 3, 5, 5), because it is in both lists. `INTERSECT` keeps
only the customers in both lists (5). `EXCEPT` keeps those with a failed payment but no open ticket; Oracle
spells it `MINUS`:

```sql
SELECT customer_id FROM payments WHERE status = 'FAILED'
EXCEPT
SELECT customer_id FROM tickets WHERE status = 'Open';
```

**Result**

| customer_id |
| ----------- |
| 2           |

Each branch must return the same number of columns with compatible types, the column names come from the first
branch, and `ORDER BY` appears once, after the last branch. MySQL supports `INTERSECT` and `EXCEPT` from 8.0.31.

### Savepoints and permissions

`ROLLBACK` undoes a whole transaction; a savepoint undoes only the part after it:

```sql
BEGIN;
UPDATE tickets SET status = 'Closed' WHERE id = 1;
SAVEPOINT before_bulk;
UPDATE tickets SET status = 'Closed' WHERE status = 'Resolved';
ROLLBACK TO before_bulk;
COMMIT;
SELECT id, status FROM tickets WHERE id IN (1, 6) ORDER BY id;
```

**Result**

| id  | status   |
| --- | -------- |
| 1   | Closed   |
| 6   | Resolved |

Ticket 1 keeps the change made before the savepoint; ticket 6 is back to `Resolved`. DCL is not available in
SQLite; in PostgreSQL, Oracle and MySQL a read-only support login is created along these lines:

```postgresql
GRANT SELECT ON customers, payments, tickets TO support_readonly;
REVOKE SELECT ON customers FROM support_readonly;
```

## Interview Questions

### Q: What are DDL, DML, DCL, TCL and DQL? Give examples.

DDL changes structure (`CREATE TABLE`, `ALTER TABLE`, `DROP`, `TRUNCATE`), DML changes rows (`INSERT`, `UPDATE`,
`DELETE`, `MERGE`), DQL reads (`SELECT`), DCL grants and revokes permissions, and TCL ends or partly undoes a
transaction (`COMMIT`, `ROLLBACK`, `SAVEPOINT`). Add the practical difference: DDL commits implicitly in Oracle and
MySQL, so a `DROP` cannot be rolled back there, while DML waits for `COMMIT` unless autocommit is on.

*Follow-ups:* is `TRUNCATE` DDL or DML (DDL: it deallocates pages instead of deleting row by row, see
[DDL and transactions](08_DDL_Constraints_Transactions.md)); is `SELECT` DML (textbooks differ; say DQL and move on).

### Q: UNION vs UNION ALL?

Both stack two results with matching columns. `UNION` removes duplicate rows, which costs a sort or hash over the
whole result; `UNION ALL` keeps every row and is faster. Use `UNION ALL` when the branches cannot overlap or when
duplicates matter (counting), and `UNION` when you need a distinct list.

*Follow-ups:* `INTERSECT` and `EXCEPT`/`MINUS`; where `ORDER BY` goes (once, at the end); what happens when the
column counts differ (an error).

### Q: Is BETWEEN inclusive, and what goes wrong with BETWEEN on timestamps?

It includes both ends. On a timestamp column, `BETWEEN '2025-03-01' AND '2025-03-05'` stops at midnight at the start
of 5 March, so the rest of that day is missed. Use `>= start AND < day after end`.

*Follow-ups:* `NOT BETWEEN` excludes both ends; `BETWEEN 10 AND 1` returns nothing because the bounds are reversed.

### Q: How do you fetch only the first N rows in MySQL, SQL Server and Oracle?

`LIMIT n` in MySQL and PostgreSQL, `TOP n` in SQL Server, `FETCH FIRST n ROWS ONLY` in Oracle 12c and later, and
`ROWNUM <= n` around an ordered subquery in older Oracle. Always pair it with `ORDER BY`, or "first" is arbitrary.

*Follow-ups:* pagination (`LIMIT 10 OFFSET 20`, `OFFSET 20 ROWS FETCH NEXT 10 ROWS ONLY`); why a large `OFFSET` is
slow (every skipped row is still read).

## Gotchas

* `AND` binds tighter than `OR`: put parentheses around every `OR` group.
* Oracle's `ROWNUM` is applied before `ORDER BY`; sort in a subquery first.
* MySQL runs with autocommit on, so an `UPDATE` typed into the client is permanent unless you `START TRANSACTION`
  first; Oracle tools usually leave it off, so an uncommitted change holds its locks until you commit.

## Where I Used It

Not used in a project yet as a standalone exercise.

## Related

* [SQL index](README.md)
* Previous: [DDL, Constraints, Indexes and Transactions](08_DDL_Constraints_Transactions.md)
* Next: [Built-in Functions and Dialect Differences](10_Functions_and_Dialects.md)
* [Logical Execution Order and NULLs](01_Execution_Order_and_NULLs.md)

## Sources

PostgreSQL documentation, ch. 7 (Queries: "Combining Queries", "LIMIT and OFFSET"), section 9.7.1 (`LIKE`) and
`SELECT` (`FETCH FIRST`). Oracle Database SQL Language Reference, "ROWNUM Pseudocolumn", "row_limiting_clause" and
"The UNION [ALL], INTERSECT, MINUS Operators". Microsoft Learn, "TOP (Transact-SQL)" and "SELECT - ORDER BY Clause
(OFFSET FETCH)". MySQL 8.0 Reference Manual, "Statements That Cause an Implicit Commit", "INTERSECT Clause" and
"EXCEPT Clause". SQLite documentation, "SAVEPOINT".
