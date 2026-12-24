# Java Specifics Interviewers Ask

**Subject:** OOP · **Asked by:** service

## One-Minute Answer

The Java questions that follow the OOP basics are about a few language mechanics. `==` compares references (or
primitive values); `equals()` compares meaning, and whenever you override `equals` you must override `hashCode` so
equal objects land in the same hash bucket. `String` is immutable, which makes it safe to share, cache its hash, and
**intern** literals in the string pool. `final` (a constant variable, a method that cannot be overridden, a class
that cannot be extended), `finally` (a block that runs after `try`, exception or not) and `finalize` (a deprecated GC
hook) are unrelated. `static` belongs to the class, not an instance. **Checked** exceptions must be declared or
caught; **unchecked** ones (`RuntimeException` subclasses) need not be.

## Core Idea

```text
Stack                         Heap
s1 ─────────────┐             ┌──────────────── string pool ─┐
s2 ─────────────┼───────────▶ │ "java"                        │
s3 ──┐          │             └───────────────────────────────┘
     └────────────────────▶  new String("java")   (separate object)

s1 == s2  -> true  (same pooled object)       s1 == s3 -> false
s1.equals(s3) -> true (same characters)
```

## Details

### `equals`, `hashCode`, the pool and caches

```java
import java.util.HashSet;
import java.util.Objects;
import java.util.Set;

final class Point {                                    // final class: no subclass can break equals
    private final int x, y;                            // final fields: immutable value object
    Point(int x, int y) { this.x = x; this.y = y; }

    @Override public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof Point)) return false;
        Point p = (Point) o;
        return x == p.x && y == p.y;
    }
    @Override public int hashCode() { return Objects.hash(x, y); }   // equal objects -> equal hashes
}

class NoHash {                                         // overrides equals but NOT hashCode: broken
    final int v;
    NoHash(int v) { this.v = v; }
    @Override public boolean equals(Object o) { return o instanceof NoHash && ((NoHash) o).v == v; }
}

class Main {
    static int tries = 0;

    static int finallyRuns() {
        try {
            tries++;
            return tries;                              // the return value is computed first...
        } finally {
            tries += 10;                               // ...then finally runs before the method exits
        }
    }

    public static void main(String[] args) {
        String s1 = "java", s2 = "java", s3 = new String("java");
        assert s1 == s2 && s1 != s3 && s1.equals(s3);
        assert s3.intern() == s1;                      // intern() returns the pooled copy

        Integer a = 127, b = 127, c = 128, d = 128;
        assert a == b;                                 // Integer cache: -128..127 are shared objects
        assert c != d && c.equals(d);                  // outside it, == compares two different objects

        Set<Point> points = new HashSet<>();
        points.add(new Point(1, 2));
        assert points.contains(new Point(1, 2));       // works: equals and hashCode agree

        Set<NoHash> broken = new HashSet<>();
        broken.add(new NoHash(1));
        assert !broken.contains(new NoHash(1));        // different hashCode -> searched the wrong bucket

        assert finallyRuns() == 1 && tries == 11;
    }
}
```

`!broken.contains(...)` holds because `Object.hashCode` is identity-based, so two equal `NoHash` objects almost
certainly hash differently, and `HashSet` never calls `equals` on an entry in another bucket.

### The `equals` / `hashCode` contract

* `equals` must be reflexive, symmetric, transitive, consistent, and `x.equals(null)` is `false`.
* Equal objects **must** have equal hash codes. Unequal objects may collide (that only costs speed).
* Base both on the same fields, preferably immutable ones: mutating a field used in `hashCode` while the object is
  inside a `HashSet` loses it.
* Java 16+ `record Point(int x, int y) {}` generates both correctly.

### `final`, `finally`, `finalize`

* `final` variable: assigned once (a `final` reference can still point at a mutable object). `final` method: cannot
  be overridden. `final` class: cannot be extended (`String`, `Integer`).
* `finally`: runs after `try`/`catch` whether or not an exception was thrown, even after `return`; it is skipped only
  if the JVM exits or the thread dies. Prefer try-with-resources for closing things.
* `finalize()`: called by the GC before reclaiming an object, with no guarantee when or whether. Deprecated since
  Java 9 (for removal since 18). Use `try`-with-resources or `Cleaner`.

### `static`

* Static field: one copy per class. Static method: no `this`, cannot use instance members, hidden not overridden.
* Static block: runs once when the class is initialized. Static nested class: does not hold a reference to an outer
  instance (an inner class does, which can leak memory).

### Exceptions

```text
Throwable
├── Error                         (OutOfMemoryError, StackOverflowError: do not catch)
└── Exception                     (checked: IOException, SQLException; must be caught or declared)
    └── RuntimeException          (unchecked: NullPointerException, IllegalArgumentException,
                                   IndexOutOfBoundsException)
```

Checked exceptions model recoverable conditions the caller should plan for (a file missing); unchecked ones model
programming errors (a `null` where none is allowed).

### Frequently asked follow-ups

| Question | Short answer |
|---|---|
| `static` members? | Belong to the class, not to an instance (`@staticmethod` / `@classmethod` in Python). |
| `final` (Java)? | Variable: cannot be reassigned. Method: cannot be overridden. Class: cannot be extended. |

## Interview Questions

### Q: == vs equals(), and why override hashCode() with equals()?

`==` checks whether two references point to the same object (for primitives, whether the values are equal).
`equals()` checks logical equality as the class defines it; `Object`'s default is the same as `==`. Hash-based
collections first use `hashCode()` to choose a bucket and only then call `equals()` within it, so if two equal
objects return different hash codes, `HashSet.contains` and `HashMap.get` look in the wrong bucket and miss them.

*Follow-ups:* why does `Integer a = 127, b = 127; a == b` hold but not for 128 (autoboxing uses a cache of
-128..127).

### Q: Why is String immutable, and what is the string pool?

Immutability lets strings be shared safely across threads and between variables, lets the hash code be cached
(strings are the most common `HashMap` keys), and keeps security-sensitive values such as file names and class names
from changing after they are checked. The string pool is a JVM-wide table of unique string literals: `"java"` in two
places refers to one object. `new String("java")` creates a separate object; `intern()` returns the pooled one.

*Follow-ups:* `String` vs `StringBuilder` vs `StringBuffer` (immutable; mutable and fast; mutable and synchronized);
why is `s += x` in a loop slow (a new string each iteration, quadratic copying).

### Q: final, finally and finalize?

`final` is a modifier: a variable assigned once, a method that cannot be overridden, a class that cannot be
subclassed. `finally` is the block after `try`/`catch` that always runs, used for cleanup. `finalize` was a method the
garbage collector might call before reclaiming an object; it is unreliable and deprecated, replaced by
try-with-resources and `Cleaner`.

*Follow-ups:* can `finally` override a return value (a `return` inside `finally` replaces the `try`'s return and
swallows exceptions; never do it).

### Q: static members, static blocks and static nested classes.

Static fields and methods belong to the class, shared by all instances and usable without one. A static
initializer block runs once when the class is first initialized, for setup such as filling a lookup table. A static
nested class is a class inside another that does not capture an instance of the outer class, unlike an inner class.

*Follow-ups:* can a static method be overridden (no, it is hidden); why must `main` be static (the JVM calls it
before any object exists).

### Q: Checked vs unchecked exceptions?

Checked exceptions (subclasses of `Exception` but not `RuntimeException`) must be caught or declared with `throws`;
the compiler enforces it. Unchecked exceptions (`RuntimeException` and `Error` subclasses) need not be. Use checked
for conditions a caller can reasonably recover from, unchecked for bugs and violated preconditions.

*Follow-ups:* `throw` vs `throws` (the statement that raises vs the declaration on a method); what does
try-with-resources need (an `AutoCloseable`; it closes it even on exceptions, in reverse order).

## Gotchas

* Java always passes by value. For an object, the value is the reference: a method can change the object, but it
  cannot make the caller's variable point to another one.
* `final List<String> xs = new ArrayList<>();` can still be modified; only the reference is fixed.
* Comparing strings with `==` sometimes "works" for literals and fails for runtime strings.
* Overloading `equals(Point p)` instead of overriding `equals(Object o)` silently breaks collections; use
  `@Override`.
* Catching `Exception` around everything hides programming errors.

## Where I Used It

Not used in a project yet as a standalone exercise; [ledger-engine](https://github.com/Surge77/ledger-engine) and
[AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) are Java 21 codebases where these rules apply daily.

## Related

* [OOP index](README.md)
* Previous: [SOLID Principles](07_SOLID.md)
* [The Collections Framework](../Java/04_Collections_Framework.md) for collections and their costs.

## Sources

Bloch, *Effective Java* (3rd ed.), items 10-13 (`equals`, `hashCode`, `toString`, `clone`), item 8 (avoid finalizers
and cleaners), item 17 (minimize mutability) and items 70-77 (exceptions). *The Java Language Specification* (SE 17),
section 3.10.5 (string literals and interning) and 5.1.7 (boxing conversion and the cache range). Oracle, *The Java
Tutorials*, "Exceptions".
