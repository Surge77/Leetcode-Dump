# Exceptions

**Subject:** Core Java · **Status:** Draft · **Asked by:** service

## One-Minute Answer

Everything thrown in Java extends `Throwable`. **`Error`** signals problems the application should not try to handle
(`OutOfMemoryError`, `StackOverflowError`). **`Exception`** covers the rest: **checked** exceptions (subclasses of
`Exception` that are not `RuntimeException`, such as `IOException` and `SQLException`) must be caught or declared with
`throws`, so the compiler forces callers to plan for recoverable conditions; **unchecked** exceptions
(`RuntimeException` and its subclasses: `NullPointerException`, `IllegalArgumentException`) signal programming errors
and need no declaration. `try`/`catch`/`finally` handles them; **try-with-resources** closes any `AutoCloseable`
automatically, in reverse order, even when the body throws, keeping secondary failures as **suppressed** exceptions.
Good practice: catch specific exceptions, wrap them with context while keeping the **cause**, and never swallow them.

## Core Idea

```text
Throwable
├── Error                      OutOfMemoryError, StackOverflowError      (don't catch)
└── Exception                  IOException, SQLException, InterruptedException   (checked)
    └── RuntimeException       NullPointerException, IllegalArgumentException,
                               IllegalStateException, IndexOutOfBoundsException,
                               ArithmeticException, ConcurrentModificationException (unchecked)
```

## Details

### Exceptions in action

```java
import java.util.ArrayList;
import java.util.List;

class InsufficientFundsException extends Exception {           // custom checked exception
    private final long shortBy;
    InsufficientFundsException(long shortBy) {
        super("insufficient funds, short by " + shortBy);
        this.shortBy = shortBy;
    }
    long shortBy() { return shortBy; }
}

class Resource implements AutoCloseable {
    static final List<String> LOG = new ArrayList<>();
    private final String name;
    private final boolean failOnClose;
    Resource(String name, boolean failOnClose) { this.name = name; this.failOnClose = failOnClose; LOG.add("open " + name); }
    @Override public void close() {
        LOG.add("close " + name);
        if (failOnClose) throw new IllegalStateException("close failed: " + name);
    }
}

class Main {
    static void withdraw(long balance, long amount) throws InsufficientFundsException {
        if (amount > balance) throw new InsufficientFundsException(amount - balance);
    }

    static int parsePort(String raw) {
        try {
            return Integer.parseInt(raw);
        } catch (NumberFormatException e) {
            throw new IllegalArgumentException("bad port: " + raw, e);        // wrap with context, keep the cause
        }
    }

    public static void main(String[] args) {
        try {
            withdraw(100, 250);
            assert false;
        } catch (InsufficientFundsException e) {
            assert e.shortBy() == 150 && e.getMessage().contains("150");
        }

        try {
            parsePort("80a");
            assert false;
        } catch (IllegalArgumentException e) {
            assert e.getCause() instanceof NumberFormatException;           // the root cause is preserved
        }

        try (Resource a = new Resource("db", false); Resource b = new Resource("file", true)) {
            Resource.LOG.add("work");
            throw new RuntimeException("body failed");
        } catch (RuntimeException e) {
            assert e.getMessage().equals("body failed");                    // the body's exception wins...
            assert e.getSuppressed().length == 1;                           // ...the close failure is attached
            assert e.getSuppressed()[0].getMessage().equals("close failed: file");
        }
        assert Resource.LOG.equals(List.of("open db", "open file", "work", "close file", "close db"));  // reverse order

        try {
            Object o = "text";
            Integer n = (Integer) o;
            assert false : n;
        } catch (ClassCastException | NullPointerException e) {            // multi-catch
            assert e instanceof ClassCastException;
        }
    }
}
```

### Best practices

* **Catch specific exceptions** where you can actually handle them; let others propagate.
* **Never swallow:** an empty `catch` hides bugs. At minimum log with context and rethrow.
* **Wrap at boundaries** to the abstraction level of the caller (`SQLException` → `RepositoryException`), passing the
  original as the cause.
* **Do not use exceptions for control flow** (they are slow to create because they capture the stack trace).
* **Clean up with try-with-resources**, not `finally` blocks that can themselves throw and hide the original error.
* **Checked or unchecked for your own exceptions:** checked when the caller can reasonably recover and must decide
  (insufficient funds); unchecked for violated preconditions and bugs. Many modern frameworks (Spring) use unchecked
  exceptions throughout.
* **Restore the interrupt flag** when catching `InterruptedException`: `Thread.currentThread().interrupt()`.

### `throw` vs `throws`, and `finally`

`throw` raises an exception object; `throws` in a method signature declares checked exceptions it may raise. A
`finally` block runs after `try`/`catch` in every case except a JVM exit or a dying thread; a `return` in `finally`
overrides the try's return value and silently discards any exception, so never put one there.

## Interview Questions

### Q: Checked vs unchecked exceptions?

Checked exceptions extend `Exception` but not `RuntimeException`; the compiler requires them to be caught or declared,
which suits recoverable situations the caller must handle (a missing file, a failed network call). Unchecked exceptions
extend `RuntimeException` (or are `Error`s); they indicate programming mistakes or violated preconditions and are not
enforced by the compiler.

*Follow-ups:* is `InterruptedException` checked (yes; handle it by stopping work and restoring the interrupt flag).

### Q: What does try-with-resources do, and what are suppressed exceptions?

It declares resources that implement `AutoCloseable` in the `try` header and closes them automatically when the block
exits, normally or by exception, in the reverse order of opening. If the body throws and a `close` also throws, the
body's exception is the one propagated, and the close failure is attached to it as a suppressed exception
(`getSuppressed()`), so neither is lost.

*Follow-ups:* what was wrong with closing in `finally` (an exception from `close` replaced the original one).

### Q: How do you design custom exceptions?

Extend `Exception` for recoverable, checked conditions or `RuntimeException` for programming errors; give them a clear
name ending in `Exception`, a useful message, fields for structured data (an error code, the shortfall), and
constructors that accept a cause so wrapping keeps the root error. Do not create one per method; create one per
meaningful failure the caller handles differently.

*Follow-ups:* how do REST APIs turn exceptions into responses (a central exception handler mapping exception types to
status codes and error bodies, such as Spring's `@ControllerAdvice`).

### Q: final, finally, finalize?

`final` is a modifier for constants, non-overridable methods and non-extendable classes. `finally` is the block that
runs after `try`/`catch` for cleanup. `finalize` was a garbage-collector hook, unreliable and deprecated; use
try-with-resources or `Cleaner` instead. See also [OOP: Java Specifics](../OOP/08_Java_Specifics.md).

*Follow-ups:* does `finally` run after `System.exit()` (no).

## Gotchas

* Catching `Exception` or `Throwable` broadly also catches bugs you wanted to see.
* `e.printStackTrace()` in a server writes to stderr without context; use the logger with the exception as the last
  argument.
* Losing the cause: `throw new MyException(e.getMessage())` drops the original stack trace; pass `e`.
* Overriding methods cannot declare broader checked exceptions than the method they override.

## Where I Used It

Not used in a project yet as a standalone exercise. [ledger-engine](https://github.com/Surge77/ledger-engine) uses a
bounded retry on transient lock and deadlock errors, which is a case of telling recoverable failures from permanent
ones.

## Related

* [Core Java index](README.md)
* Previous: [Generics](06_Generics.md)
* Next: [Threads and Synchronization](08_Threads_and_Synchronization.md)

## Sources

Oracle, *The Java Tutorials*, "Exceptions" lesson (the catch or specify requirement, try-with-resources, chained
exceptions). Bloch, *Effective Java* (3rd ed.), items 69-77 (use exceptions only for exceptional conditions; checked vs
runtime exceptions; favor standard exceptions; include failure-capture information; don't ignore exceptions) and item 9
(prefer try-with-resources to try-finally).
