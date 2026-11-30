# Views, Stored Procedures and Triggers

**Subject:** DBMS · **Status:** Stub · **Asked by:** service

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Other favourites

* **Views:** saved queries; **materialised views** store the result and must be refreshed.
* **Stored procedure vs function:** a procedure performs actions and may return several results; a function returns a single value and can be used inside queries.

### Quick theory answers (from the SQL page)

* **View:** a stored query that behaves like a table; it does not store data itself (unless materialized).

## Interview Questions

### Q: View vs materialized view?

Not answered yet.

### Q: Stored procedure vs function?

Not answered yet.

### Q: What is a trigger, and what are BEFORE and AFTER triggers used for?

Not answered yet.

### Q: What is a cursor, and why are cursors usually avoided?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Candidate: Dream Monks drug-alert outbox (a PostgreSQL trigger plus claim and replay functions).

## Related

* [DBMS index](README.md)
* Previous: [Recovery and the Write-Ahead Log](09_Recovery.md)
* Next: [NoSQL and the CAP Theorem](11_NoSQL_and_CAP.md)

## Sources

Silberschatz, Korth and Sudarshan, *Database System Concepts* (7th ed.), ch. 4 and 5. PostgreSQL documentation for how a real engine does it.
