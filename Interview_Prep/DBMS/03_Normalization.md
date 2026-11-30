# Normalization

**Subject:** DBMS · **Status:** Stub · **Asked by:** service

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Normalisation

| Form | Rule | Fixes |
|---|---|---|
| **1NF** | Every column holds atomic values; no repeating groups | `phones = "98…, 99…"` in one cell |
| **2NF** | 1NF + no **partial** dependency (non-key columns depend on the *whole* composite key) | `(student, course) → student_name` |
| **3NF** | 2NF + no **transitive** dependency (non-key → non-key) | `emp → dept_id → dept_name` |
| **BCNF** | For every dependency `X → Y`, `X` is a super key | rare edge cases 3NF allows |

*Why normalise:* removes redundancy and update/insert/delete anomalies. *Why denormalise sometimes:* fewer joins for read-heavy reporting.

## Interview Questions

### Q: What is a functional dependency, and how do you compute an attribute closure?

Not answered yet.

### Q: Given R(A, B, C, D) and its dependencies, find the candidate keys.

Not answered yet.

### Q: Explain 1NF, 2NF, 3NF and BCNF with one example table each.

Not answered yet.

### Q: What are insert, update and delete anomalies?

Not answered yet.

### Q: What is a lossless and dependency-preserving decomposition?

Not answered yet.

### Q: When would you denormalize on purpose?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [DBMS index](README.md)
* Previous: [The Relational Model and Keys](02_Relational_Model_and_Keys.md)
* Next: [Transactions and Serializability](04_Transactions_and_Serializability.md)

## Sources

Silberschatz, Korth and Sudarshan, *Database System Concepts* (7th ed.), ch. 7. PostgreSQL documentation for how a real engine does it.
