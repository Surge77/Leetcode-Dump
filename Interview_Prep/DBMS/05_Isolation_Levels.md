# Isolation Levels and Anomalies

**Subject:** DBMS · **Status:** Stub · **Asked by:** both

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Isolation levels and the anomalies they allow

| Level | Dirty read | Non-repeatable read | Phantom read |
|---|---|---|---|
| Read Uncommitted | possible | possible | possible |
| Read Committed | — | possible | possible |
| Repeatable Read | — | — | possible (per the SQL standard) |
| Serializable | — | — | — |

## Interview Questions

### Q: Name the four SQL isolation levels and the anomalies each allows.

Not answered yet.

### Q: What are dirty reads, non-repeatable reads, phantoms, lost updates and write skew?

Not answered yet.

### Q: What is the default isolation level in PostgreSQL and in MySQL InnoDB?

Not answered yet.

### Q: How does snapshot isolation differ from serializable?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Candidate: [ledger-engine](https://github.com/Surge77/ledger-engine), the isolation level its transfers run at and why.

## Related

* [DBMS index](README.md)
* Previous: [Transactions and Serializability](04_Transactions_and_Serializability.md)
* Next: [Concurrency Control](06_Concurrency_Control.md)

## Sources

Silberschatz, Korth and Sudarshan, *Database System Concepts* (7th ed.), ch. 17.8. PostgreSQL documentation for how a real engine does it.
