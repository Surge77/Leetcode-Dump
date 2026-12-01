# Recovery and the Write-Ahead Log

**Subject:** DBMS · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Data pages are cached in memory and written to disk lazily, so after a crash the disk may hold changes from
transactions that never committed and miss changes from ones that did. The **write-ahead log (WAL)** fixes both: every
change is first appended to a sequential log (old and new value), and the **log record must reach disk before the
changed page does**; a commit returns only after the commit record is flushed. On restart the database **redoes**
logged changes of committed transactions that may not be on disk and **undoes** changes of transactions that never
committed. **Checkpoints** bound how much log must be read. ARIES, the standard algorithm, does this in three
passes: analysis, redo, undo.

## Core Idea

Two rules make it work:

1. **WAL rule (for atomicity):** before a dirty page is written to disk, the log records describing its changes
   must be on disk, so any uncommitted change that reaches disk can be undone.
2. **Commit rule (for durability):** before commit returns, all of the transaction's log records, including the
   commit record, are on disk, so any committed change can be redone.

Writing the log is cheap because it is sequential and can be batched (**group commit**: one `fsync` for many
transactions). Writing data pages can then happen whenever convenient (**steal / no-force** buffer policy).

## Details

### Undo and redo on a tiny log

```python
def recover(disk, log):
    """disk: {item: value} as found after the crash. log: records in order:
    ("begin", T), ("update", T, item, old, new), ("commit", T)."""
    committed = {rec[1] for rec in log if rec[0] == "commit"}
    for rec in log:                                   # redo pass: repeat history, forwards
        if rec[0] == "update":
            disk[rec[2]] = rec[4]
    for rec in reversed(log):                         # undo pass: roll back losers, backwards
        if rec[0] == "update" and rec[1] not in committed:
            disk[rec[2]] = rec[3]
    return disk


log = [
    ("begin", "T1"), ("update", "T1", "A", 100, 50), ("update", "T1", "B", 200, 250), ("commit", "T1"),
    ("begin", "T2"), ("update", "T2", "C", 300, 0),   # T2 never committed: crash here
]
# The crash left the disk inconsistent: T1's write to B never reached disk, T2's write to C did.
after_crash = {"A": 50, "B": 200, "C": 0}
assert recover(after_crash, log) == {"A": 50, "B": 250, "C": 300}
```

T1 committed, so its changes are redone (B becomes 250) even though the page was never flushed. T2 did not, so its
change is undone (C back to 300) even though the page did reach disk.

### Buffer policies

| | Force (flush pages at commit) | No-force |
|---|---|---|
| **No-steal** (uncommitted pages never written) | No undo, no redo; slow and memory-bound | Redo only |
| **Steal** (uncommitted pages may be written) | Undo only | Undo **and** redo; fastest, used by real databases |

### Checkpoints

Without them, recovery would replay the log from the beginning of time. A checkpoint writes a record saying which
transactions are active and which pages are dirty, and the database flushes dirty pages in the background. After
a crash, redo starts from the checkpoint (more precisely, from the oldest change still missing from disk), not
from the first log record. **Fuzzy checkpoints** do this without stopping new transactions.

### ARIES in three passes

1. **Analysis:** scan forward from the last checkpoint to rebuild the dirty-page table and the list of
   transactions that were active at the crash (the losers).
2. **Redo:** scan forward from the oldest change that might be missing and **repeat history**: reapply every logged
   change, including losers', whose page is older than the record (each page stores the log sequence number, LSN,
   of the last change applied to it, so redo is idempotent).
3. **Undo:** scan backward and roll back the losers. Each undo step writes a **compensation log record (CLR)**, so
   a crash during recovery never undoes the same change twice.

### Shadow paging

The alternative to logging: never modify a page in place; write the new version elsewhere and switch a root
pointer atomically at commit. No undo and no redo, but it fragments data, makes commits expensive (copy the path to
the root) and handles concurrency badly. Copy-on-write file systems and LMDB use the idea.

### Where durability actually comes from

`write()` puts data in the OS page cache; only `fsync()` (or `O_DSYNC`) waits until the device reports it stored.
A database that skips the `fsync` on commit can lose committed transactions on power loss. Settings such as
PostgreSQL's `synchronous_commit = off` trade a few hundred milliseconds of possible loss for throughput.

## Interview Questions

### Q: What is a write-ahead log, and why must the log reach disk before the data page?

It is an append-only file recording every change (transaction id, item, old value, new value) before the change is
applied to data pages. If a page holding an uncommitted change reached disk first and the system crashed, nothing
would record the old value, and the change could not be undone; logging first guarantees undo is always possible.
Forcing the log at commit guarantees redo is always possible.

*Follow-ups:* why is the log faster than writing pages (sequential appends, and many commits share one `fsync`).

### Q: What are undo and redo, and when is each needed after a crash?

Redo reapplies changes of committed transactions whose pages had not reached disk; it is needed because commit does
not flush data pages. Undo removes changes of transactions that had not committed but whose pages did reach disk;
it is needed because the buffer manager may write uncommitted pages to free memory.

*Follow-ups:* which buffer policy needs neither (no-steal plus force), and why nobody uses it (forcing every page
at commit is slow, and no-steal limits transaction size to memory).

### Q: What does a checkpoint buy you?

A bound on recovery time and log size. Recovery starts from the last checkpoint instead of the beginning of the
log, and log segments older than every change still needed can be recycled.

*Follow-ups:* what is a fuzzy checkpoint (taken while transactions keep running, recording the dirty-page table
instead of flushing everything at once).

### Q: Explain the three passes of ARIES at a high level.

Analysis rebuilds which pages were dirty and which transactions were in flight at the crash. Redo replays history
from the earliest possibly-missing change, using page LSNs to skip work already on disk. Undo rolls back every
in-flight transaction in reverse order, logging compensation records so a second crash during recovery is safe.

*Follow-ups:* why redo losers' changes before undoing them (repeating history restores the exact pre-crash state,
which makes undo simple and correct with fine-grained locking).

### Q: Shadow paging vs logging?

Shadow paging writes modified pages to new locations and atomically swaps a pointer at commit; there is nothing to
undo or redo, but data gets scattered, commits are costly and concurrent transactions are hard to support. Logging
writes a small sequential record per change and updates pages in place later; it is faster and handles concurrency,
at the cost of a recovery procedure. Almost every production database logs.

*Follow-ups:* who uses copy-on-write today (LMDB, ZFS, btrfs, CouchDB's append-only B-tree).

## Gotchas

* Committed means "commit record on disk", not "data pages on disk".
* `write()` without `fsync()` is not durable.
* The WAL is also what replication ships to replicas (PostgreSQL streaming replication, MySQL's binlog), so it
  matters beyond crash recovery.
* Undo runs backwards and redo runs forwards; mixing up the directions breaks the worked example.

## Where I Used It

* strata, my LSM-tree storage engine, appends every write batch to a WAL before applying it to the memtable. Group
  commit gives one log record and one `fsync` per group of writers. Recovery replays the log and flushes it to
  SSTables, and the project's fault-injection tests (`kill -9`, power loss) check every `fsync` is load-bearing. One
  latency bug came from WAL rotation calling `fsync` while holding the database mutex; it now does not.
* [ledger-engine](https://github.com/Surge77/ledger-engine) depends on PostgreSQL's WAL for its crash test: 158
  transfers committed before `kill -9`, 0 half-posted and 0 drift after restart.

## Related

* [DBMS index](README.md)
* Previous: [Query Processing and Join Algorithms](08_Query_Processing_and_Joins.md)
* Next: [Views, Stored Procedures and Triggers](10_Views_Procedures_Triggers.md)
* [OS: File Systems and Disk Scheduling](../OS/10_File_Systems_and_Disk.md) for `fsync` and the page cache.

## Sources

Silberschatz, Korth and Sudarshan, *Database System Concepts* (7th ed.), ch. 19 (recovery system: log-based
recovery, checkpoints, buffer management, ARIES, shadow paging). Mohan et al., "ARIES: A Transaction Recovery
Method..." (ACM TODS, 1992). PostgreSQL documentation, "Reliability and the Write-Ahead Log".
