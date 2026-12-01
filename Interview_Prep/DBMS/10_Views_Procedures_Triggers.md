# Views, Stored Procedures and Triggers

**Subject:** DBMS · **Status:** Draft · **Asked by:** service

## One-Minute Answer

A **view** is a saved query that behaves like a table; it stores no data, so it always shows current rows, and it
is used to hide columns, simplify joins and give each user a tailored slice. A **materialized view** stores the
result and must be refreshed, trading freshness for speed. A **stored procedure** is code kept in the database and
run with `CALL`; it can change data, manage transactions and return several results. A **function** returns one
value (or a table) and can be used inside a query. A **trigger** is code the database runs automatically before or
after an `INSERT`, `UPDATE` or `DELETE`, for audit logs, derived columns or enforcing rules constraints cannot
express.

## Core Idea

| | Stores data? | Runs when | Typical use |
|---|---|---|---|
| View | No | Every time it is queried | Security, simplifying joins, a stable interface |
| Materialized view | Yes | On `REFRESH` | Expensive reports and dashboards |
| Function | No | When a query calls it | Computed values (`age(dob)`), reusable expressions |
| Stored procedure | No | When called with `CALL` | Multi-step operations, batch jobs, transaction control |
| Trigger | No | Automatically on a table event | Audit trails, maintaining derived data, outbox rows |

## Details

### Views

* **Views:** saved queries; **materialised views** store the result and must be refreshed.
* **Updatable views:** a simple view over one table (no aggregates, `DISTINCT`, `GROUP BY` or joins in most
  databases) accepts `INSERT`/`UPDATE`/`DELETE`, which are applied to the base table. `WITH CHECK OPTION` rejects
  writes through the view that the view itself could not see.
* **Security:** grant `SELECT` on a view that omits salary instead of on the table.
* **Refreshing a materialized view** in PostgreSQL: `REFRESH MATERIALIZED VIEW sales_by_month;` locks out readers
  unless you use `CONCURRENTLY`, which needs a unique index on the view.

### Procedures vs functions

* **Stored procedure vs function:** a procedure performs actions and may return several results; a function
  returns a single value and can be used inside queries.
* Functions should not have side effects when used in `SELECT`; procedures may `COMMIT` and `ROLLBACK` part way
  (PostgreSQL 11+ `CREATE PROCEDURE`).
* Pros of database code: fewer round trips, logic next to the data, one permission boundary. Cons: harder to test,
  version and debug; ties you to one vendor's language (PL/pgSQL, T-SQL, PL/SQL); scaling the database is harder
  than scaling app servers. Most teams keep business logic in the application and use database code sparingly.

### Triggers, demonstrated

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE accounts (id INTEGER PRIMARY KEY, balance INTEGER NOT NULL CHECK (balance >= 0));
CREATE TABLE audit (account_id INTEGER, old_balance INTEGER, new_balance INTEGER);

CREATE TRIGGER log_balance AFTER UPDATE OF balance ON accounts
BEGIN
    INSERT INTO audit VALUES (OLD.id, OLD.balance, NEW.balance);
END;

CREATE VIEW rich_accounts AS SELECT id, balance FROM accounts WHERE balance >= 1000;

INSERT INTO accounts VALUES (1, 500), (2, 2000);
UPDATE accounts SET balance = balance + 700 WHERE id = 1;
""")
assert db.execute("SELECT * FROM audit").fetchall() == [(1, 500, 1200)]
assert db.execute("SELECT id FROM rich_accounts ORDER BY id").fetchall() == [(1,), (2,)]   # view sees new data

try:                                    # the CHECK constraint still wins: the trigger never fires
    db.execute("UPDATE accounts SET balance = -1 WHERE id = 2")
    raise AssertionError("negative balance accepted")
except sqlite3.IntegrityError:
    pass
assert db.execute("SELECT COUNT(*) FROM audit").fetchone() == (1,)
```

* **BEFORE** triggers can modify or reject the row about to be written (normalize an email, validate);
  **AFTER** triggers see the final row and are used for audit logs and side tables.
* **Row-level** (`FOR EACH ROW`) fires once per affected row; **statement-level** once per statement.
* `OLD` and `NEW` refer to the row before and after the change.
* Triggers run inside the same transaction as the statement, so if the trigger fails the whole statement rolls
  back. That is what makes a trigger-written **outbox row** safe: it commits if and only if the change commits.

### Cursors

A cursor lets procedural code walk a result set one row at a time (`DECLARE ... CURSOR FOR ...; FETCH ...`). Row-at-
a-time processing is usually far slower than one set-based statement, so cursors are a last resort: for very large
results streamed to a client, or logic that truly depends on the previous row (and window functions now cover most
of those).

## Interview Questions

### Q: View vs materialized view?

A view stores only its query, so every read re-runs it and the result is always current. A materialized view
stores the query's result like a table; reads are fast, but the data is as old as the last refresh, and refreshing
costs a full recomputation unless the database supports incremental refresh.

*Follow-ups:* when would you pick a materialized view (an expensive aggregate read far more often than the data
changes, where minutes of staleness are acceptable).

### Q: Stored procedure vs function?

A function returns a value or a table and can be called inside `SELECT`, `WHERE` or another expression; it should
not change data. A procedure is invoked on its own with `CALL`, may modify data, may control transactions, and
may return several result sets or output parameters.

*Follow-ups:* name a reason to avoid business logic in stored procedures (testing, deployment and debugging are
harder, and it couples the code to one database vendor).

### Q: What is a trigger, and what are BEFORE and AFTER triggers used for?

A trigger is a procedure attached to a table event that the database runs automatically. BEFORE triggers run
before the row is written and can change or reject it: fill a default, normalize a value, enforce a rule. AFTER
triggers run once the row is written: write an audit record, update a summary table, enqueue an event.

*Follow-ups:* why are triggers called "hidden logic" (a plain `UPDATE` does more than it says; new developers miss
it, and cascading triggers are hard to reason about).

### Q: What is a cursor, and why are cursors usually avoided?

A cursor is a pointer that walks a query's result row by row from procedural code. It is avoided because databases
are optimized for set-based operations; looping row by row adds per-row overhead and often a round trip, so a job
that one `UPDATE ... FROM` finishes in a second can take minutes.

*Follow-ups:* when is a cursor reasonable (streaming a huge result to a client without loading it into memory).

## Gotchas

* A view is not a performance tool by itself; it re-runs its query every time.
* Updating through a view with a join or aggregate usually fails, or needs an `INSTEAD OF` trigger.
* Triggers fire inside the transaction: a slow trigger slows every write to that table.
* `TRUNCATE` does not fire row-level `DELETE` triggers.

## Where I Used It

The Dream Monks drug-alert notifications (my internship) use this pattern. A PostgreSQL trigger writes an outbox row
in the same transaction as the alert, and claim and replay functions hand those rows to a worker that delivers them
through Novu. Outage, retry and replay drills showed no duplicate notifications. The design is in
[System Design: Queues, the Outbox Pattern and Dead-Letter Queues](../System_Design/07_Queues_Outbox_DLQ.md).

## Related

* [DBMS index](README.md)
* Previous: [Recovery and the Write-Ahead Log](09_Recovery.md)
* Next: [NoSQL and the CAP Theorem](11_NoSQL_and_CAP.md)

## Sources

Silberschatz, Korth and Sudarshan, *Database System Concepts* (7th ed.), ch. 4.2 (views), ch. 5.2-5.3 (functions,
procedures, triggers). PostgreSQL documentation, `CREATE VIEW`, `CREATE MATERIALIZED VIEW`, `CREATE PROCEDURE` and the
"Triggers" chapter. SQLite documentation, `CREATE TRIGGER`.
