# Deadlocks

**Subject:** Operating Systems · **Status:** Stub · **Asked by:** service

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Deadlock

* **Four necessary conditions (Coffman):** mutual exclusion, hold and wait, no preemption, circular wait. All four must hold.
* **Prevention:** break one condition (e.g., acquire locks in a fixed global order → no circular wait).
* **Avoidance:** grant a request only if the system stays in a safe state (**Banker's algorithm**).
* **Detection & recovery:** find cycles in the wait-for graph, then abort or preempt.

### Misc

* **Starvation vs deadlock:** starvation = a task waits indefinitely while others progress; deadlock = a set of tasks wait on each other and none progress.

## Interview Questions

### Q: State the four necessary conditions for deadlock.

Not answered yet.

### Q: Prevention vs avoidance vs detection and recovery?

Not answered yet.

### Q: Run the Banker's algorithm on an example and find a safe sequence.

Not answered yet.

### Q: What is a resource-allocation graph, and when does a cycle mean deadlock?

Not answered yet.

### Q: Deadlock vs starvation vs livelock?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [Operating Systems index](README.md)
* Previous: [Classic Synchronization Problems](06_Classic_Sync_Problems.md)
* Next: [Memory Management](08_Memory_Management.md)

## Sources

Silberschatz, Galvin and Gagne, *Operating System Concepts* (10th ed.), ch. 8. Arpaci-Dusseau, *Operating Systems: Three Easy Pieces* (free online).
