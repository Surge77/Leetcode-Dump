# Case Study: Logger and Rate Limiter

**Subject:** Low-Level Design and Machine Coding · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Two problems that come up together. **A logging framework:** callers log a message at a **level** (DEBUG, INFO, WARN,
ERROR); a `Logger` filters by its minimum level, formats the record through a **formatter**, and sends it to one or more
**appenders** (console, file, remote) behind an interface, so new destinations need no changes to the logger. Loggers
are obtained from a factory and shared by name; appending should not block the caller (asynchronous queue in real
frameworks). **A rate limiter / log deduplicator:** "print each message at most once every 10 seconds" (LeetCode 359) or
"allow N requests per user per window": keep per-key timestamps or counters, decide in O(1) amortized time, and evict
old state so memory stays bounded. Inject the clock, and make both thread-safe.

## Core Idea

```mermaid
classDiagram
    Logger --> Formatter
    Logger --> "*" Appender
    Appender <|.. ConsoleAppender
    Appender <|.. MemoryAppender
    Logger --> RateLimiter : optional, per message key
    class Level { DEBUG INFO WARN ERROR }
```

## Details

### Java solution

```java
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.LongSupplier;

enum Level { DEBUG, INFO, WARN, ERROR }
record LogRecord(long time, Level level, String logger, String message) {}

interface Formatter { String format(LogRecord r); }
interface Appender { void append(String line); }
final class MemoryAppender implements Appender {
    final List<String> lines = Collections.synchronizedList(new ArrayList<>());
    public void append(String line) { lines.add(line); }
}

// "Print each message at most once every `window` seconds" (LeetCode 359), bounded memory.
final class MessageRateLimiter {
    private final long window; private final Map<String, Long> lastPrinted = new ConcurrentHashMap<>();
    MessageRateLimiter(long window) { this.window = window; }
    boolean shouldPrint(long now, String message) {
        boolean[] allowed = {false};
        lastPrinted.compute(message, (k, last) -> {
            if (last == null || now - last >= window) { allowed[0] = true; return now; }
            return last;
        });
        return allowed[0];
    }
    void evictOlderThan(long now) { lastPrinted.values().removeIf(t -> now - t >= window); }
    int tracked() { return lastPrinted.size(); }
}

// N requests per key per sliding window (a sliding log of timestamps).
final class SlidingWindowLimiter {
    private final int limit; private final long window;
    private final Map<String, Deque<Long>> hits = new HashMap<>();
    SlidingWindowLimiter(int limit, long window) { this.limit = limit; this.window = window; }
    synchronized boolean allow(String key, long now) {
        Deque<Long> q = hits.computeIfAbsent(key, k -> new ArrayDeque<>());
        while (!q.isEmpty() && now - q.peekFirst() >= window) q.pollFirst();     // drop hits outside the window
        if (q.size() >= limit) return false;
        q.addLast(now);
        return true;
    }
}

final class Logger {
    private final String name; private final Level minLevel; private final Formatter formatter;
    private final List<Appender> appenders; private final LongSupplier clock; private final MessageRateLimiter dedup;
    Logger(String name, Level minLevel, Formatter f, List<Appender> appenders, LongSupplier clock, MessageRateLimiter dedup) {
        this.name = name; this.minLevel = minLevel; this.formatter = f; this.appenders = appenders; this.clock = clock; this.dedup = dedup;
    }
    void log(Level level, String message) {
        if (level.compareTo(minLevel) < 0) return;                              // filtered by level
        long now = clock.getAsLong();
        if (dedup != null && !dedup.shouldPrint(now, message)) return;         // suppress repeats
        String line = formatter.format(new LogRecord(now, level, name, message));
        appenders.forEach(a -> a.append(line));
    }
    void info(String m) { log(Level.INFO, m); }
    void debug(String m) { log(Level.DEBUG, m); }
    void error(String m) { log(Level.ERROR, m); }
}

final class LoggerFactory {                                                     // one logger per name, shared
    private static final Map<String, Logger> LOGGERS = new ConcurrentHashMap<>();
    static Logger get(String name, java.util.function.Function<String, Logger> maker) { return LOGGERS.computeIfAbsent(name, maker); }
}

class Main {
    public static void main(String[] args) {
        long[] now = {0};
        MemoryAppender out = new MemoryAppender();
        Formatter fmt = r -> r.time() + " " + r.level() + " [" + r.logger() + "] " + r.message();
        Logger log = LoggerFactory.get("orders", n -> new Logger(n, Level.INFO, fmt, List.of(out), () -> now[0], new MessageRateLimiter(10)));
        assert LoggerFactory.get("orders", n -> { throw new AssertionError("should be cached"); }) == log;

        log.debug("cache miss");                                  // below INFO: dropped
        log.info("order placed");
        now[0] = 3;  log.error("db timeout");
        now[0] = 5;  log.error("db timeout");                      // repeat within 10 s: suppressed
        now[0] = 13; log.error("db timeout");                      // 10 s after the last printed one: allowed
        assert out.lines.equals(List.of("0 INFO [orders] order placed", "3 ERROR [orders] db timeout", "13 ERROR [orders] db timeout"));

        MessageRateLimiter m = new MessageRateLimiter(10);
        assert m.shouldPrint(1, "foo") && m.shouldPrint(2, "bar") && !m.shouldPrint(3, "foo") && m.shouldPrint(11, "foo");
        m.evictOlderThan(25);
        assert m.tracked() == 0;                                    // memory stays bounded

        SlidingWindowLimiter api = new SlidingWindowLimiter(3, 60);
        assert api.allow("u1", 0) && api.allow("u1", 10) && api.allow("u1", 20);
        assert !api.allow("u1", 30);                                // 4th request inside the minute
        assert api.allow("u2", 30);                                 // limits are per key
        assert api.allow("u1", 60);                                 // the hit at 0 left the window
    }
}
```

### Design notes

* **Levels and filtering:** compare ordinal levels; check the level *before* building expensive messages (or accept a
  `Supplier<String>`), which is why frameworks offer `isDebugEnabled` and lazy arguments.
* **Appenders** follow the Strategy/Observer idea: the logger fans a record out to each; adding Kafka or a file is a new
  class. A **Chain of Responsibility** variant passes records through handlers per level.
* **Asynchronous logging:** a bounded queue and a background writer keep I/O off request threads; decide what happens
  when the queue is full (drop DEBUG first, or block).
* **Rate limiting** choices: fixed window (cheap, bursts at edges), sliding log (exact, memory per hit), sliding window
  counter or token bucket (approximate, constant memory); see the
  [system-design rate limiter](../../System_Design/case_studies/Rate_Limiter.md).

## Interview Questions

### Q: What are the requirements and core entities?

Logger: log messages with levels, filter below a configured level, format consistently, write to several destinations,
obtain named loggers, be thread-safe and cheap when disabled. Rate limiter: decide per key whether an event is allowed
within a time window, with bounded memory. Entities: Logger, Level, LogRecord, Formatter, Appender implementations,
LoggerFactory; RateLimiter with a clock.

*Follow-ups:* why a factory for loggers (one shared, configured instance per name instead of new objects everywhere).

### Q: Walk through logging a message.

The caller asks the logger for, say, ERROR; the logger checks the level threshold, optionally consults the deduplicating
rate limiter keyed by the message, builds a record with time, level, logger name and message, formats it once, and passes
the line to each appender. With asynchronous logging, the record goes into a queue and a background thread writes it.

*Follow-ups:* how do you add a new destination (implement Appender and register it in configuration; no logger code
changes).

### Q: Implement "print each message at most once every 10 seconds".

Keep a map from message to the time it was last printed. For a new event, allow it if the message is absent or at least 10
seconds have passed, updating the time; otherwise refuse. Each call is O(1) average. Memory grows with distinct messages,
so periodically evict entries older than the window (or keep a queue of recent messages and pop old ones).

*Follow-ups:* thread safety (use `ConcurrentHashMap.compute` so check-and-update is atomic per message, as above).

### Q: Which parts are likely to change, and which pattern handles them?

Destinations (Strategy-like Appenders), formats (Formatter strategy: plain text, JSON), filtering rules (a chain of filters),
and rate-limiting algorithms (strategy behind a RateLimiter interface). The logger itself stays small.

*Follow-ups:* how do you avoid logging personal data (a redacting formatter or filter applied before appenders).

## Gotchas

* Building the message string before checking the level wastes work on every disabled DEBUG call.
* Synchronous file or network appenders put I/O latency on every request.
* A limiter map that never evicts is a memory leak keyed by user input.
* `lastPrinted` updated by two threads without atomic check-and-set prints duplicates.

## Where I Used It

Not used in a project yet as a standalone component.

## Related

* [LLD index](../README.md)
* [System Design: Case Study: Rate Limiter](../../System_Design/case_studies/Rate_Limiter.md)
* [System Design: Observability](../../System_Design/10_Observability.md)

## Sources

LeetCode 359 ("Logger Rate Limiter") for the deduplication question shape. Apache Log4j 2 and Logback documentation
(loggers, levels, appenders, layouts, asynchronous logging). Gamma et al., *Design Patterns* (1994): Strategy, Chain of
Responsibility, Factory Method.
