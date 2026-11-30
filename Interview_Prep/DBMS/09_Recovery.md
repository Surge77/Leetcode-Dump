# Recovery and the Write-Ahead Log

**Subject:** DBMS · **Status:** Stub · **Asked by:** product

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Not written yet.

## Interview Questions

### Q: What is a write-ahead log, and why must the log reach disk before the data page?

Not answered yet.

### Q: What are undo and redo, and when is each needed after a crash?

Not answered yet.

### Q: What does a checkpoint buy you?

Not answered yet.

### Q: Explain the three passes of ARIES at a high level.

Not answered yet.

### Q: Shadow paging vs logging?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Candidates: strata (WAL, crash recovery, when `fsync` runs) and [ledger-engine](https://github.com/Surge77/ledger-engine) (zero drift after `kill -9`).

## Related

* [DBMS index](README.md)
* Previous: [Query Processing and Join Algorithms](08_Query_Processing_and_Joins.md)
* Next: [Views, Stored Procedures and Triggers](10_Views_Procedures_Triggers.md)

## Sources

Silberschatz, Korth and Sudarshan, *Database System Concepts* (7th ed.), ch. 19. PostgreSQL documentation for how a real engine does it.
