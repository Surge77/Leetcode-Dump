# Executors, Futures and Virtual Threads

**Subject:** Core Java · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Creating a thread per task is expensive and unbounded, so Java separates *tasks* from *threads* with the
**`ExecutorService`**: you submit `Runnable`s or `Callable`s (tasks that return a value or throw) to a **thread pool**
and get back a **`Future`** you can wait on. Pools come from `Executors` (fixed, cached, single, scheduled) or
`ThreadPoolExecutor` directly, where you choose core and maximum sizes, the queue, and what happens when it is full;
always shut pools down. **`CompletableFuture`** builds asynchronous pipelines without blocking: `supplyAsync`, then
`thenApply`/`thenCompose`/`thenCombine`, `allOf` to join several, `exceptionally`/`handle` for errors, and
`orTimeout` for deadlines. Java 21's **virtual threads** make blocking code cheap again: millions of lightweight
threads scheduled onto a few carrier threads.

## Core Idea

```text
submit(task) --> [ work queue ] --> worker 1  -> Future<T> completes
                                --> worker 2
                                --> worker N (pool size)

CompletableFuture: supplyAsync(fetchUser) --thenCombine(fetchOrders)--> thenApply(render) --exceptionally(fallback)
```

## Details

### Pools, futures and async pipelines, checked

```java
import java.util.List;
import java.util.concurrent.*;
import java.util.stream.IntStream;

class Main {
    public static void main(String[] args) throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(4);
        try {
            Future<Integer> square = pool.submit(() -> 7 * 7);              // a Callable returns a value
            assert square.get(5, TimeUnit.SECONDS) == 49;

            List<Callable<Integer>> tasks = IntStream.rangeClosed(1, 10).<Callable<Integer>>mapToObj(i -> () -> i * i).toList();
            int sum = 0;
            for (Future<Integer> f : pool.invokeAll(tasks)) sum += f.get();
            assert sum == 385;                                              // 1 + 4 + ... + 100

            Future<Integer> failing = pool.submit(() -> { if (true) throw new IllegalStateException("boom"); return 1; });
            try {
                failing.get();
                assert false;
            } catch (ExecutionException e) {
                assert e.getCause() instanceof IllegalStateException;       // the task's exception, wrapped
            }

            CompletableFuture<String> user = CompletableFuture.supplyAsync(() -> "asha", pool);
            CompletableFuture<Integer> orders = CompletableFuture.supplyAsync(() -> 3, pool);
            String page = user.thenCombine(orders, (u, n) -> u + " has " + n + " orders")   // run in parallel, combine
                              .thenApply(String::toUpperCase)
                              .get(5, TimeUnit.SECONDS);
            assert page.equals("ASHA HAS 3 ORDERS");

            String recovered = CompletableFuture.supplyAsync(() -> { throw new RuntimeException("db down"); }, pool)
                .thenApply(Object::toString)
                .exceptionally(e -> "cached profile")                        // fallback on failure
                .get(5, TimeUnit.SECONDS);
            assert recovered.equals("cached profile");

            CompletableFuture<Void> all = CompletableFuture.allOf(
                CompletableFuture.runAsync(() -> {}, pool), CompletableFuture.runAsync(() -> {}, pool));
            all.get(5, TimeUnit.SECONDS);
            assert all.isDone() && !all.isCompletedExceptionally();

            CompletableFuture<String> slow = new CompletableFuture<String>().orTimeout(50, TimeUnit.MILLISECONDS);
            try {
                slow.get();
                assert false;
            } catch (ExecutionException e) {
                assert e.getCause() instanceof TimeoutException;              // a deadline, not an infinite wait
            }
        } finally {
            pool.shutdown();                                                 // stop accepting tasks, finish queued ones
            assert pool.awaitTermination(5, TimeUnit.SECONDS);
        }
    }
}
```

### Choosing a pool

| Factory | Threads | Queue | Risk |
|---|---|---|---|
| `newFixedThreadPool(n)` | Exactly n | Unbounded `LinkedBlockingQueue` | Queue grows without limit under overload |
| `newCachedThreadPool()` | Grows as needed, idle ones die after 60 s | Hand-off (`SynchronousQueue`) | Unbounded threads under load |
| `newSingleThreadExecutor()` | 1 | Unbounded | Tasks run strictly in order |
| `newScheduledThreadPool(n)` | n | Delay queue | Periodic jobs |
| `new ThreadPoolExecutor(core, max, keepAlive, queue, handler)` | You decide | Bounded if you choose | The production choice: bound the queue and pick a rejection policy (`CallerRunsPolicy` slows producers) |

Sizing: about the number of cores for CPU-bound work; more for I/O-bound work, roughly `cores x (1 + wait time /
compute time)`. Separate pools for separate dependencies (bulkheads) so one slow service cannot take every thread.

### Virtual threads (Java 21)

```text
try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
    for (int i = 0; i < 100_000; i++) {
        executor.submit(() -> { Thread.sleep(1000); return fetch(); });   // 100k blocking tasks, a few OS threads
    }
}
```

A virtual thread is a cheap Java object, not an OS thread. When it blocks on I/O or `sleep`, it is unmounted from its
carrier OS thread, which runs another virtual thread. This brings back simple blocking code (one thread per request)
at the scale that used to need reactive or async code. Do not pool virtual threads; create one per task. Before Java
24, blocking inside `synchronized` pinned the carrier thread, so prefer `ReentrantLock` there. (This block is not run:
the CI JDK is 17.)

## Interview Questions

### Q: Why use an ExecutorService instead of creating threads?

Threads are expensive to create and each takes stack memory; creating one per task under load exhausts the machine.
An executor reuses a bounded set of threads, queues tasks, returns futures for results and exceptions, supports
scheduling, and gives one place to shut everything down. It also separates what to run from how it runs, so you can
change the pool without touching the tasks.

*Follow-ups:* `shutdown()` vs `shutdownNow()` (finish queued tasks vs interrupt running ones and return the queued
ones).

### Q: Runnable vs Callable, and what does Future.get() do?

`Runnable.run()` returns nothing and cannot throw checked exceptions; `Callable.call()` returns a value and can throw.
Submitting a `Callable` returns a `Future`; `get()` blocks until the result is ready, rethrows any failure wrapped in
`ExecutionException`, and should be given a timeout. `cancel(true)` interrupts the running task.

*Follow-ups:* why is blocking on `get()` inside a pool task dangerous (with a small pool, tasks waiting on each other
can deadlock the pool).

### Q: CompletableFuture: thenApply vs thenCompose vs thenCombine?

`thenApply` transforms a result synchronously (`map`). `thenCompose` chains another asynchronous step that itself
returns a `CompletableFuture` (`flatMap`), avoiding nested futures. `thenCombine` waits for two independent futures
and merges their results. Add `exceptionally` or `handle` for errors, `orTimeout` or `completeOnTimeout` for deadlines,
and pass your own executor rather than relying on the common pool for blocking work.

*Follow-ups:* `allOf` vs `anyOf` (wait for all vs the first to complete).

### Q: What are virtual threads, and when do they help?

Virtual threads (Java 21) are lightweight threads managed by the JVM and multiplexed onto a small pool of OS carrier
threads; when one blocks on I/O it is parked and its carrier runs others. They help I/O-bound servers that spend most
time waiting (database calls, HTTP calls), letting simple thread-per-request code handle huge concurrency. They do not
speed up CPU-bound work.

*Follow-ups:* how is this different from an async framework (same scalability, but you write ordinary blocking code and
get normal stack traces).

## Gotchas

* Forgetting `shutdown()` keeps the JVM alive with non-daemon pool threads.
* `newFixedThreadPool` with an unbounded queue turns overload into an `OutOfMemoryError` later.
* Exceptions in `execute(Runnable)` tasks go to the uncaught handler; in `submit` tasks they hide inside the `Future`
  until someone calls `get()`.
* `CompletableFuture`'s default common pool is shared by the whole JVM; do not block it with I/O.

## Where I Used It

[AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) runs reviews on Kafka consumer threads rather than on
webhook request threads. Its LLM calls are slow and blocking, which is exactly the workload where pools and virtual
threads matter.

## Related

* [Core Java index](README.md)
* Previous: [Threads and Synchronization](08_Threads_and_Synchronization.md)
* Next: [Lambdas and Streams](10_Lambdas_and_Streams.md)
* [System Design: Reliability](../System_Design/08_Reliability_and_Rate_Limiting.md) for timeouts and bulkheads.

## Sources

Brian Goetz et al., *Java Concurrency in Practice*, ch. 6 (task execution) and ch. 8 (applying thread pools: sizing,
saturation policies). Oracle, `java.util.concurrent` API documentation (`ExecutorService`, `ThreadPoolExecutor`,
`CompletableFuture`). JEP 444 (virtual threads, Java 21) and JEP 491 (synchronize virtual threads without pinning).
