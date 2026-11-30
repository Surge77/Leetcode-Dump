# Transactions and Serializability

**Subject:** DBMS · **Status:** Stub · **Asked by:** both

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Transactions — ACID

* **Atomicity:** all statements of a transaction happen, or none do (rollback).
* **Consistency:** a transaction moves the database from one valid state to another (constraints hold).
* **Isolation:** concurrent transactions do not see each other's partial work.
* **Durability:** once committed, data survives crashes (write-ahead log).

## Interview Questions

### Q: What does each letter of ACID guarantee, and which component provides it?

Not answered yet.

### Q: What are the states of a transaction?

Not answered yet.

### Q: What is a schedule, and what makes it serializable?

Not answered yet.

### Q: How do you test conflict serializability with a precedence graph?

Not answered yet.

### Q: What are recoverable and cascadeless schedules?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Candidate: [ledger-engine](https://github.com/Surge77/ledger-engine), atomic transfers that keep zero drift after `kill -9`. Confirm against its README before writing.

## Related

* [DBMS index](README.md)
* Previous: [Normalization](03_Normalization.md)
* Next: [Isolation Levels and Anomalies](05_Isolation_Levels.md)

## Sources

Silberschatz, Korth and Sudarshan, *Database System Concepts* (7th ed.), ch. 17. PostgreSQL documentation for how a real engine does it.
