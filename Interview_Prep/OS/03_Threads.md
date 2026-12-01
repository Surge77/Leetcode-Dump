# Threads

**Subject:** Operating Systems · **Status:** Draft · **Asked by:** service

## One-Minute Answer

A **thread** is a unit of execution inside a process. Threads of one process share its address space (code, heap,
globals) and open files, but each has its own **stack, registers and program counter**. That makes threads cheaper
to create and switch than processes and lets them share data directly, at the price of needing synchronization for
anything shared. **User-level threads** are managed by a library without kernel knowledge (fast, but one blocking
call blocks them all); **kernel-level threads** are scheduled by the OS (can run on several cores). Mapping models:
many-to-one, one-to-one (Linux, Windows, Java's platform threads) and many-to-many (Go goroutines, Java virtual
threads). **Concurrency** is making progress on several tasks over time; **parallelism** is running them at the same
instant on several cores.

## Core Idea

| | Shared by all threads of a process | Private to each thread |
|---|---|---|
| Memory | Code, heap, global and static data | Stack (local variables, return addresses) |
| Resources | Open files, sockets, signal handlers, working directory | Registers, program counter, thread-local storage |
| Identity | PID | Thread id, scheduling priority and state |

| | Process | Thread |
|---|---|---|
| Address space | Own | Shared with its process |
| Creation and switch cost | High (new page tables, TLB flush) | Low |
| Communication | IPC (pipes, sockets, shared memory) | Ordinary shared variables |
| A crash | Kills only that process | Kills the whole process |

## Details

### Threading models

* **Many-to-one:** many user threads on one kernel thread. Cheap switches in user space, but a blocking system call
  blocks the process and there is no parallelism. Old "green threads".
* **One-to-one:** each user thread is a kernel thread. True parallelism and independent blocking; creating thousands
  costs kernel memory. Linux (NPTL), Windows, Java platform threads.
* **Many-to-many:** M user threads multiplexed on N kernel threads by a user-space scheduler. Millions of cheap
  threads, with blocking calls handled by parking the user thread. Go's goroutines, Erlang processes, Java 21
  virtual threads.

### Shared data needs a lock

```python
import threading

counter = 0
lock = threading.Lock()


def work(n):
    global counter
    for _ in range(n):
        with lock:                     # counter += 1 is read, add, write: not atomic without the lock
            counter += 1


threads = [threading.Thread(target=work, args=(10_000,)) for _ in range(8)]
for t in threads:
    t.start()
for t in threads:
    t.join()                           # wait for every thread to finish
assert counter == 80_000
```

Without the lock, two threads can read the same old value and both write `old + 1`, losing an increment (a race
condition). See [Synchronization](05_Synchronization.md).

### Why more threads can be slower

* **Contention:** threads wait on the same lock, so the work is effectively serial plus locking overhead.
* **Context switching:** more runnable threads than cores means constant switching and cold caches.
* **False sharing:** two threads write different variables on the same cache line, which bounces between cores.
* **Amdahl's law:** if a fraction `s` of the work is serial, the speedup on `n` cores is at most
  `1 / (s + (1 - s) / n)`. With 10% serial work, 8 cores give at most about 4.7x, and no number of cores beats 10x.
* **Python's GIL:** in CPython only one thread runs Python bytecode at a time, so threads speed up I/O-bound work but
  not CPU-bound work (use processes); Python 3.13 adds an optional free-threaded build.

```python
def amdahl(serial_fraction, cores):
    return 1 / (serial_fraction + (1 - serial_fraction) / cores)


assert round(amdahl(0.1, 8), 1) == 4.7
assert amdahl(0.1, 10**9) < 10
```

### Concurrency vs parallelism

Concurrency is about structure: several tasks in progress, interleaved, possibly on one core (a single-threaded
event loop serving thousands of connections is concurrent). Parallelism is about execution: tasks literally running
at the same time on multiple cores. You can have concurrency without parallelism, and data-parallel work (one task
split across cores) without much concurrency in the design.

## Interview Questions

### Q: Process vs thread: what do threads share and what do they not?

Threads of a process share its code, heap, global variables, open files and sockets; each thread has its own stack,
registers, program counter and thread-local storage. Processes share nothing by default and must use IPC. Threads
are cheaper to create and switch and communicate through memory, but a bug in one (a crash, memory corruption)
affects the whole process.

*Follow-ups:* why do browsers use a process per tab (isolation: one tab crashing or being compromised does not take
the others down).

### Q: User-level vs kernel-level threads, and the many-to-one, one-to-one and many-to-many models.

User-level threads are scheduled by a library in user space; the kernel sees one thread, so switches are cheap but
one blocking call stops all of them and they cannot use several cores. Kernel threads are scheduled by the OS: they
run in parallel and block independently but cost more. Many-to-one maps all user threads to one kernel thread;
one-to-one maps each to its own; many-to-many multiplexes many user threads over a pool of kernel threads.

*Follow-ups:* which model do Java virtual threads use (many-to-many: virtual threads are mounted on a small pool of
carrier platform threads and unmounted when they block).

### Q: Why can multithreading slow a program down?

Threads add costs: lock contention serializes work, context switches and cache misses grow when there are more
runnable threads than cores, false sharing makes cores fight over cache lines, and the serial part of the work caps
the speedup (Amdahl's law). In CPython, the GIL also stops threads from running Python code in parallel.

*Follow-ups:* how many threads for CPU-bound work (about one per core); for I/O-bound work (more, sized by how long
each waits).

### Q: Concurrency vs parallelism?

Concurrency is dealing with many things at once by interleaving them, which can happen on a single core.
Parallelism is doing many things at once, which needs multiple cores. Node.js on one thread is concurrent but not
parallel; a matrix multiplication split over 8 cores is parallel.

*Follow-ups:* is async/await concurrency or parallelism (concurrency: one event loop interleaves tasks at `await`
points).

## Gotchas

* A crash in one thread (an uncaught segmentation fault) kills the whole process.
* `counter++` is not atomic in Java, C or Python.
* Thread-local storage is per thread, so values set in one request handler leak into the next request served by
  the same pooled thread unless cleared.
* Starting a thread per request does not scale; use a pool, an event loop, or virtual threads.

## Where I Used It

[AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) decouples GitHub webhooks from LLM reviews through
Kafka, so slow reviews run on consumer threads and never block the request threads. strata uses group commit: many
writer threads share one log record and one `fsync`, and readers never wait on an `fsync`.

## Related

* [Operating Systems index](README.md)
* Previous: [Processes](02_Processes.md)
* Next: [CPU Scheduling](04_CPU_Scheduling.md)
* [Synchronization](05_Synchronization.md)

## Sources

Silberschatz, Galvin and Gagne, *Operating System Concepts* (10th ed.), ch. 4 (threads and concurrency: multicore
programming, Amdahl's law, multithreading models, thread libraries, implicit threading). Arpaci-Dusseau, *Operating
Systems: Three Easy Pieces*, ch. 26-27 (concurrency and the thread API). Python documentation, `threading` and "Free-
threaded CPython".
