# Generics

**Subject:** Core Java · **Status:** Draft · **Asked by:** both

## One-Minute Answer

Generics let classes and methods work with a type parameter (`List<String>`, `Map<K, V>`, `<T> T max(...)`) so the
compiler checks types and inserts casts for you, catching mistakes at compile time instead of `ClassCastException` at
runtime. Java implements them by **type erasure**: type arguments exist only at compile time and are replaced by their
bounds (usually `Object`) in bytecode, so `List<String>` and `List<Integer>` are the same class at runtime, you cannot
write `new T()` or `instanceof List<String>`, and primitives must be boxed (`List<Integer>`). **Bounded types**
(`<T extends Comparable<T>>`) restrict what `T` can be. **Wildcards** make APIs flexible: `? extends T` for things you
read from (producers), `? super T` for things you write to (consumers): **PECS**, producer extends, consumer super.

## Core Idea

```text
compile time                          after erasure (bytecode)
List<String> names = ...;             List names = ...;
String s = names.get(0);              String s = (String) names.get(0);   <- cast inserted by the compiler

<T extends Comparable<T>> T max(List<T> xs)    ->    Comparable max(List xs)
```

Generics are a compile-time safety net; the runtime sees raw types plus casts.

## Details

### Generics in action

```java
import java.util.ArrayList;
import java.util.Collection;
import java.util.List;

class Box<T> {                                         // a generic class
    private final T value;
    Box(T value) { this.value = value; }
    T get() { return value; }
    <R> Box<R> map(java.util.function.Function<? super T, ? extends R> f) { return new Box<>(f.apply(value)); }
}

class Main {
    static <T extends Comparable<T>> T max(List<T> items) {          // bounded type parameter
        T best = items.get(0);
        for (T item : items) if (item.compareTo(best) > 0) best = item;
        return best;
    }

    static double sum(Collection<? extends Number> numbers) {        // producer: read Numbers out
        double total = 0;
        for (Number n : numbers) total += n.doubleValue();
        return total;
    }

    static void addIntegers(List<? super Integer> sink) {            // consumer: write Integers in
        sink.add(1);
        sink.add(2);
    }

    public static void main(String[] args) {
        assert max(List.of(3, 9, 4)) == 9 && max(List.of("pear", "apple")).equals("pear");
        assert sum(List.of(1, 2.5, 3L)) == 6.5;                        // Integer, Double, Long all fit
        List<Number> numbers = new ArrayList<>();
        List<Object> objects = new ArrayList<>();
        addIntegers(numbers);
        addIntegers(objects);                                         // any supertype of Integer works
        assert numbers.size() == 2 && objects.size() == 2;

        Box<String> name = new Box<>("asha");
        Box<Integer> length = name.map(String::length);
        assert length.get() == 4;

        // Erasure: the type argument is gone at runtime.
        assert new ArrayList<String>().getClass() == new ArrayList<Integer>().getClass();

        // Why List<Integer> is not a List<Number>: if it were, this would compile and corrupt the list.
        // List<Number> bad = new ArrayList<Integer>();   // compile error (generics are invariant)
        // bad.add(2.5);                                   // a Double inside a list of Integers

        // Arrays are covariant and check at runtime instead.
        Object[] objs = new String[1];
        try {
            objs[0] = 42;
            assert false;
        } catch (ArrayStoreException expected) { }

        // Raw types switch the checks off: the error moves to runtime.
        @SuppressWarnings({"rawtypes", "unchecked"})
        List raw = new ArrayList<String>();
        raw.add(7);                                                    // compiles with a warning
        try {
            @SuppressWarnings("unchecked") List<String> strings = (List<String>) raw;
            String s = strings.get(0);                                 // ClassCastException here
            assert false : s;
        } catch (ClassCastException expected) { }
    }
}
```

### Rules worth remembering

* **Invariance:** `List<Integer>` is not a subtype of `List<Number>`, even though `Integer` is a subtype of `Number`.
  Wildcards recover flexibility: `List<? extends Number>` accepts both.
* **PECS:** a parameter you only read from is `? extends T`; one you only write to is `? super T`; one you do both with
  is plain `T`. `Collections.copy(List<? super T> dest, List<? extends T> src)` is the textbook example.
* **Erasure consequences:** no `new T()`, no `T[]` creation, no `instanceof List<String>`, no overloading
  `f(List<String>)` with `f(List<Integer>)` (same erasure), no primitives as type arguments, and static fields cannot
  use the class's `T`.
* Workarounds: pass a `Class<T>` token or a `Supplier<T>` to create instances.
* **Generic methods** declare their own type parameter before the return type: `static <T> List<T> listOf(T... xs)`.
* The diamond `new ArrayList<>()` infers type arguments; `var` infers the variable's type.

## Interview Questions

### Q: What problem do generics solve?

They let you write one class or method that works for many types while keeping compile-time type checking: a
`List<String>` refuses an `Integer` at compile time, and reading from it needs no cast. Before Java 5, collections held
`Object`, every read needed a cast, and mistakes surfaced as `ClassCastException` far from their cause.

*Follow-ups:* do generics add runtime cost (no; erasure means the bytecode is the same as hand-written casts).

### Q: What is type erasure, and what can you not do because of it?

The compiler checks generic types, then erases them: type parameters become their bounds (or `Object`) and casts are
inserted where values come out. So at runtime `List<String>` and `List<Integer>` are both `ArrayList`. Consequences:
you cannot create `new T()` or `new T[]`, check `instanceof List<String>`, overload methods that differ only in type
arguments, or use primitives as type arguments.

*Follow-ups:* why did Java choose erasure (backward compatibility with pre-generics bytecode and libraries).

### Q: Explain `? extends` vs `? super` (PECS).

`List<? extends Number>` can be a list of `Integer`, `Double` or `Number`; you can read elements as `Number`, but you
cannot add anything (except `null`) because you do not know the exact type. `List<? super Integer>` can be a list of
`Integer`, `Number` or `Object`; you can add `Integer`s, but reads only give `Object`. So producers you read from use
`extends`, consumers you write to use `super`.

*Follow-ups:* what is `List<?>` (a list of some unknown type: read as `Object`, add nothing).

### Q: Why is `List<Integer>` not a `List<Number>` while `Integer[]` is a `Number[]`?

Generics are invariant to keep type safety at compile time: if `List<Integer>` were a `List<Number>`, code could add a
`Double` to it. Arrays are covariant, and Java keeps them safe by checking each store at runtime, throwing
`ArrayStoreException`. Generics move that check to compile time.

*Follow-ups:* why can't you create generic arrays (the runtime store check needs the element type, which erasure
removed).

## Gotchas

* Raw types (`List` without `<...>`) silently disable checking; never use them in new code.
* `List<Object>` is not a supertype of `List<String>`; `List<?>` is.
* `Integer` caching and autoboxing come with generics: comparing `Integer`s from a `List` with `==` is a bug.
* Suppressing `unchecked` warnings hides the exact place a `ClassCastException` comes from.

## Where I Used It

Not used in a project yet as a standalone exercise.

## Related

* [Core Java index](README.md)
* Previous: [HashMap and ConcurrentHashMap Internals](05_HashMap_Internals.md)
* Next: [Exceptions](07_Exceptions.md)

## Sources

Oracle, *The Java Tutorials*, "Generics" lesson (bounded types, wildcards, type erasure, restrictions). Bloch,
*Effective Java* (3rd ed.), items 26-33 (don't use raw types; prefer lists to arrays; use bounded wildcards: PECS).
Naftalin and Wadler, *Java Generics and Collections*.
