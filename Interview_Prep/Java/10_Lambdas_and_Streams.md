# Lambdas and Streams

**Subject:** Core Java · **Status:** Draft · **Asked by:** both

## One-Minute Answer

A **lambda** (`x -> x * 2`) is a compact implementation of a **functional interface**: an interface with exactly one
abstract method, such as `Function<T, R>`, `Predicate<T>`, `Supplier<T>`, `Consumer<T>` and `Comparator<T>`. A
**method reference** (`String::length`) is shorthand for a lambda that just calls a method. A **stream** is a pipeline
over a source: zero or more **intermediate** operations (`filter`, `map`, `flatMap`, `sorted`, `distinct`) that are
**lazy**, then one **terminal** operation (`collect`, `reduce`, `count`, `forEach`, `findFirst`) that runs it.
Streams do not modify their source and can be consumed only once. `Collectors.groupingBy`, `partitioningBy` and
`joining` cover most reporting questions. **`Optional`** models a value that may be absent instead of returning `null`.

## Core Idea

```text
source            intermediate (lazy, return a Stream)       terminal (runs the pipeline)
list.stream()  -> filter(e -> e.salary() > 80) -> map(Emp::name) -> sorted() -> collect(toList())

Nothing runs until the terminal operation; elements flow one at a time through the whole chain,
and short-circuiting terminals (findFirst, anyMatch, limit) stop early.
```

## Details

### Streams on a small dataset, checked

```java
import java.util.*;
import java.util.function.*;
import java.util.stream.*;

record Emp(String name, String dept, int salary, List<String> skills) {}

class Main {
    public static void main(String[] args) {
        List<Emp> staff = List.of(
            new Emp("Asha", "Eng", 150, List.of("java", "sql")),
            new Emp("Ravi", "Eng", 90, List.of("java")),
            new Emp("Kiran", "Sales", 110, List.of("excel")),
            new Emp("Neha", "Sales", 75, List.of("excel", "sql")));

        List<String> wellPaid = staff.stream()
            .filter(e -> e.salary() >= 100)
            .map(Emp::name)                                   // method reference
            .sorted()
            .toList();
        assert wellPaid.equals(List.of("Asha", "Kiran"));

        Map<String, Long> headcount = staff.stream()
            .collect(Collectors.groupingBy(Emp::dept, TreeMap::new, Collectors.counting()));
        assert headcount.toString().equals("{Eng=2, Sales=2}");

        Map<String, Double> avgByDept = staff.stream()
            .collect(Collectors.groupingBy(Emp::dept, Collectors.averagingInt(Emp::salary)));
        assert avgByDept.get("Eng") == 120.0;

        Map<Boolean, List<String>> split = staff.stream()
            .collect(Collectors.partitioningBy(e -> e.salary() > 100, Collectors.mapping(Emp::name, Collectors.toList())));
        assert split.get(true).equals(List.of("Asha", "Kiran"));

        Set<String> allSkills = staff.stream().flatMap(e -> e.skills().stream()).collect(Collectors.toCollection(TreeSet::new));
        assert allSkills.toString().equals("[excel, java, sql]");                     // flatMap flattens nested lists

        int payroll = staff.stream().mapToInt(Emp::salary).sum();
        assert payroll == 425 && staff.stream().map(Emp::salary).reduce(0, Integer::sum) == 425;

        Optional<Emp> topSales = staff.stream().filter(e -> e.dept().equals("Sales")).max(Comparator.comparingInt(Emp::salary));
        assert topSales.map(Emp::name).orElse("none").equals("Kiran");
        assert staff.stream().filter(e -> e.dept().equals("HR")).findFirst().map(Emp::name).orElse("none").equals("none");

        assert staff.stream().map(Emp::name).collect(Collectors.joining(", ", "[", "]")).equals("[Asha, Ravi, Kiran, Neha]");

        // Laziness and short-circuiting: only as many elements as needed are processed.
        int[] mapped = {0};
        Optional<Integer> firstBig = Stream.of(5, 50, 500, 5000).map(x -> { mapped[0]++; return x * 2; })
            .filter(x -> x > 50).findFirst();
        assert firstBig.get() == 100 && mapped[0] == 2;                                // 500 and 5000 never touched

        // Functional interfaces compose.
        Function<Integer, Integer> doubleIt = x -> x * 2;
        Function<Integer, Integer> plusOne = x -> x + 1;
        assert doubleIt.andThen(plusOne).apply(5) == 11 && doubleIt.compose(plusOne).apply(5) == 12;
        Predicate<String> nonEmpty = s -> !s.isEmpty();
        assert nonEmpty.negate().test("") && Stream.of("a", "", "b").filter(nonEmpty).count() == 2;
        Supplier<List<String>> fresh = ArrayList::new;
        assert fresh.get().isEmpty();

        Stream<String> once = Stream.of("x");
        once.count();
        try {
            once.count();                                                              // streams are single-use
            assert false;
        } catch (IllegalStateException expected) { }
    }
}
```

### Rules and pitfalls

* **Effectively final:** lambdas can read local variables only if they are never reassigned (they capture values, not
  variables). Mutate shared state through objects or, better, avoid side effects and use `collect`.
* **Stateless, side-effect-free operations** keep pipelines correct, especially with `parallelStream()`.
* **Parallel streams** split work across the common fork-join pool: helpful only for large, CPU-bound, easily split
  data; harmful for small lists, I/O, or anything order- or state-dependent.
* **Primitive streams** (`IntStream`, `mapToInt`) avoid boxing and provide `sum`, `average`, `range`.
* **`Optional`** is for return values; do not use it for fields or parameters, and do not call `get()` without a
  check (prefer `orElse`, `orElseGet`, `orElseThrow`, `map`, `ifPresent`).
* `Collectors.toMap` throws on duplicate keys unless you pass a merge function.

## Interview Questions

### Q: What is a functional interface, and how does a lambda relate to it?

An interface with exactly one abstract method (it may have default and static methods), optionally marked
`@FunctionalInterface`. A lambda or method reference is an implementation of that single method, so it can be assigned
wherever the interface is expected: `Comparator<String> byLength = (a, b) -> a.length() - b.length();`. The JDK provides
the common shapes in `java.util.function`.

*Follow-ups:* name the four basic ones (`Function` takes and returns, `Predicate` returns boolean, `Supplier` takes
nothing, `Consumer` returns nothing).

### Q: Intermediate vs terminal operations, and what does "lazy" mean?

Intermediate operations (`filter`, `map`, `sorted`) return a new stream and only describe the work. A terminal
operation (`collect`, `count`, `findFirst`) triggers execution, pulling elements through the pipeline one at a time.
Laziness enables short-circuiting: `findFirst` after `filter` stops at the first match without processing the rest.

*Follow-ups:* is `sorted` lazy (it is intermediate but stateful: it must see every element before emitting any).

### Q: map vs flatMap?

`map` transforms each element into exactly one element: a stream of employees becomes a stream of names. `flatMap`
transforms each element into a stream and concatenates them: a stream of employees becomes a stream of all their
skills. Use `flatMap` whenever each element produces zero or more results.

*Follow-ups:* the same distinction on `Optional` (`map` vs `flatMap` when the function itself returns an `Optional`).

### Q: Group employees by department and count them, or find the second-highest salary, with streams.

Count: `staff.stream().collect(groupingBy(Emp::dept, counting()))`. Second-highest distinct salary:
`staff.stream().map(Emp::salary).distinct().sorted(Comparator.reverseOrder()).skip(1).findFirst()`, which returns an
`Optional` that is empty if there is no second value.

*Follow-ups:* average salary per department (`groupingBy(Emp::dept, averagingInt(Emp::salary))`).

## Gotchas

* Modifying the source collection inside a stream pipeline causes `ConcurrentModificationException` or undefined
  behaviour.
* `forEach` with side effects into a shared list breaks under `parallelStream()`; use `collect`.
* `peek` is for debugging; it may not run at all if the terminal operation does not need the elements.
* `Stream.toList()` (Java 16) returns an unmodifiable list; `collect(Collectors.toList())` makes no such promise.

## Where I Used It

Not used in a project yet as a standalone exercise.

## Related

* [Core Java index](README.md)
* Previous: [Executors, Futures and Virtual Threads](09_Executors_and_CompletableFuture.md)
* Next: [Modern Java (8 to 21)](11_Modern_Java.md)
* [The Collections Framework](04_Collections_Framework.md)

## Sources

Oracle, *The Java Tutorials*, "Lambda Expressions" and "Aggregate Operations". `java.util.stream` package documentation
(laziness, statelessness, non-interference). Bloch, *Effective Java* (3rd ed.), items 42-48 (lambdas and streams: prefer
method references, use streams judiciously, prefer side-effect-free functions, use caution making streams parallel)
and item 55 (return optionals judiciously).
