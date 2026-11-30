# Synchronization

**Subject:** Operating Systems · **Status:** Stub · **Asked by:** both

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Synchronisation

* **Mutex:** a lock with an owner; only the thread that locked it unlocks it; one thread in the critical section.
* **Semaphore:** a counter; `wait()` decrements (blocks at 0), `signal()` increments. A counting semaphore allows `n` concurrent users; a binary semaphore behaves like a lock without ownership.
* **Race condition:** the result depends on the timing of threads touching shared data.

## Interview Questions

### Q: What is a race condition and a critical section? State the three requirements of a solution.

Not answered yet.

### Q: Mutex vs binary semaphore vs counting semaphore?

Not answered yet.

### Q: Spinlock vs blocking lock: when is spinning better?

Not answered yet.

### Q: What is a monitor, and what are condition variables for?

Not answered yet.

### Q: Walk through Peterson's algorithm.

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Candidate: strata (a latency bug from WAL rotation calling `fsync` while holding the DB mutex).

## Related

* [Operating Systems index](README.md)
* Previous: [CPU Scheduling](04_CPU_Scheduling.md)
* Next: [Classic Synchronization Problems](06_Classic_Sync_Problems.md)

## Sources

Silberschatz, Galvin and Gagne, *Operating System Concepts* (10th ed.), ch. 6 and 7. Arpaci-Dusseau, *Operating Systems: Three Easy Pieces* (free online).
