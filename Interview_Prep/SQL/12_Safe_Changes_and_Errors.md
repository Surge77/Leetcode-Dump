# Changing Data Safely, Errors and Slow Queries

**Subject:** SQL · **Status:** Draft · **Asked by:** service

## One-Minute Answer

A data fix in production follows a fixed routine: get approval, look at the real values first, run the change's
`WHERE` as a `SELECT` and note the row count, copy the affected rows to a backup, then `BEGIN`, run the `UPDATE` or
`DELETE` keyed on the primary key plus a guard on the old value, compare the rows-affected count with the count you
noted, verify with a `SELECT`, and only then `COMMIT`; any surprise means `ROLLBACK`. When something fails, the
error code says which rule was broken (a duplicate key, a missing parent row, a required value left empty, a
deadlock), which tells you what to check before escalating. When a query is slow, read its execution plan, look for
a full scan or a lock wait, and hand the evidence to the DBA rather than changing indexes yourself.

## Core Idea

| Step | Command | Why |
|---|---|---|
| 1. Look at real values | `SELECT status, COUNT(*) ... GROUP BY status` | Status text may differ from what you assume |
| 2. Preview the change | The `UPDATE`'s `WHERE`, as a `SELECT` | Shows exactly which rows will change, and how many |
| 3. Back up those rows | `CREATE TABLE ... AS SELECT` | Lets you restore the old values |
| 4. Change inside a transaction | `BEGIN; UPDATE ... WHERE id = ? AND status = ?` | The guard makes a repeated run harmless |
| 5. Check rows affected | The count the client prints | Must equal step 2's count |
| 6. Verify, then finish | `SELECT`, then `COMMIT` or `ROLLBACK` | Nothing is permanent until `COMMIT` |
| 7. Record it | Ticket note: query, row count, time | The next person can audit or undo it |

The queries use the support tables in [the SQL index](README.md).

## Details

### Look at the real values first

```sql
SELECT status, COUNT(*) AS tickets
FROM tickets
GROUP BY status
ORDER BY status;
```

**Result**

| status      | tickets |
| ----------- | ------- |
| Closed      | 2       |
| In Progress | 1       |
| Open        | 3       |
| Resolved    | 2       |

A filter on `'resolved'` or `'In progress'` would match nothing in a case-sensitive database; copy the values
exactly as stored.

### Back up the rows you will change

```sql
CREATE TABLE tickets_backup AS SELECT * FROM tickets WHERE id = 3;
SELECT id, status, resolved_at FROM tickets_backup;
```

**Result**

| id  | status      | resolved_at |
| --- | ----------- | ----------- |
| 3   | In Progress | NULL        |

`CREATE TABLE ... AS SELECT` works in Oracle, MySQL, PostgreSQL and SQLite; SQL Server writes `SELECT * INTO
tickets_backup FROM tickets WHERE id = 3`. In Oracle and MySQL, `CREATE TABLE` commits any open transaction, so take
the backup before `BEGIN`.

### A guarded update

The refund for ticket 3 is done and the ticket must be marked resolved:

```sql
BEGIN;
UPDATE tickets
SET status = 'Resolved', resolved_at = '2025-03-10 18:00:00'
WHERE id = 3 AND status = 'In Progress';
COMMIT;
SELECT id, status, resolved_at FROM tickets WHERE id = 3;
```

**Result**

| id  | status   | resolved_at         |
| --- | -------- | ------------------- |
| 3   | Resolved | 2025-03-10 18:00:00 |

The extra `status = 'In Progress'` guard makes a repeated run change nothing. Before `COMMIT`, read the rows-affected
count the client prints: 1 is expected; 0 means the row was not in the state you assumed, and anything larger means
the `WHERE` is wrong, so `ROLLBACK`.

### Forgetting the `WHERE`

```sql
BEGIN;
UPDATE tickets SET status = 'Resolved';
SELECT COUNT(*) AS now_resolved FROM tickets WHERE status = 'Resolved';
```

**Result**

| now_resolved |
| ------------ |
| 8            |

Eight rows instead of one: this is the moment to `ROLLBACK`. MySQL's safe-updates mode (`SET SQL_SAFE_UPDATES = 1`,
on by default in MySQL Workbench) refuses an `UPDATE` or `DELETE` whose `WHERE` does not use a key. In most
companies a support login is read-only and data fixes go through a reviewed change request; say so in an interview.

### Reading error messages

| Error (Oracle / MySQL / PostgreSQL) | Meaning | First check |
|---|---|---|
| ORA-00001 / 1062 / 23505 | Unique key would be duplicated | Does the record already exist? Was a request retried? |
| ORA-02291 / 1452 / 23503 | Child row points to a parent that does not exist | Wrong id, or the parent was never created |
| ORA-01400 / 1048 / 23502 | A required column is `NULL` | Which input field arrived empty |
| ORA-00060 / 1213 / 40P01 | Deadlock; one transaction was rolled back | Retry; report it if it recurs |
| ORA-00942 / 1146 / 42P01 | Table or view not found | Schema prefix, synonym, permissions |
| ORA-00904 / 1054 / 42703 | Unknown column | Spelling, alias used in `WHERE` |
| ORA-01017 / 1045 / 28P01 | Login rejected | Credentials, locked or expired account |
| ORA-01722 (Oracle) | Text could not be converted to a number | A number column compared with a quoted value, or bad data |

Copy the full message, the time and the user's action into the ticket; the code alone rarely identifies the row.

### When a query is slow

Look at the plan (`EXPLAIN` in MySQL and PostgreSQL, `EXPLAIN PLAN FOR` then `DBMS_XPLAN.DISPLAY` in Oracle, the
execution plan in SQL Server Management Studio) and check for a full scan of a large table. Usual causes: no index on
the filter or join column, a function wrapped around an indexed column, a leading `%` in `LIKE`, `SELECT *` pulling
wide rows, or the query waiting on a lock held by another session. Gather the evidence and escalate to the DBA;
creating indexes on a production table is a change, not a support fix.

## Interview Questions

### Q: You must correct one wrong record in production. What are your steps?

Get approval or a change request, run the `WHERE` as a `SELECT` and note the row count, back up those rows, `BEGIN`,
run the `UPDATE` with the primary key plus a guard on the old value, check that rows affected matches, verify with a
`SELECT`, `COMMIT`, and record it in the ticket. If anything differs, `ROLLBACK`.

*Follow-ups:* what if autocommit is on (MySQL's default: run `START TRANSACTION` first); why the guard matters (a
second run, or someone else changing the row first).

### Q: A form fails with "ORA-00001: unique constraint violated" (MySQL: "Duplicate entry"). What does it mean?

The insert would create a second row with a value that must be unique, such as a customer's PAN or a request id.
Look up the existing row with that value: usually the record was already created (a double click or a retried
request), or two customers were given the same identifier. Report which one it is, with the value and time.

*Follow-ups:* why the database enforces it rather than the application (two requests at once can both pass an
application check); how an idempotency key turns a retry into a no-op.

### Q: What is autocommit, and why does it matter when you run an UPDATE by hand?

With autocommit on, every statement commits as soon as it finishes, so there is no chance to check and roll back.
MySQL clients start with it on; Oracle's SQL Developer and SQL*Plus start with it off, which means an uncommitted
change keeps its row locks and blocks other sessions until you `COMMIT` or `ROLLBACK`.

*Follow-ups:* what happens to an open transaction when the session disconnects (the database rolls it back; SQL*Plus
commits on a normal `EXIT` by default); why long open transactions cause lock waits.

### Q: A report that took seconds now takes minutes. What do you check?

Whether data volume grew, the execution plan for a full scan, a missing or unusable index (functions on columns,
leading wildcards, type mismatches), blocking locks from another session, and whether the report runs on the
production primary instead of a reporting replica. Collect the query, the plan and timings, then escalate.

*Follow-ups:* what an index costs (slower writes, more storage); why `COUNT(*)` on a huge table is slow.

## Gotchas

* Never run `UPDATE` or `DELETE` without first running its `WHERE` as a `SELECT`.
* In Oracle and MySQL, DDL such as `CREATE TABLE` commits the open transaction; back up before `BEGIN`.
* An open transaction holds its locks: finish it promptly instead of leaving a session idle mid-change.
* `DELETE` can be rolled back; `TRUNCATE` and `DROP` cannot in Oracle and MySQL.

## Where I Used It

Not used in a project yet as a standalone exercise.

## Related

* [SQL index](README.md)
* Previous: [Support and Troubleshooting Queries](11_Support_Troubleshooting.md)
* [DDL, Constraints, Indexes and Transactions](08_DDL_Constraints_Transactions.md)
* [DBMS: Indexing](../DBMS/07_Indexing.md)

## Sources

Oracle Database Error Messages reference (ORA-00001, ORA-02291, ORA-01400, ORA-00060, ORA-00942, ORA-00904,
ORA-01017, ORA-01722) and SQL*Plus User's Guide (`SET AUTOCOMMIT`, `EXITCOMMIT`). MySQL 8.0 Reference Manual,
"Server Error Message Reference", "EXPLAIN Statement", "Using Safe-Updates Mode" and "autocommit". PostgreSQL
documentation, Appendix A (Error Codes), section 14.1 (Using EXPLAIN) and `CREATE TABLE AS`. Microsoft Learn,
"SELECT - INTO Clause (Transact-SQL)".
