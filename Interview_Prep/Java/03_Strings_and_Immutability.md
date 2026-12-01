# Strings and Immutable Classes

**Subject:** Core Java · **Status:** Draft · **Asked by:** service

## One-Minute Answer

`String` is immutable: every "modifying" method (`concat`, `replace`, `toUpperCase`, `+`) returns a new object.
Immutability makes strings safe to share between threads and variables, lets the JVM pool literals and cache the hash
code (strings are the most common `HashMap` keys), and stops a checked value (a file path, a class name) from changing
after the check. Building a string in a loop with `+` creates a new object each time, which is quadratic, so use
**`StringBuilder`** (mutable, not synchronized) or the legacy **`StringBuffer`** (synchronized, slower). To write your
own **immutable class**: make it `final`, fields `private final`, set everything in the constructor, provide no
setters, and **defensively copy** mutable inputs and outputs, or use a `record` with copied components.

## Core Idea

| | `String` | `StringBuilder` | `StringBuffer` |
|---|---|---|---|
| Mutable | No | Yes | Yes |
| Thread-safe | Yes (immutable) | No | Yes (synchronized methods) |
| Speed for repeated appends | Slow (copies each time) | Fast | Slower than `StringBuilder` |
| Use | Values, keys, constants | Building strings in one thread | Legacy code; rarely needed |

The string pool and `==` vs `equals` are covered in [OOP: Java Specifics](../OOP/08_Java_Specifics.md).

## Details

### Strings in practice

```java
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;

final class Money {                                   // immutable value class
    private final long paise;
    private final String currency;
    private final List<String> tags;                  // a mutable type inside: must be copied

    Money(long paise, String currency, List<String> tags) {
        if (paise < 0) throw new IllegalArgumentException("negative amount");
        this.paise = paise;
        this.currency = currency;
        this.tags = List.copyOf(tags);                 // defensive copy in (and unmodifiable)
    }

    Money plus(Money other) {                          // "modification" returns a new object
        if (!currency.equals(other.currency)) throw new IllegalArgumentException("currency mismatch");
        return new Money(paise + other.paise, currency, tags);
    }

    long paise() { return paise; }
    List<String> tags() { return tags; }               // safe to return: it cannot be modified
}

class Main {
    public static void main(String[] args) {
        String s = "interview";
        String upper = s.toUpperCase();
        assert s.equals("interview") && upper.equals("INTERVIEW");   // the original never changes

        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < 5; i++) sb.append(i).append(',');
        sb.setLength(sb.length() - 1);                 // drop the trailing comma
        assert sb.toString().equals("0,1,2,3,4");
        assert String.join("-", List.of("a", "b", "c")).equals("a-b-c");
        assert new StringBuilder("level").reverse().toString().equals("level");

        // Common string questions
        char[] x = "listen".toCharArray(), y = "silent".toCharArray();
        Arrays.sort(x);
        Arrays.sort(y);
        assert Arrays.equals(x, y);                    // anagram check: same sorted characters
        assert "apple".compareTo("banana") < 0 && "a".repeat(3).equals("aaa");
        assert "  padded ".strip().equals("padded") && "a,b,,c".split(",").length == 4;

        List<String> callerList = new ArrayList<>(List.of("food"));
        Money m = new Money(1_000, "INR", callerList);
        callerList.add("hacked");                      // the caller's later change does not leak in
        assert m.tags().equals(List.of("food"));
        try {
            m.tags().add("x");
            assert false;
        } catch (UnsupportedOperationException expected) { }
        Money total = m.plus(new Money(500, "INR", Collections.emptyList()));
        assert total.paise() == 1_500 && m.paise() == 1_000;
    }
}
```

### Why `String` is immutable

1. **String pool:** literals are shared; if one reference could change "java", every other user would see it.
2. **Security:** class names, file paths, URLs and credentials are checked and then used; immutability prevents a
   change in between.
3. **Thread safety:** immutable objects need no synchronization.
4. **Hash caching:** `hashCode` is computed once and stored, making strings fast `HashMap` keys.

### Rules for an immutable class

* Declare the class `final` (or make constructors private with factory methods), so subclasses cannot add mutable
  state or override behaviour.
* Make all fields `private final`; assign them once in the constructor; no setters.
* Copy mutable arguments in, and never hand out references to mutable internals (copy them, or wrap them
  unmodifiable).
* Return new instances for "changes" (`withX`, `plus`).
* A `record` gives `private final` fields, accessors, `equals`, `hashCode` and `toString` automatically, but still needs
  a compact constructor to copy mutable components.

### Small facts that come up

* `s1 + s2` in a loop compiles to new string objects each iteration; the compiler optimizes a single expression like
  `a + b + c` but not loops.
* `String.valueOf(null object)` gives `"null"`; `str.length()` on `null` throws `NullPointerException`.
* `equalsIgnoreCase`, `isBlank` (Java 11), `strip` vs `trim` (Unicode whitespace vs ASCII), `chars()`, `repeat`.
* Since Java 9, strings store Latin-1 text in one byte per character (**compact strings**).

## Interview Questions

### Q: Why is String immutable in Java?

So that pooled literals can be shared safely, so security-sensitive values cannot change after validation, so strings
are inherently thread-safe, and so the hash code can be cached for fast use as map keys. The cost is that every
modification creates a new object, which is why mutable builders exist.

*Follow-ups:* can you break immutability (only with reflection on internal fields, which modern JDKs block through
module encapsulation).

### Q: String vs StringBuilder vs StringBuffer?

`String` is immutable. `StringBuilder` is a mutable character buffer for building strings efficiently in one thread.
`StringBuffer` is the older synchronized version, safe to share but slower and rarely needed. Use `StringBuilder` for
loops and incremental construction, `String` for everything else.

*Follow-ups:* time complexity of appending n characters with `+` in a loop (O(n²) copying) vs `StringBuilder`
(amortized O(n)).

### Q: How do you make a class immutable?

Make the class final, fields private and final, initialize them only in the constructor, provide no setters, return new
instances from operations that "change" it, and defensively copy any mutable objects passed in or returned (lists,
dates, arrays). Records do most of this automatically.

*Follow-ups:* why is `java.util.Date` a bad field type here (it is mutable; prefer `java.time.Instant` or `LocalDate`,
which are immutable).

### Q: How many objects does `String s = new String("java");` create?

Up to two: the literal `"java"` in the string pool (if not already there, created when the class is loaded) and a new
`String` object on the heap from `new`. That is why `new String("...")` is almost never needed.

*Follow-ups:* what does `intern()` do (returns the pooled instance with the same content, adding it if missing).

## Gotchas

* `str.replace(...)` without using the return value does nothing.
* `final List<String> xs` is a constant reference to a mutable list, not an immutable list.
* `List.copyOf` and `List.of` reject `null` elements.
* `split` drops trailing empty strings: `"a,b,,".split(",").length` is 2.

## Where I Used It

Not used in a project yet as a standalone exercise.
[ledger-engine](https://github.com/Surge77/ledger-engine) keeps amounts as integers in minor units, the same reasoning
as the `Money` example.

## Related

* [Core Java index](README.md)
* Previous: [Garbage Collection](02_Garbage_Collection.md)
* Next: [The Collections Framework](04_Collections_Framework.md)
* [OOP: Encapsulation and Access Modifiers](../OOP/02_Encapsulation_and_Access.md) for defensive copies.

## Sources

Bloch, *Effective Java* (3rd ed.), item 17 (minimize mutability), item 50 (make defensive copies when needed) and item
63 (beware the performance of string concatenation). Oracle, `java.lang.String`, `StringBuilder` and `StringBuffer`
API documentation. JEP 254 (compact strings).
