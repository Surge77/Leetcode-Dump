# Deadlocks

**Subject:** Operating Systems · **Status:** Draft · **Asked by:** service

## One-Minute Answer

A deadlock is a set of processes each waiting for a resource held by another in the set, so none can proceed. It
requires all four **Coffman conditions** at once: **mutual exclusion** (a resource is held by one process at a
time), **hold and wait** (holding one resource while requesting another), **no preemption** (resources cannot be
taken away) and **circular wait** (a cycle of processes each waiting on the next). Handle it by **prevention**
(design so one condition can never hold, usually by acquiring locks in a fixed global order), **avoidance** (grant a
request only if the system stays in a safe state: the **Banker's algorithm**), **detection and recovery** (find a
cycle in the wait-for graph, then abort or preempt a victim), or ignoring it (the "ostrich" approach most desktop
OSes take for application locks).

## Core Idea

```mermaid
flowchart LR
    P1((P1)) -- waits for --> R2[R2]
    R2 -- held by --> P2((P2))
    P2 -- waits for --> R1[R1]
    R1 -- held by --> P1
```

A resource-allocation graph with a cycle. With one instance of each resource, a cycle means deadlock; with several
instances per resource type, a cycle means deadlock is *possible*, and you must check further.

## Details

### Prevention: break one condition

| Condition | How to break it | Cost |
|---|---|---|
| Mutual exclusion | Make the resource shareable (read-only data, spooling a printer) | Often impossible |
| Hold and wait | Request everything at once, or release all before requesting more | Low utilization, starvation |
| No preemption | Take resources from a waiting process (roll it back) | Only for state you can save and restore (CPU, memory) |
| Circular wait | Number resources; always request in increasing order | Easiest; the standard practical fix |

### Avoidance: the Banker's algorithm

Each process declares its maximum need up front. A state is **safe** if there is some order in which every process
can get its remaining need from what is available and then release everything. Grant a request only if the state
after granting is still safe.

```python
def safe_sequence(available, allocation, maximum):
    need = [[m - a for m, a in zip(mx, al)] for mx, al in zip(maximum, allocation)]
    work, finished, order = list(available), [False] * len(allocation), []
    progressed = True
    while progressed:
        progressed = False
        for i, done in enumerate(finished):
            if not done and all(n <= w for n, w in zip(need[i], work)):
                work = [w + a for w, a in zip(work, allocation[i])]   # it finishes and releases everything
                finished[i] = True
                order.append(f"P{i}")
                progressed = True
    return order if all(finished) else None


def request(pid, req, available, allocation, maximum):
    """Grant `req` for process `pid` only if the resulting state is safe."""
    need = [m - a for m, a in zip(maximum[pid], allocation[pid])]
    assert all(r <= n for r, n in zip(req, need)), "exceeds declared maximum"
    if any(r > a for r, a in zip(req, available)):
        return False                                                     # must wait: not enough free now
    new_avail = [a - r for a, r in zip(available, req)]
    new_alloc = [row[:] for row in allocation]
    new_alloc[pid] = [a + r for a, r in zip(allocation[pid], req)]
    return safe_sequence(new_avail, new_alloc, maximum) is not None


# Resources A, B, C with 10, 5, 7 instances in total.
allocation = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]]
maximum = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]]
available = [3, 3, 2]

assert safe_sequence(available, allocation, maximum) == ["P1", "P3", "P4", "P0", "P2"]
assert request(1, [1, 0, 2], available, allocation, maximum) is True     # still safe: grant
assert request(4, [3, 3, 0], available, allocation, maximum) is False    # fits, but leaves (0,0,2): nobody can finish
assert request(0, [0, 2, 0], [2, 3, 0], [[0, 1, 0], [3, 0, 2], [3, 0, 2], [2, 1, 1], [0, 0, 2]],
               maximum) is False                                         # after P1's grant: unsafe, so P0 waits
```

Walk-through of the safe sequence: `need` = P0 (7,4,3), P1 (1,2,2), P2 (6,0,0), P3 (0,1,1), P4 (4,3,1). With
(3,3,2) free, P1 can finish and frees (2,0,0) → (5,3,2); then P3 → (7,4,3); P4 → (7,4,5); P0 → (7,5,5); P2 →
(10,5,7). Every process finished, so the state is safe.

An **unsafe** state is not necessarily deadlocked; it only means the OS can no longer guarantee avoiding one.
Banker's is rarely used in general-purpose OSes because processes do not know their maximum needs and the check
costs `O(m x n^2)` per request.

### Detection and recovery

* **Single instance per resource:** keep a **wait-for graph** (an edge Pi → Pj when Pi waits for something Pj holds)
  and look for a cycle, `O(n^2)`.
* **Several instances:** run a Banker-like check using current requests instead of maximum needs.
* **Recovery:** abort all deadlocked processes, or abort one at a time (choosing the cheapest victim: lowest
  priority, least work done) until the cycle breaks; or preempt resources and roll a victim back. Pick victims so the
  same process is not always chosen, or it starves.

### Related conditions

* **Deadlock:** a set of processes wait for each other; none progresses.
* **Starvation vs deadlock:** starvation = a task waits indefinitely while others progress; deadlock = a set of tasks wait on each other and none progress.
* **Livelock:** processes keep changing state in response to each other but make no progress (two people stepping
  aside in a corridor in step forever).

## Interview Questions

### Q: State the four necessary conditions for deadlock.

Mutual exclusion: a resource can be held by only one process. Hold and wait: a process holds resources while waiting
for others. No preemption: resources are released only voluntarily. Circular wait: a cycle P1 → P2 → ... → P1 where
each waits for a resource the next holds. All four must hold simultaneously; break any one and deadlock is
impossible.

*Follow-ups:* which one is easiest to break in practice (circular wait, with a global lock order).

### Q: Prevention vs avoidance vs detection and recovery?

Prevention constrains how processes request resources so a deadlock condition can never hold (static rules, such as
lock ordering). Avoidance decides each request at runtime, granting only if the system stays safe, which needs
advance knowledge of maximum needs (Banker's). Detection lets deadlocks happen, finds them by searching the wait-for
graph, and recovers by aborting or preempting. Databases use detection; application code mostly uses prevention.

*Follow-ups:* what do Windows and Linux do for user programs (mostly nothing: the ostrich approach; it is up to the
application).

### Q: Run the Banker's algorithm on an example and find a safe sequence.

Compute `need = max - allocation` for every process. Starting from `available`, repeatedly find a process whose need
fits, pretend it finishes, and add its allocation back to `available`. In the example above the order P1, P3, P4,
P0, P2 completes, so the state is safe. To decide a request, subtract it tentatively and rerun the safety check:
P1's request (1,0,2) leaves a safe state and is granted.

*Follow-ups:* can there be more than one safe sequence (yes; any one is enough).

### Q: What is a resource-allocation graph, and when does a cycle mean deadlock?

A directed graph with process nodes and resource nodes: an edge from a process to a resource is a request, from a
resource instance to a process an assignment. If every resource type has one instance, a cycle means deadlock. With
multiple instances, a cycle is necessary but not sufficient: another instance may be released by a process outside
the cycle.

*Follow-ups:* what is a wait-for graph (the same graph with resource nodes collapsed, used for detection).

### Q: Deadlock vs starvation vs livelock?

Deadlock: processes are blocked waiting for each other and nothing changes. Starvation: the system makes progress but
one process is perpetually passed over (low priority, unlucky scheduling). Livelock: processes are active, keep
reacting to each other, and still make no progress, such as two threads repeatedly backing off and retrying
together. Fix livelock with randomized backoff.

*Follow-ups:* can a deadlock-prevention scheme cause starvation (yes: requesting all resources at once can starve a
process that needs many popular ones).

## Gotchas

* An unsafe state is not a deadlock.
* A cycle with multi-instance resources does not prove deadlock.
* `tryLock` with a timeout avoids hanging forever but can turn deadlock into livelock without randomized backoff.
* Nested locks acquired in different orders in two code paths are the most common real deadlock.

## Where I Used It

[ledger-engine](https://github.com/Surge77/ledger-engine) prevents deadlock by breaking circular wait. Every transfer
locks the two account rows `FOR UPDATE` in ascending id order, so two opposite transfers (A to B and B to A) cannot
each hold one row and wait for the other. A bounded retry handles the deadlocks PostgreSQL still detects in edge
cases.

## Related

* [Operating Systems index](README.md)
* Previous: [Classic Synchronization Problems](06_Classic_Sync_Problems.md)
* Next: [Memory Management](08_Memory_Management.md)
* [DBMS: Concurrency Control](../DBMS/06_Concurrency_Control.md) for deadlocks between transactions.

## Sources

Silberschatz, Galvin and Gagne, *Operating System Concepts* (10th ed.), ch. 8 (deadlocks: necessary conditions,
resource-allocation graphs, prevention, avoidance with the Banker's algorithm, detection and recovery; the five-
process example is the book's). Coffman, Elphick and Shoshani, "System Deadlocks" (ACM Computing Surveys, 1971).
