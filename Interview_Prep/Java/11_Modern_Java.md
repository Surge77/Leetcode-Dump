# Modern Java (8 to 21)

**Subject:** Core Java · **Status:** Draft · **Asked by:** both

## One-Minute Answer

Java now ships a release every six months, with a **long-term support (LTS)** release every two years: 8, 11, 17, 21
(and 25). The features interviewers ask about are **Java 8**: lambdas, streams, `Optional`, default methods,
`java.time`; **10**: `var` for local type inference; **11**: `HttpClient`, `String.isBlank`/`strip`/`lines`/`repeat`;
**14-17**: **switch expressions**, **text blocks**, **records** (immutable data carriers), **pattern matching for
`instanceof`**, **sealed classes** (restrict which classes may extend a type); **21**: **virtual threads**, **pattern
matching for `switch`** and **record patterns**, **sequenced collections** (`getFirst`, `getLast`, `reversed`). Together
records, sealed types and pattern matching let you model data as closed sets of cases and handle them exhaustively.

## Core Idea

| Version (LTS in bold) | Feature you should be able to show |
|---|---|
| **8** (2014) | Lambdas, streams, `Optional`, default methods, `java.time` |
| 9 | Modules (JPMS), `List.of`, `Map.of`, `jshell` |
| 10 | `var` |
| **11** (2018) | `HttpClient`, new `String` methods, single-file `java Main.java` |
| 14 | Switch expressions, helpful NullPointerException messages |
| 15 | Text blocks |
| 16 | Records, pattern matching for `instanceof`, `Stream.toList()` |
| **17** (2021) | Sealed classes |
| **21** (2023) | Virtual threads, pattern matching for `switch`, record patterns, sequenced collections |

## Details

### Java 17 features, checked

```java
import java.time.Duration;
import java.time.LocalDate;
import java.time.Period;
import java.util.List;

sealed interface Shape permits Circle, Square, Rect {}            // only these three may implement Shape
record Circle(double r) implements Shape {}
record Square(double side) implements Shape {}
record Rect(double w, double h) implements Shape {
    Rect {                                                         // compact constructor: validate
        if (w <= 0 || h <= 0) throw new IllegalArgumentException("non-positive size");
    }
}

class Main {
    static double area(Shape s) {
        if (s instanceof Circle c) return Math.PI * c.r() * c.r();   // pattern matching: test and bind in one step
        if (s instanceof Square sq) return sq.side() * sq.side();
        if (s instanceof Rect r) return r.w() * r.h();
        throw new IllegalStateException();                           // Java 21 switch patterns make this exhaustive
    }

    static String kind(int day) {
        return switch (day) {                                        // switch expression: yields a value, no fall-through
            case 6, 7 -> "weekend";
            case 1, 2, 3, 4, 5 -> "weekday";
            default -> throw new IllegalArgumentException("day " + day);
        };
    }

    public static void main(String[] args) {
        var shapes = List.of(new Circle(1), new Square(2), new Rect(2, 3));   // var: inferred List<Record & Shape>
        assert Math.round(shapes.stream().mapToDouble(Main::area).sum()) == 13; // 3.14 + 4 + 6

        Rect a = new Rect(2, 3), b = new Rect(2, 3);
        assert a.equals(b) && a.hashCode() == b.hashCode();          // records generate equals/hashCode/toString
        assert a.toString().equals("Rect[w=2.0, h=3.0]");
        try {
            new Rect(-1, 2);
            assert false;
        } catch (IllegalArgumentException expected) { }

        assert kind(6).equals("weekend") && kind(2).equals("weekday");

        String json = """
            {
              "name": "asha",
              "role": "engineer"
            }
            """;                                                     // text block: no escaping, indentation stripped
        assert json.startsWith("{\n  \"name\"") && json.lines().count() == 4;

        assert "  ".isBlank() && " x ".strip().equals("x") && "ab".repeat(2).equals("abab");   // Java 11 String

        LocalDate joined = LocalDate.of(2026, 8, 17);                // java.time: immutable, clear types
        assert Period.between(joined, LocalDate.of(2026, 11, 17)).getMonths() == 3;
        assert Duration.ofMinutes(90).toHours() == 1;
    }
}
```

### Java 21, shown but not run (the CI JDK is 17)

```text
static double area(Shape s) {
    return switch (s) {                               // pattern matching for switch (Java 21)
        case Circle c        -> Math.PI * c.r() * c.r();
        case Square(var side) -> side * side;         // record pattern: deconstruct in place
        case Rect(var w, var h) -> w * h;
    };                                                // no default: the compiler knows Shape is sealed, so it is exhaustive
}

List<Integer> xs = new ArrayList<>(List.of(1, 2, 3));
xs.getFirst(); xs.getLast(); xs.reversed();            // sequenced collections (Java 21)

try (var ex = Executors.newVirtualThreadPerTaskExecutor()) { ... }   // virtual threads (Java 21)
```

### Records in one paragraph

A `record` declares a transparent, immutable data carrier: its components become `private final` fields with accessor
methods of the same name, a canonical constructor, and `equals`, `hashCode` and `toString` based on all components.
Records can implement interfaces, have static members and extra methods, and validate in a compact constructor, but
cannot extend other classes or declare additional instance fields. Use them for DTOs, values, map keys and query
results; they are not JPA entities (which need mutability and a no-argument constructor).

## Interview Questions

### Q: What did Java 8 introduce, and why does it matter?

Lambdas and functional interfaces, the Streams API, method references, default and static methods in interfaces (so
interfaces could evolve without breaking implementers), `Optional`, and the `java.time` API that replaced `Date` and
`Calendar`. Together they brought a functional style to Java and remain the most asked-about release.

*Follow-ups:* why were default methods needed (to add `forEach`, `stream` and others to existing collection interfaces
without breaking every implementation).

### Q: What is a record, and when would you use one?

A concise way to declare an immutable data class whose state is its components; the compiler generates the
constructor, accessors, `equals`, `hashCode` and `toString`. Use it for value objects, DTOs, compound map keys and
results returned from methods. It cannot extend another class or hold extra instance fields, and it is shallowly
immutable, so copy mutable components in a compact constructor.

*Follow-ups:* record vs Lombok `@Value` (similar intent; records are part of the language and work with pattern
matching).

### Q: What are sealed classes, and how do they work with pattern matching?

A sealed class or interface lists exactly which classes may extend or implement it (`permits`). The compiler then
knows every possible subtype, so a `switch` over a sealed type with pattern matching (Java 21) can be checked for
exhaustiveness without a `default` branch, and adding a new subtype produces compile errors wherever a case is
missing. It is how Java models algebraic data types: `Shape` is a circle, a square or a rectangle, and nothing else.

*Follow-ups:* what must a permitted subclass be (`final`, `sealed` or `non-sealed`).

### Q: What is `var`, and where can't you use it?

Local variable type inference: `var list = new ArrayList<String>();` gives `list` the type `ArrayList<String>` at
compile time; Java stays statically typed. It works only for local variables with an initializer (and in `for` loops
and lambda parameters), not for fields, method parameters or return types, and not with `null` or array-initializer
expressions alone. Use it when the type is obvious from the right-hand side.

*Follow-ups:* does `var` make Java dynamically typed (no, the type is fixed at compile time).

## Gotchas

* `switch` expressions must be exhaustive and do not fall through; old `switch` statements still do.
* Text blocks strip common indentation based on the closing `"""` position.
* Records are shallowly immutable: a `List` component can still be mutated unless copied.
* Preview features (like early pattern-matching versions) need `--enable-preview`; do not rely on them in answers.

## Where I Used It

[ledger-engine](https://github.com/Surge77/ledger-engine) and [AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot)
are Java 21 and Spring Boot 3 codebases, so records, switch expressions and text blocks are everyday tools there.

## Related

* [Core Java index](README.md)
* Previous: [Lambdas and Streams](10_Lambdas_and_Streams.md)
* [OOP: Abstraction and Interfaces](../OOP/03_Abstraction_and_Interfaces.md)

## Sources

OpenJDK JEPs: 286 (`var`), 361 (switch expressions), 378 (text blocks), 394 (pattern matching for `instanceof`), 395
(records), 409 (sealed classes), 431 (sequenced collections), 440 (record patterns), 441 (pattern matching for
`switch`), 444 (virtual threads). Oracle, "Java Language Updates" (Java SE 21).
