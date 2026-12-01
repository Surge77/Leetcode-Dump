# Synchronization

**Subject:** Operating Systems · **Status:** Draft · **Asked by:** both

## One-Minute Answer

When threads share data, the outcome can depend on timing: a **race condition**. The code that touches shared data
is a **critical section**, and a correct solution needs **mutual exclusion** (one thread inside at a time),
**progress** (if nobody is inside, someone waiting gets in) and **bounded waiting** (no thread waits forever). Tools:
a **mutex** (a lock with an owner), a **semaphore** (a counter: `wait` decrements and blocks at zero, `signal`
increments; a counting semaphore allows `n` holders), a **spinlock** (busy-waits; good only for very short critical
sections on multicore), and a **monitor** (an object whose methods run under one lock, with **condition variables**
to wait for a state such as "buffer not empty"). All of them rest on atomic hardware instructions such as
test-and-set or compare-and-swap.

## Core Idea

```text
count = 5                                    Thread A               Thread B
                                             read count (5)
count = count + 1    compiles to:            add 1 (6)              read count (5)
  load r, count                              store count (6)        add 1 (6)
  add  r, 1                                                         store count (6)   <- one increment lost
  store count, r
```

Any interleaving of those three instructions is possible, so the result is 6 or 7 depending on scheduling. Making
the three steps a critical section, or a single atomic instruction, fixes it.

## Details

### The primitives

* **Mutex:** a lock with an owner; only the thread that locked it unlocks it; one thread in the critical section.
* **Semaphore:** a counter; `wait()` decrements (blocks at 0), `signal()` increments. A counting semaphore allows `n` concurrent users; a binary semaphore behaves like a lock without ownership.
* **Race condition:** the result depends on the timing of threads touching shared data.
* **Spinlock:** a lock that loops checking a flag instead of sleeping. No context switch, so it wins when the lock is
  held for less time than a sleep and wake-up costs, and only with more than one core (on one core the spinner just
  burns the holder's time slice). Kernels use them in interrupt handlers, where sleeping is not allowed.
* **Monitor:** a language construct bundling shared data with methods that run under an implicit lock. Java's
  `synchronized` methods plus `wait()`/`notifyAll()` form one.
* **Condition variable:** lets a thread holding the lock sleep until another thread signals that a condition may now
  hold. `wait` releases the lock atomically while sleeping and reacquires it on wake-up. Always re-check the
  condition in a `while` loop: wake-ups can be spurious, and another thread may have consumed the state first.
* **Read-write lock:** many concurrent readers or one writer.

### Semaphores limiting concurrency

```python
import threading
import time

slots = threading.Semaphore(3)            # at most 3 threads inside at once (a counting semaphore)
state_lock = threading.Lock()
inside = 0
peak = 0


def use_connection():
    global inside, peak
    with slots:                           # wait() on entry, signal() on exit
        with state_lock:
            inside += 1
            peak = max(peak, inside)
        time.sleep(0.01)                  # hold the slot for a moment
        with state_lock:
            inside -= 1


threads = [threading.Thread(target=use_connection) for _ in range(12)]
for t in threads:
    t.start()
for t in threads:
    t.join()
assert 1 <= peak <= 3 and inside == 0
```

This is how a database connection pool or a rate limiter caps concurrent work.

### Peterson's algorithm (two threads, software only)

```text
flag[i] = true          # I want to enter
turn = j                # but you go first if you also want to
while flag[j] and turn == j: spin
    ... critical section ...
flag[i] = false
```

Mutual exclusion: if both want in, `turn` can hold only one value, so exactly one passes. Progress and bounded
waiting: a thread that leaves clears its flag, and the waiter gets in after at most one turn by the other. It is a
classic exam answer but fails on modern CPUs without memory barriers, because the hardware may reorder the loads and
stores; real locks use atomic instructions.

### Hardware support

* **Test-and-set:** atomically set a flag to true and return its old value. A spinlock: `while test_and_set(lock):
  pass`.
* **Compare-and-swap (CAS):** atomically "if the value is still `expected`, write `new`". The basis of lock-free data
  structures and of `AtomicInteger.incrementAndGet()`. Its classic pitfall is the **ABA problem** (the value changed
  and changed back), solved with version counters.
* **Memory barriers** stop the compiler and CPU from reordering accesses across them; lock acquire and release
  include them, which is why correctly locked code sees consistent data.

## Interview Questions

### Q: What is a race condition and a critical section? State the three requirements of a solution.

A race condition is a bug where the result depends on how threads' operations interleave, usually unsynchronized
read-modify-write on shared data. A critical section is the code that accesses that shared data. A solution must
give mutual exclusion (at most one thread inside), progress (when no thread is inside, the choice of who enters next
cannot be postponed forever) and bounded waiting (a limit on how many times others can enter before a waiting
thread does).

*Follow-ups:* how do you find races (thread sanitizers, stress tests, and code review of every shared mutable
variable).

### Q: Mutex vs binary semaphore vs counting semaphore?

A mutex is a lock with ownership: the thread that locks it must unlock it, which enables deadlock detection and
priority inheritance. A binary semaphore has values 0 and 1 and no owner, so one thread can signal another, which
makes it a signalling tool as much as a lock. A counting semaphore allows up to `n` holders, for pools of identical
resources.

*Follow-ups:* what is priority inversion (a high-priority thread waits for a lock held by a low-priority thread that
a medium-priority thread keeps preempting; priority inheritance temporarily boosts the holder, as on the Mars
Pathfinder rover in 1997).

### Q: Spinlock vs blocking lock: when is spinning better?

A spinlock keeps the waiting thread on the CPU in a loop; a blocking lock puts it to sleep and wakes it later. Spin
when the critical section is shorter than the cost of two context switches and the holder is running on another
core; block otherwise. Many real locks spin briefly and then sleep (adaptive mutexes, Linux futexes).

*Follow-ups:* why never spin on a single-core machine (the holder cannot run while you spin).

### Q: What is a monitor, and what are condition variables for?

A monitor bundles shared data with the procedures that use it and guarantees only one thread is active inside at a
time. Mutual exclusion alone is not enough when a thread must wait for a state ("queue not empty"), so monitors
provide condition variables: `wait` atomically releases the monitor and sleeps, `signal`/`notify` wakes a waiter.
The waiter must re-check its condition in a loop after waking.

*Follow-ups:* `notify` vs `notifyAll` (wake one vs all waiters; `notifyAll` is safer when waiters wait for different
conditions).

### Q: Walk through Peterson's algorithm.

Each of two threads sets its own `flag` to say it wants in, then sets `turn` to the other thread, politely yielding.
It waits while the other wants in and it is the other's turn. Because `turn` holds one value, both cannot pass at
once; because a leaving thread clears its flag and a newcomer yields the turn, neither waits more than one round. It
assumes loads and stores happen in program order, which modern hardware does not guarantee without fences.

*Follow-ups:* does it generalize to n threads (the filter and bakery algorithms do).

## Gotchas

* Using `if` instead of `while` around a condition-variable wait.
* Locking with a semaphore and releasing from a different thread by mistake: semaphores have no owner to catch it.
* Holding a lock while doing I/O or calling unknown code: long waits and possible deadlocks.
* `volatile` in Java gives visibility, not atomicity; `count++` on a volatile field is still a race.

## Where I Used It

strata, my storage engine, had a latency bug in exactly this area. WAL rotation called `fsync` while holding the
database mutex, so every writer waited on disk I/O inside the critical section. Moving the `fsync` outside the lock
fixed it, and an open-loop benchmark is what exposed it.

## Related

* [Operating Systems index](README.md)
* Previous: [CPU Scheduling](04_CPU_Scheduling.md)
* Next: [Classic Synchronization Problems](06_Classic_Sync_Problems.md)
* [Deadlocks](07_Deadlocks.md) is what can go wrong with several locks.

## Sources

Silberschatz, Galvin and Gagne, *Operating System Concepts* (10th ed.), ch. 6 (synchronization tools: the
critical-section problem, Peterson's solution, hardware support, mutex locks, semaphores, monitors) and ch. 7
(synchronization examples). Arpaci-Dusseau, *Operating Systems: Three Easy Pieces*, ch. 28 (locks), 30 (condition
variables) and 31 (semaphores).
