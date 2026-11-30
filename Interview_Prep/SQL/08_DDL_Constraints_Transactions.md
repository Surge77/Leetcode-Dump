# DDL, Constraints, Indexes and Transactions

**Subject:** SQL · **Status:** Stub · **Asked by:** service

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Quick theory answers

* **`DELETE` vs `TRUNCATE` vs `DROP`:** `DELETE` removes chosen rows (can have `WHERE`, fires triggers, can be rolled back in a transaction); `TRUNCATE` removes all rows quickly and resets storage (no `WHERE`; in many databases it cannot be rolled back); `DROP` removes the table itself.

## Interview Questions

### Q: DELETE vs TRUNCATE vs DROP?

Not answered yet.

### Q: Which constraints exist (NOT NULL, UNIQUE, CHECK, PRIMARY KEY, FOREIGN KEY), and where is each enforced?

Not answered yet.

### Q: When do you CREATE INDEX, and what does it cost?

Not answered yet.

### Q: Write a transfer between two accounts as a transaction with BEGIN, COMMIT and ROLLBACK.

Not answered yet.

### Q: UPDATE with a join, and UPSERT (INSERT ... ON CONFLICT).

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Candidate: Dream Monks medicine ETL (idempotent upserts into 246K Supabase/PostgreSQL rows).

## Related

* [SQL index](README.md)
* Previous: [Classic Interview Problems](07_Classic_Problems.md)

## Sources

PostgreSQL documentation, part II (The SQL Language); SQLite documentation for what the checker runs. PostgreSQL docs ch. 5, 11 and 13.
