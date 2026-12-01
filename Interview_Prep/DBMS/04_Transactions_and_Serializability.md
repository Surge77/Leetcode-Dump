# Transactions and Serializability

**Subject:** DBMS · **Status:** Draft · **Asked by:** both

## One-Minute Answer

A transaction is a group of reads and writes that the database treats as one unit. **ACID** describes what it
guarantees: **atomicity** (all or nothing, via undo/rollback), **consistency** (constraints hold before and after),
**isolation** (concurrent transactions do not see each other's partial work) and **durability** (once committed,
it survives a crash, via the write-ahead log). At the **Serializable** isolation level, interleaved transactions
must produce the same result as *some* serial order; weaker levels (Read Committed, the usual default) allow
anomalies such as lost updates that match no serial order. A schedule is **conflict-serializable** if swapping non-conflicting operations turns
it into a serial one, which you test by drawing a **precedence graph** and checking it has no cycle.

## Core Idea

Two operations **conflict** when they belong to different transactions, touch the same item, and at least one is
a write (read-write, write-read, write-write). Conflicts fix an order between transactions; if those orders form a
cycle, no serial order explains the schedule.

```mermaid
stateDiagram-v2
    [*] --> Active
    Active --> PartiallyCommitted : last statement runs
    PartiallyCommitted --> Committed : log forced to disk
    Active --> Failed : error or abort
    PartiallyCommitted --> Failed : cannot commit
    Failed --> Aborted : rolled back
    Committed --> [*]
    Aborted --> [*]
```

## Details

### ACID, and which component provides it

* **Atomicity:** all statements of a transaction happen, or none do (rollback). Provided by the **recovery
  manager** using undo information in the log.
* **Consistency:** a transaction moves the database from one valid state to another (constraints hold). Provided
  by **constraints** plus correct application code; the DBMS cannot know every business rule.
* **Isolation:** concurrent transactions do not see each other's partial work. Provided by the **concurrency
  control** manager (locks or MVCC), at the chosen [isolation level](05_Isolation_Levels.md).
* **Durability:** once committed, data survives crashes (write-ahead log). Provided by the **recovery manager**:
  the commit record is forced to disk before "commit OK" is returned.

### Schedules

A **schedule** is the order in which operations of concurrent transactions actually run. **Serial**: one
transaction finishes before the next starts (always correct, no concurrency). **Serializable**: equivalent to some
serial schedule. Two notions of equivalence:

* **Conflict serializable**: reachable from a serial schedule by swapping adjacent non-conflicting operations.
  Tested with a precedence graph. This is what real systems aim for.
* **View serializable**: same reads-from relationships and same final writes as a serial schedule. Weaker (every
  conflict-serializable schedule is view-serializable, not vice versa; the extra ones involve blind writes), and
  testing it is NP-complete, so it is mostly a theory question.

### The precedence-graph test

Draw a node per transaction and an edge `Ti → Tj` for each conflicting pair where `Ti`'s operation comes first.
The schedule is conflict-serializable iff the graph is acyclic, and any topological order is an equivalent serial
order.

```python
from collections import defaultdict


def precedence_edges(schedule):
    """schedule: [(txn, 'R' or 'W', item)] in execution order."""
    edges = set()
    for i, (ti, op_i, x) in enumerate(schedule):
        for tj, op_j, y in schedule[i + 1:]:
            if ti != tj and x == y and "W" in (op_i, op_j):
                edges.add((ti, tj))
    return edges


def serial_order(schedule):
    """A conflict-equivalent serial order, or None if the precedence graph has a cycle."""
    edges = precedence_edges(schedule)
    nodes = sorted({t for t, _, _ in schedule})
    indegree = {n: 0 for n in nodes}
    out = defaultdict(list)
    for a, b in edges:
        out[a].append(b)
        indegree[b] += 1
    ready = [n for n in nodes if indegree[n] == 0]
    order = []
    while ready:
        n = ready.pop(0)
        order.append(n)
        for m in out[n]:
            indegree[m] -= 1
            if indegree[m] == 0:
                ready.append(m)
    return order if len(order) == len(nodes) else None


# Lost update: both read A, then both write it. T1 -> T2 (R1(A) before W2(A)) and T2 -> T1 (R2(A) before W1(A)).
lost_update = [(1, "R", "A"), (2, "R", "A"), (1, "W", "A"), (2, "W", "A")]
assert precedence_edges(lost_update) == {(1, 2), (2, 1)}
assert serial_order(lost_update) is None

# Interleaved but safe: T1 finishes with A before T2 touches it, and the same for B.
safe = [(1, "R", "A"), (1, "W", "A"), (2, "R", "A"), (2, "W", "A"),
        (1, "R", "B"), (1, "W", "B"), (2, "R", "B"), (2, "W", "B")]
assert precedence_edges(safe) == {(1, 2)}
assert serial_order(safe) == [1, 2]
```

### Recoverable and cascadeless schedules

Serializability is about correctness with no failures; these are about aborts.

* **Recoverable:** if `T2` reads a value written by `T1`, then `T1` commits before `T2` commits. Otherwise `T2`
  could commit on data that `T1` later rolls back, and the database could not undo it.
* **Cascadeless:** transactions read only **committed** data. Prevents **cascading rollback**, where one abort
  forces every transaction that read its writes to abort too. Cascadeless implies recoverable.
* **Strict:** no one reads *or overwrites* an item until its last writer commits or aborts. Strict two-phase
  locking produces strict schedules, which is why real databases use it.

## Interview Questions

### Q: What does each letter of ACID guarantee, and which component provides it?

Atomicity: all or nothing, provided by the recovery manager undoing partial work from the log. Consistency:
constraints hold at commit, provided by declared constraints and the application. Isolation: concurrent
transactions behave as if run one after another (to the degree the isolation level promises), provided by
concurrency control. Durability: committed data survives crashes, provided by forcing the log to disk at commit.

*Follow-ups:* is the "C" in ACID the same as the "C" in CAP (no: ACID's is integrity constraints, CAP's is
linearizability across replicas); how does a bank transfer use each letter.

### Q: What are the states of a transaction?

Active while running; partially committed after its last statement; committed once the commit record is durable;
failed when it cannot continue; aborted after rollback. After an abort the system can restart the transaction (if
the failure was transient, such as a deadlock) or kill it (if it was a logic error).

*Follow-ups:* why is "partially committed" separate (the changes may still be only in memory until the log is
forced).

### Q: What is a schedule, and what makes it serializable?

A schedule is the actual interleaving of operations from concurrent transactions. It is serializable if its
effect equals that of some serial schedule. In practice we check conflict serializability: build the precedence
graph from conflicting pairs and confirm there is no cycle.

*Follow-ups:* is a serializable schedule equal to a *particular* serial order (no, to some order; a topological
sort of the graph gives one).

### Q: How do you test conflict serializability with a precedence graph?

One node per transaction; for each pair of conflicting operations (different transactions, same item, at least
one write) add an edge from the earlier transaction to the later. Acyclic means conflict-serializable, and a
topological sort gives the equivalent serial order. The lost-update schedule `R1(A) R2(A) W1(A) W2(A)` has edges
both ways, so it is not serializable.

*Follow-ups:* what are the three conflict types (RW, WR, WW); why is RR not a conflict (reads do not change the
value, so swapping them changes nothing).

### Q: What are recoverable and cascadeless schedules?

Recoverable: a transaction commits only after every transaction it read from has committed, so a later abort
never invalidates committed work. Cascadeless: transactions read only committed values, so one abort never forces
others to abort. Strict schedules go further and also block overwrites of uncommitted data.

*Follow-ups:* which isolation level guarantees cascadeless reads (Read Committed and above).

## Gotchas

* Atomicity is not isolation. Atomicity is about failure (all or nothing); isolation is about concurrency (not
  seeing others' partial work).
* Serializable does not mean "the transactions ran in the order they started".
* Two reads never conflict, even of the same item.
* A schedule can be serializable and still not recoverable; the two properties are independent.

## Where I Used It

[ledger-engine](https://github.com/Surge77/ledger-engine) posts both legs of a double-entry transfer in one
transaction, so a transfer is never half-applied. Its crash test kills the process with `kill -9` mid-load: 158
transfers committed, 0 half-posted, 0 drift after restart.

## Related

* [DBMS index](README.md)
* Previous: [Normalization](03_Normalization.md)
* Next: [Isolation Levels and Anomalies](05_Isolation_Levels.md)
* [Concurrency Control](06_Concurrency_Control.md) and [Recovery](09_Recovery.md) implement I and A/D.

## Sources

Silberschatz, Korth and Sudarshan, *Database System Concepts* (7th ed.), ch. 17 (transactions: ACID, states,
schedules, conflict and view serializability, recoverability).
