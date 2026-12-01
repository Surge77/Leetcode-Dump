# Concurrency Control

**Subject:** DBMS · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Concurrency control decides which interleavings of transactions are allowed. **Pessimistic** schemes lock before
touching data: **two-phase locking (2PL)** takes shared locks for reads and exclusive locks for writes, and never
acquires a lock after releasing one, which guarantees conflict-serializable schedules; **strict 2PL** holds write
locks until commit, which also prevents cascading aborts. **MVCC** keeps several versions of each row so readers
see a snapshot and never block writers. **Optimistic** control lets transactions run freely and validates at
commit, aborting on conflict. Locking can deadlock, so databases detect cycles in a wait-for graph and abort a
victim.

## Core Idea

Lock compatibility (can a new request be granted while another transaction holds a lock on the same item?):

| Held \ Requested | Shared (S) | Exclusive (X) |
|---|---|---|
| **Shared (S)** | yes | no |
| **Exclusive (X)** | no | no |

Many readers together, or one writer alone. 2PL then adds a rule about *when* locks may be taken: a growing
phase (acquire only) followed by a shrinking phase (release only). The point where a transaction holds all its
locks is its **lock point**, and ordering transactions by lock point gives the equivalent serial order.

## Details

### Two-phase locking variants

| Variant | Rule | Guarantees | Problem left |
|---|---|---|---|
| Basic 2PL | No lock after the first unlock | Conflict serializability | Cascading aborts (others may read data written by a transaction that later aborts), deadlocks |
| Strict 2PL | Basic 2PL + hold **X** locks until commit/abort | Also cascadeless, recoverable | Deadlocks |
| Rigorous 2PL | Hold **all** locks until commit/abort | Serial order = commit order | Deadlocks |
| Conservative 2PL | Acquire every lock before starting | No deadlocks | Must know the read/write set in advance; low concurrency |

Real databases use strict or rigorous 2PL for writes. **Lock granularity**: row, page or table. Fine locks give
more concurrency and more overhead. **Intention locks** (IS, IX) on the table let a transaction that wants the
whole table see quickly that someone holds row locks inside it. **Lock escalation** turns many row locks into one
table lock when memory runs short.

### Timestamp ordering

Each transaction gets a timestamp at start; each item records the largest read and write timestamps seen. An
operation that would arrive "too late" (a write to an item already read by a younger transaction) aborts its
transaction, which restarts with a new timestamp. No locks, so no deadlocks, but more restarts.
**Thomas' write rule** ignores an obsolete write instead of aborting.

### MVCC

Every update creates a new row version stamped with the writing transaction's id; old versions stay until no
snapshot can see them.

* A reader picks the newest version committed before its snapshot, so **readers never block writers and writers
  never block readers**.
* Writers still conflict with writers: two transactions updating the same row serialize on a row lock, and under
  snapshot isolation the second may be aborted.
* Old versions must be garbage-collected: PostgreSQL's `VACUUM` removes dead tuples from the table; InnoDB keeps
  old versions in undo logs and purges them.
* A long-running transaction pins old versions and makes the table bloat.

### Optimistic concurrency control (validation)

Three phases: **read** (work on private copies), **validate** (at commit, check that nothing you read was changed
by a transaction that committed meanwhile), **write** (apply). Validation and write must happen as one critical
section (or validation must also check transactions that are validating concurrently); otherwise two transactions
can both validate against the same old value and both write. Best when conflicts are rare.

The application-level version is a `version` column: `UPDATE ... SET qty = 9, version = 4 WHERE id = 7 AND
version = 3`; zero rows updated means someone else won, so reload and retry. This only detects conflicts on the
row being updated, not on other rows you read: two transactions that each read both on-call doctors and each
update a different one both succeed (write skew). Invariants that span rows need a lock on every row the check
reads, a shared row both must update, or Serializable isolation.

### Deadlocks in a database

T1 locks row A and wants B; T2 locks B and wants A. The lock manager keeps a **wait-for graph** and looks for
cycles (on a timer, e.g. PostgreSQL's `deadlock_timeout` of 1 s, or on each wait in InnoDB). It aborts one victim
(the youngest, or the one that did the least work), which gets an error and must retry. Prevention schemes based
on timestamps: **wait-die** (an older transaction waits for a younger one; a younger requester dies) and
**wound-wait** (an older requester wounds, i.e. aborts, the younger holder; a younger one waits). The everyday fix
is to **acquire locks in a fixed global order**.

## Interview Questions

### Q: Shared vs exclusive locks: what is the compatibility matrix?

A shared lock is for reading; any number of transactions can hold one on the same item. An exclusive lock is for
writing; it is incompatible with every other lock, shared or exclusive. So S+S is compatible, and every pair
involving X is not.

*Follow-ups:* what is lock upgrade (S to X when a reader decides to write; two transactions upgrading the same
item deadlock, which is why `SELECT ... FOR UPDATE` takes X up front).

### Q: What is two-phase locking, and why does strict 2PL exist?

2PL splits a transaction into a growing phase, where it only acquires locks, and a shrinking phase, where it only
releases them; that alone guarantees conflict-serializable schedules. But a transaction that releases an X lock
early lets others read its uncommitted write, and if it then aborts they must abort too. Strict 2PL holds X locks
until commit, which makes schedules cascadeless and recoverable.

*Follow-ups:* does 2PL prevent deadlock (no); which variant does (conservative 2PL).

### Q: How does MVCC let readers avoid blocking writers?

Writers create new versions instead of overwriting in place. A reader is given a snapshot and reads the newest
version committed before it, ignoring newer or uncommitted ones, so it never waits for a writer's lock and a writer
never waits for readers. The cost is storage for old versions and a cleanup process to reclaim them.

*Follow-ups:* what is a dead tuple in PostgreSQL (a version no snapshot can see any more); why can a long
transaction cause bloat (vacuum cannot remove versions it might still need).

### Q: Optimistic vs pessimistic concurrency control: when do you pick each?

Pessimistic (locks) when conflicts are frequent or retries are expensive: a hot account balance, inventory of a
popular item. Optimistic (version checks) when conflicts are rare and you would rather not hold locks, especially
across user think time such as an edit form open for minutes. Optimistic wastes work on conflict; pessimistic
wastes time waiting.

*Follow-ups:* how does an ORM implement optimistic locking (a `@Version` column checked in the `UPDATE`'s `WHERE`).

### Q: How does a database detect and break a deadlock?

It maintains a wait-for graph (an edge T1 → T2 when T1 waits for a lock T2 holds) and periodically, or on each new
wait, searches it for a cycle. When it finds one it aborts a victim, releasing its locks so the others continue;
the victim's client gets a deadlock error and should retry. Applications avoid most deadlocks by locking rows in a
consistent order.

*Follow-ups:* wait-die vs wound-wait (who waits and who aborts, decided by timestamp; both prevent cycles).

## Gotchas

* MVCC does not remove write-write conflicts; two updates of the same row still serialize.
* 2PL guarantees serializability, not freedom from deadlock.
* `SELECT ... FOR UPDATE` inside an autocommit statement releases the lock immediately; it only helps inside an
  explicit transaction.
* Optimistic locking without a retry is just a way to return errors to users.

## Where I Used It

[ledger-engine](https://github.com/Surge77/ledger-engine): a transfer locks both account rows `FOR UPDATE` in
ascending id order, which removes the circular wait and so prevents deadlocks between opposite transfers (A to B
and B to A at the same time). Measured: about 1,990 transfers per second on disjoint accounts with 32 threads, but
about 330 per second when every transfer hits one hot account, because that row lock serializes them.

## Related

* [DBMS index](README.md)
* Previous: [Isolation Levels and Anomalies](05_Isolation_Levels.md)
* Next: [Indexing](07_Indexing.md)
* [OS: Deadlocks](../OS/07_Deadlocks.md) covers the same four conditions for processes.

## Sources

Silberschatz, Korth and Sudarshan, *Database System Concepts* (7th ed.), ch. 18 (lock-based protocols, deadlock
handling, timestamp ordering, validation, multiversion schemes, snapshot isolation). PostgreSQL documentation,
ch. 13 (Concurrency Control) and "Routine Vacuuming".
