# Classic Synchronization Problems

**Subject:** Operating Systems · **Status:** Draft · **Asked by:** both

## One-Minute Answer

Three textbook problems test whether you can apply locks and semaphores. **Producer-consumer (bounded buffer):**
producers add items to a fixed-size buffer, consumers remove them; use a semaphore `empty` (free slots, starts at
N), a semaphore `full` (filled slots, starts at 0) and a mutex around the buffer itself. **Readers-writers:** many
readers may read at once, but a writer needs exclusive access; the simple solution can starve writers, so a fair
version blocks new readers once a writer is waiting. **Dining philosophers:** five philosophers each need both
neighbouring forks; if all pick up the left fork first they deadlock. Fixes: number the forks and always take the
lower-numbered one first, allow at most four at the table, or pick up both forks atomically.

## Core Idea

| Problem | Shared state | What goes wrong without care | Standard fix |
|---|---|---|---|
| Bounded buffer | Fixed-size queue | Overflow, underflow, corrupted queue | `empty` and `full` counting semaphores plus a mutex |
| Readers-writers | Data read often, written rarely | Writer starvation, or readers blocked needlessly | Read-write lock with writer preference or fair queueing |
| Dining philosophers | Five forks between five philosophers | Deadlock (everyone holds one fork), starvation | Global lock ordering, a seat limit, or atomic acquisition |

## Details

### Bounded buffer with semaphores

```python
import threading
from collections import deque

N = 3
buffer = deque()
mutex = threading.Lock()
empty = threading.Semaphore(N)        # free slots
full = threading.Semaphore(0)         # filled slots
consumed = []


def producer(items):
    for item in items:
        empty.acquire()               # wait for a free slot (blocks when the buffer is full)
        with mutex:
            buffer.append(item)
            assert len(buffer) <= N
        full.release()                # one more filled slot


def consumer(count):
    for _ in range(count):
        full.acquire()                # wait for an item (blocks when the buffer is empty)
        with mutex:
            item = buffer.popleft()
        empty.release()
        consumed.append(item)


p = threading.Thread(target=producer, args=(range(20),))
c = threading.Thread(target=consumer, args=(20,))
p.start()
c.start()
p.join()
c.join()
assert consumed == list(range(20))    # one producer, one consumer: FIFO order is preserved
```

Order matters: acquiring `mutex` **before** `empty` deadlocks when the buffer is full (the producer sleeps holding
the mutex the consumer needs). In practice you reach for `queue.Queue(maxsize=N)` in Python or
`ArrayBlockingQueue` in Java, which implement exactly this.

### Readers-writers

```text
first readers-writers (readers preferred):
reader:  lock(m); readers += 1; if readers == 1: wait(write); unlock(m)
         ... read ...
         lock(m); readers -= 1; if readers == 0: signal(write); unlock(m)
writer:  wait(write); ... write ...; signal(write)
```

The first reader locks writers out and the last reader lets them in. A steady stream of readers starves writers.
The second variant gives writers priority (a waiting writer blocks new readers), which can starve readers; fair
versions queue both in arrival order. Java's `ReentrantReadWriteLock` and POSIX `pthread_rwlock_t` provide this.

### Dining philosophers without deadlock

```python
import threading

forks = [threading.Lock() for _ in range(5)]
meals = [0] * 5


def philosopher(i, rounds=50):
    left, right = i, (i + 1) % 5
    first, second = min(left, right), max(left, right)     # global order breaks the circular wait
    for _ in range(rounds):
        with forks[first]:
            with forks[second]:
                meals[i] += 1


diners = [threading.Thread(target=philosopher, args=(i,)) for i in range(5)]
for d in diners:
    d.start()
for d in diners:
    d.join(timeout=10)
assert not any(d.is_alive() for d in diners), "deadlocked"
assert meals == [50] * 5
```

Philosopher 4 needs forks 4 and 0, so it takes fork 0 first, unlike everyone else. That single asymmetry makes a
cycle of "holding one, waiting for the next" impossible, which removes the circular-wait condition for deadlock.

## Interview Questions

### Q: Producer-consumer with a bounded buffer using semaphores.

Three primitives: `empty` initialized to the buffer size, `full` initialized to 0, and a mutex. A producer does
`wait(empty); lock; insert; unlock; signal(full)`. A consumer does `wait(full); lock; remove; unlock;
signal(empty)`. The semaphores count slots and block producers on a full buffer and consumers on an empty one; the
mutex protects the buffer's internal state.

*Follow-ups:* why not one mutex and busy-checking the size (wasted CPU and races between the check and the
action); what breaks if you swap `wait(empty)` and `lock` (deadlock on a full buffer).

### Q: Readers-writers, and how to avoid starving writers.

Allow concurrent readers, give writers exclusive access. The simple solution lets readers in whenever any reader is
active, so writers can wait forever under constant reads. Prefer writers by making new readers wait once a writer is
queued, or use a fair lock that serves requests in arrival order.

*Follow-ups:* where does this appear in databases (shared and exclusive locks; MVCC avoids it by letting readers
use a snapshot).

### Q: Dining philosophers: why it deadlocks and three fixes.

If every philosopher picks up the left fork at the same moment, each holds one fork and waits for a neighbour who
will never release: all four Coffman conditions hold, including circular wait. Fixes: impose a global order on forks
(always pick up the lower-numbered first), let at most four sit at once (a counting semaphore of 4), or have a
philosopher pick up both forks only when both are free (inside a monitor), which removes hold-and-wait.

*Follow-ups:* does the ordering fix prevent starvation (not by itself; a fair lock or a waiter queue does).

## Gotchas

* Semaphore order in producer-consumer: counting semaphore first, mutex second.
* Solving dining philosophers with "put the fork down and retry" can livelock: everyone keeps picking up and putting
  down in step.
* A read-write lock is slower than a plain mutex when critical sections are short; measure first.

## Where I Used It

Not used in a project yet as a standalone exercise. [AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) is
a producer-consumer system at a larger scale: GitHub webhooks produce events into Kafka, and decoupled consumers
review them.

## Related

* [Operating Systems index](README.md)
* Previous: [Synchronization](05_Synchronization.md)
* Next: [Deadlocks](07_Deadlocks.md)
* [System Design: Queues, the Outbox Pattern and Dead-Letter Queues](../System_Design/07_Queues_Outbox_DLQ.md)

## Sources

Silberschatz, Galvin and Gagne, *Operating System Concepts* (10th ed.), ch. 7 (synchronization examples: the
bounded-buffer, readers-writers and dining-philosophers problems). Arpaci-Dusseau, *Operating Systems: Three Easy
Pieces*, ch. 30-31 (condition variables, semaphores, the producer/consumer problem, dining philosophers). Dijkstra,
"Hierarchical Ordering of Sequential Processes" (1971).
