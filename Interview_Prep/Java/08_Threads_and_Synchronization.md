# Threads and Synchronization

**Subject:** Core Java · **Status:** Draft · **Asked by:** both

## One-Minute Answer

A Java thread is created from a `Runnable` (or by extending `Thread`) and started with `start()`, which runs `run()`
on a new call stack; calling `run()` directly just runs it on the current thread. Threads share the heap, so shared
mutable state needs synchronization. **`synchronized`** gives mutual exclusion on an object's monitor lock *and*
visibility (changes made before releasing the lock are seen by the next thread that takes it). **`volatile`** gives
visibility and ordering for a single variable but **not atomicity**, so `count++` on a volatile is still a race.
**Atomic** classes (`AtomicInteger`) do lock-free compare-and-swap updates. `ReentrantLock` adds `tryLock`, timeouts
and fairness. The rules behind all of this are the **Java Memory Model**'s *happens-before* relationships.

## Core Idea

```mermaid
stateDiagram-v2
    [*] --> NEW
    NEW --> RUNNABLE : start()
    RUNNABLE --> BLOCKED : waiting to enter synchronized
    BLOCKED --> RUNNABLE : lock acquired
    RUNNABLE --> WAITING : wait(), join(), park()
    RUNNABLE --> TIMED_WAITING : sleep(ms), wait(ms)
    WAITING --> RUNNABLE : notify(), unpark, thread ends
    TIMED_WAITING --> RUNNABLE : timeout or notify
    RUNNABLE --> TERMINATED : run() returns
```

`Thread.getState()` returns exactly these six states.

## Details

### Races and their fixes, checked

```java
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.locks.ReentrantLock;

class Counter {
    private int value = 0;
    synchronized void increment() { value++; }        // one thread at a time on this object's monitor
    synchronized int get() { return value; }
}

class Main {
    static volatile boolean running = true;           // visibility: the worker sees the change promptly

    static void runAll(Runnable task, int threads) throws InterruptedException {
        List<Thread> pool = new ArrayList<>();
        for (int i = 0; i < threads; i++) pool.add(new Thread(task));
        for (Thread t : pool) t.start();
        for (Thread t : pool) t.join();                // join: wait for completion (and see its writes)
    }

    public static void main(String[] args) throws Exception {
        Counter counter = new Counter();
        runAll(() -> { for (int i = 0; i < 10_000; i++) counter.increment(); }, 8);
        assert counter.get() == 80_000;

        AtomicInteger atomic = new AtomicInteger();
        runAll(() -> { for (int i = 0; i < 10_000; i++) atomic.incrementAndGet(); }, 8);   // CAS, no lock
        assert atomic.get() == 80_000;

        ReentrantLock lock = new ReentrantLock();
        int[] shared = {0};
        runAll(() -> {
            for (int i = 0; i < 10_000; i++) {
                lock.lock();
                try { shared[0]++; } finally { lock.unlock(); }          // always unlock in finally
            }
        }, 8);
        assert shared[0] == 80_000;

        Thread worker = new Thread(() -> { while (running) Thread.onSpinWait(); });
        assert worker.getState() == Thread.State.NEW;
        worker.start();
        running = false;                               // without volatile this loop might never see the change
        worker.join(5_000);
        assert worker.getState() == Thread.State.TERMINATED;

        Thread sleeper = new Thread(() -> {
            try { Thread.sleep(10_000); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        });
        sleeper.start();
        sleeper.interrupt();                           // cooperative cancellation: sleep() throws, the thread ends
        sleeper.join(5_000);
        assert !sleeper.isAlive();
    }
}
```

A plain `int` incremented by 8 threads without any of these typically ends well below 80,000, but that result is
non-deterministic, so it is not asserted here.

### `synchronized`, `volatile`, atomics: what each guarantees

| Tool | Mutual exclusion | Visibility | Atomic compound ops | Notes |
|---|---|---|---|---|
| `synchronized` | Yes | Yes (on lock release/acquire) | Yes, for the block | Reentrant; simple; cannot time out |
| `volatile` | No | Yes | No (`x++` still races) | Flags, publication of immutable objects |
| `AtomicInteger`/`AtomicReference` | No (lock-free) | Yes | Yes, single variable (CAS) | Counters, sequences |
| `ReentrantLock` | Yes | Yes | Yes, for the guarded section | `tryLock`, timeouts, fairness, several conditions |
| `ReadWriteLock` / `StampedLock` | Readers shared, writer exclusive | Yes | Yes | Read-heavy data |

### Happens-before, in one paragraph

Without synchronization, the compiler and CPU may reorder operations and keep values in caches, so one thread may
never see another's writes. The Java Memory Model guarantees visibility only along *happens-before* edges: unlocking a
monitor happens-before the next lock of it; a write to a `volatile` happens-before every later read of it;
`Thread.start()` happens-before the started thread's actions; a thread's actions happen-before another thread returns
from `join()` on it. Everything correct about concurrent Java code is justified by one of these edges.

### Coordination

* `wait()`/`notifyAll()` must be called while holding the object's monitor and used in a `while` loop re-checking the
  condition; in new code prefer `BlockingQueue`, `CountDownLatch`, `Semaphore` and `CompletableFuture`.
* **Deadlock** in Java is the same four conditions as anywhere: avoid it with a fixed lock order or `tryLock` with a
  timeout; `jstack` shows deadlocked threads.
* **Thread safety by design:** immutability, confinement (each thread owns its data), and `ThreadLocal` remove the
  need for locks altogether.

## Interview Questions

### Q: `start()` vs `run()`, and Runnable vs extending Thread?

`start()` asks the JVM to create a new thread, which then calls `run()`; calling `run()` directly executes it on the
current thread like any method. Implementing `Runnable` (or `Callable`) is preferred: the class can still extend
something else, the task is separated from the thread that runs it, and it can be submitted to an executor.

*Follow-ups:* can you call `start()` twice (no: `IllegalThreadStateException`).

### Q: `synchronized` vs `volatile`?

`synchronized` provides mutual exclusion and visibility: only one thread runs the block at a time, and its writes are
visible to the next thread acquiring the same lock. `volatile` provides only visibility and ordering for one variable:
every read sees the latest write, but read-modify-write sequences such as `count++` are not atomic. Use `volatile` for
simple flags or publishing a reference; use locks or atomics for compound updates.

*Follow-ups:* what does a static `synchronized` method lock on (the `Class` object, not an instance).

### Q: How do atomic classes work without locks?

They use the CPU's compare-and-swap instruction: read the current value, compute the new one, and write it only if
the value is still what was read, retrying otherwise. Uncontended updates are very cheap and no thread ever blocks
holding a lock. Under heavy contention, retries add up; `LongAdder` spreads updates over several cells for hot
counters.

*Follow-ups:* what is the ABA problem (a value changes from A to B and back to A, so CAS succeeds wrongly;
`AtomicStampedReference` adds a version).

### Q: What is the difference between `wait()` and `sleep()`?

`wait()` is called on an object while holding its monitor; it releases the lock and suspends the thread until
`notify`/`notifyAll` or a timeout. `sleep()` is a static `Thread` method that pauses the current thread for a time
without releasing any locks it holds. `wait` is for coordination on a condition; `sleep` is for pausing.

*Follow-ups:* why must `wait` be in a loop (spurious wake-ups, and another thread may have changed the condition before
this one reacquired the lock).

## Gotchas

* `volatile int count; count++` is a race.
* Synchronizing on different lock objects (or on a new object each call) protects nothing.
* Holding a lock while calling out to unknown code invites deadlock.
* Swallowing `InterruptedException` breaks cancellation; restore the flag.

## Where I Used It

[ledger-engine](https://github.com/Surge77/ledger-engine) handles concurrent transfers with database row locks rather
than Java locks, since several JVMs can run the same code. Its load test measures 32 threads: about 1,990 transfers per
second on disjoint accounts.

## Related

* [Core Java index](README.md)
* Previous: [Exceptions](07_Exceptions.md)
* Next: [Executors, Futures and Virtual Threads](09_Executors_and_CompletableFuture.md)
* [OS: Synchronization](../OS/05_Synchronization.md) and [OS: Threads](../OS/03_Threads.md)

## Sources

Brian Goetz et al., *Java Concurrency in Practice*, ch. 2-3 (thread safety, sharing objects, visibility, volatile) and
ch. 13-16 (explicit locks, atomic variables, the Java Memory Model). *The Java Language Specification* (SE 17), ch. 17
(threads and locks, happens-before). Oracle, `java.lang.Thread.State` API documentation.
