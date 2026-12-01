# Isolation Levels and Anomalies

**Subject:** DBMS · **Status:** Draft · **Asked by:** both

## One-Minute Answer

Full isolation (serializable) is expensive, so SQL defines four levels that trade correctness for concurrency.
**Read Uncommitted** allows dirty reads. **Read Committed** shows only committed data, but a re-read can return a
new value (non-repeatable read). **Repeatable Read** keeps rows you read stable, but in the SQL standard new rows
can appear in a repeated range query (phantoms). **Serializable** forbids all of these. PostgreSQL defaults to
Read Committed and MySQL InnoDB to Repeatable Read. Snapshot-based Repeatable Read still allows **write skew**, so
anything that checks a condition and then writes needs Serializable or an explicit lock.

## Core Idea

| Level | Dirty read | Non-repeatable read | Phantom read |
|---|---|---|---|
| Read Uncommitted | possible | possible | possible |
| Read Committed | — | possible | possible |
| Repeatable Read | — | — | possible (per the SQL standard) |
| Serializable | — | — | — |

The standard defines levels by the anomalies they forbid; databases implement them with locks, snapshots (MVCC),
or both, which is why the same level name behaves differently across products.

## Details

### The anomalies, each as a two-transaction story

* **Dirty read:** T1 updates a balance to 0 and has not committed; T2 reads 0; T1 rolls back. T2 acted on data
  that never existed.
* **Non-repeatable read:** T1 reads a price (100); T2 updates it to 120 and commits; T1 reads it again and gets
  120 within the same transaction.
* **Phantom read:** T1 counts orders with `status = 'NEW'` (5); T2 inserts a new order and commits; T1 counts
  again and gets 6. Different from a non-repeatable read because a *new row* matched, not a changed one.
* **Lost update:** T1 and T2 both read stock = 10, both write `stock = read_value - 1`; the result is 9, not 8.
  Classic in application code that reads, computes, then writes.
* **Write skew:** two doctors are on call; the rule is "at least one on call". T1 checks (2 on call) and takes
  doctor A off; T2 checks the same snapshot (2 on call) and takes doctor B off. Each wrote a different row, so no
  write-write conflict is detected, and nobody is on call. Snapshot isolation allows this.

### What real databases do

| Database | Default | Notes |
|---|---|---|
| PostgreSQL | Read Committed | Read Uncommitted behaves as Read Committed. Repeatable Read is snapshot isolation: no phantoms for plain reads, but write skew is possible; a concurrent update of the same row aborts with a serialization error. Serializable is SSI (serializable snapshot isolation), which detects dangerous patterns and aborts one transaction. |
| MySQL InnoDB | Repeatable Read | Plain `SELECT`s read a snapshot; locking reads (`FOR UPDATE`) and writes take next-key locks (row plus gap) that block inserts into the range, which prevents most phantoms. |
| Oracle, SQL Server | Read Committed | SQL Server also offers `SNAPSHOT` isolation as a separate level. |

### Fixing anomalies without raising the level

* Lost update: do it in one statement (`UPDATE stock SET qty = qty - 1 WHERE id = 7 AND qty > 0`), or lock the row
  first (`SELECT ... FOR UPDATE`), or use optimistic locking (`UPDATE ... WHERE version = 3`, retry if 0 rows).
* Write skew: lock the rows the check depends on (`SELECT ... FOR UPDATE` on both doctors), materialize the
  conflict (a row both transactions must update), or run at Serializable and retry on serialization failure.
* Serializable and snapshot levels can abort transactions; the application must **retry** them.

## Interview Questions

### Q: Name the four SQL isolation levels and the anomalies each allows.

Read Uncommitted allows dirty, non-repeatable and phantom reads. Read Committed prevents dirty reads only. Repeatable
Read also prevents non-repeatable reads but, per the standard, allows phantoms. Serializable prevents all three
and is equivalent to running transactions one at a time.

*Follow-ups:* why not always use Serializable (more blocking or more aborts, lower throughput); which anomaly is
missing from the standard's table (lost update and write skew).

### Q: What are dirty reads, non-repeatable reads, phantoms, lost updates and write skew?

Dirty read: reading another transaction's uncommitted write. Non-repeatable read: the same row read twice gives two
values because someone committed in between. Phantom: the same range query returns a different set of rows. Lost
update: two read-modify-write cycles overwrite each other. Write skew: two transactions read overlapping data,
write different rows, and together break a rule each checked.

*Follow-ups:* give a real example of write skew (on-call doctors, double-booking a meeting room, two withdrawals
that each keep the *combined* balance non-negative).

### Q: What is the default isolation level in PostgreSQL and in MySQL InnoDB?

PostgreSQL: Read Committed. MySQL InnoDB: Repeatable Read. Oracle and SQL Server: Read Committed. The same name
can mean different guarantees: PostgreSQL's Repeatable Read prevents phantoms for plain reads because it is a
snapshot, which is stronger than the standard requires.

*Follow-ups:* how do you change it (`SET TRANSACTION ISOLATION LEVEL SERIALIZABLE` at the start of a transaction,
or a session or server default).

### Q: How does snapshot isolation differ from serializable?

Snapshot isolation gives each transaction a consistent snapshot taken at its start and aborts it only if it tries
to overwrite a row another transaction changed since then (first committer wins). It prevents dirty reads,
non-repeatable reads and lost updates but allows write skew, because two transactions writing *different* rows
never conflict. Serializable must also catch that; PostgreSQL's SSI tracks read-write dependencies between
concurrent transactions and aborts one when they could form a cycle.

*Follow-ups:* why is snapshot isolation popular anyway (readers never block writers and vice versa).

## Gotchas

* "Repeatable Read prevents phantoms" is true in PostgreSQL and mostly in InnoDB, false per the SQL standard. Say
  which one you mean.
* Raising the isolation level does not fix a read-modify-write done across two transactions or two requests.
* Serializable without a retry loop just turns anomalies into user-facing errors.
* Read Committed takes a fresh snapshot per **statement**, so two statements in one transaction can see different
  data.

## Where I Used It

[ledger-engine](https://github.com/Surge77/ledger-engine) runs transfers at `READ COMMITTED` on purpose. It locks
both account rows with `FOR UPDATE` in ascending id order and reads the balance under that lock, so the row lock
acts as a per-account mutex. Running at `SERIALIZABLE` instead caused spurious serialization aborts on the balance
check under heavy contention. A bounded retry covers transient lock and deadlock errors.

## Related

* [DBMS index](README.md)
* Previous: [Transactions and Serializability](04_Transactions_and_Serializability.md)
* Next: [Concurrency Control](06_Concurrency_Control.md)

## Sources

Silberschatz, Korth and Sudarshan, *Database System Concepts* (7th ed.), ch. 17.8 (transaction isolation levels)
and 18.8 (snapshot isolation). PostgreSQL documentation, section 13.2 (Transaction Isolation). MySQL Reference Manual,
InnoDB chapter, "Transaction Isolation Levels". Berenson et al., "A Critique of ANSI SQL Isolation
Levels" (1995).
