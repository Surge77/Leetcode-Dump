# Creational Patterns

**Subject:** Low-Level Design and Machine Coding · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Creational patterns control **how objects get created**, so calling code does not depend on concrete classes or on
messy construction steps. **Singleton** guarantees one instance with a global access point (thread-safe via an `enum`
or the holder idiom; prefer injecting a single instance, because global state hurts testing). **Factory Method / simple
factory** picks which concrete class to create from an input (`VehicleFactory.create("car")`), so adding a type does
not touch callers. **Abstract Factory** creates *families* of related objects that must match (a dark-theme button and
a dark-theme dialog). **Builder** assembles an object with many optional parts step by step, ending in an immutable
result (`Pizza.builder().size(L).cheese().build()`). **Prototype** creates new objects by copying a configured one. In
machine-coding rounds, factories and builders appear constantly; singletons should be justified, not reflexive.

## Core Idea

| Pattern | Problem it solves | Sign you need it |
|---|---|---|
| Singleton | Exactly one shared instance (config, id generator, connection pool) | "There must be only one of these" |
| Factory | Choosing a concrete class from a type value | A `switch` on a type string repeated in many places |
| Abstract Factory | Creating consistent families of objects | Products that must be used together (UI themes, cloud providers) |
| Builder | Many optional parameters, invariants checked once | Telescoping constructors, or setters leaving half-built objects |
| Prototype | Copying a preconfigured object is cheaper than building it | Templates, game units, documents cloned from a base |

## Details

### All five, checked

```java
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;
import java.util.function.Supplier;

// Singleton: an enum is serialization- and reflection-safe and lazily initialized by the JVM.
enum IdGenerator {
    INSTANCE;
    private final AtomicLong next = new AtomicLong(1);
    long nextId() { return next.getAndIncrement(); }
}

// Factory: callers ask for a type; adding a vehicle means registering it, not editing callers.
interface Vehicle { int wheels(); }
record Bike() implements Vehicle { public int wheels() { return 2; } }
record Car() implements Vehicle { public int wheels() { return 4; } }
final class VehicleFactory {
    private static final Map<String, Supplier<Vehicle>> REGISTRY = new ConcurrentHashMap<>(Map.of("bike", Bike::new, "car", Car::new));
    static void register(String type, Supplier<Vehicle> maker) { REGISTRY.put(type, maker); }
    static Vehicle create(String type) {
        Supplier<Vehicle> maker = REGISTRY.get(type);
        if (maker == null) throw new IllegalArgumentException("unknown vehicle: " + type);
        return maker.get();
    }
}

// Abstract Factory: a family of products that must match.
interface Button { String render(); }
interface Dialog { String render(); }
interface ThemeFactory { Button button(); Dialog dialog(); }
final class DarkTheme implements ThemeFactory {
    public Button button() { return () -> "dark-button"; }
    public Dialog dialog() { return () -> "dark-dialog"; }
}

// Builder: optional parts, validation in build(), immutable result.
final class Pizza {
    private final String size; private final List<String> toppings; private final boolean extraCheese;
    private Pizza(Builder b) { size = b.size; toppings = List.copyOf(b.toppings); extraCheese = b.extraCheese; }
    static Builder builder(String size) { return new Builder(size); }
    String describe() { return size + toppings + (extraCheese ? "+cheese" : ""); }
    static final class Builder {
        private final String size; private final java.util.ArrayList<String> toppings = new java.util.ArrayList<>(); private boolean extraCheese;
        private Builder(String size) { this.size = size; }
        Builder topping(String t) { toppings.add(t); return this; }
        Builder extraCheese() { extraCheese = true; return this; }
        Pizza build() {
            if (toppings.size() > 5) throw new IllegalStateException("too many toppings");
            return new Pizza(this);
        }
    }
}

// Prototype: copy a configured template instead of rebuilding it.
final class Invoice {
    String company; String currency; String customer;
    Invoice(String company, String currency) { this.company = company; this.currency = currency; }
    Invoice copyFor(String customer) {
        Invoice copy = new Invoice(company, currency);    // a copy method is clearer than Object.clone()
        copy.customer = customer;
        return copy;
    }
}

class Main {
    public static void main(String[] args) {
        long a = IdGenerator.INSTANCE.nextId(), b = IdGenerator.INSTANCE.nextId();
        assert b == a + 1;                                  // one shared counter

        assert VehicleFactory.create("car").wheels() == 4;
        VehicleFactory.register("truck", () -> () -> 6);
        assert VehicleFactory.create("truck").wheels() == 6;  // extended without editing create()
        try { VehicleFactory.create("boat"); assert false; } catch (IllegalArgumentException expected) { }

        ThemeFactory theme = new DarkTheme();
        assert theme.button().render().equals("dark-button") && theme.dialog().render().equals("dark-dialog");

        Pizza p = Pizza.builder("L").topping("paneer").topping("onion").extraCheese().build();
        assert p.describe().equals("L[paneer, onion]+cheese");

        Invoice template = new Invoice("Acme", "INR");
        Invoice forAsha = template.copyFor("Asha");
        assert forAsha.customer.equals("Asha") && template.customer == null && forAsha.currency.equals("INR");
    }
}
```

### Singleton, carefully

* **Eager:** `private static final Config INSTANCE = new Config();`: simple, thread-safe by class initialization.
* **Holder idiom:** a nested static class holds the instance; created on first access, thread-safe without locks.
* **Enum:** the simplest fully safe form, also against reflection and serialization tricks.
* **Double-checked locking** needs a `volatile` field; without it another thread can see a half-constructed object.
* **Downsides:** hidden global state, hard to replace in tests, and a concurrency hotspot. In applications, let a
  dependency-injection container create one instance and inject it (Spring beans are singletons by default without the
  pattern's static access).

## Interview Questions

### Q: How do you implement a thread-safe singleton in Java?

Use an `enum` with a single constant, or the initialization-on-demand holder idiom (a private static nested class with a
`static final` instance), both of which rely on the JVM's thread-safe class initialization and need no locking. If you
must use lazy double-checked locking, the field must be `volatile`. Then ask whether a singleton is needed at all, since
injecting one shared instance is easier to test.

*Follow-ups:* how can a singleton be broken (reflection calling a private constructor, serialization creating a new
instance, several class loaders; the enum form resists the first two).

### Q: Factory vs Abstract Factory?

A factory creates one product, choosing the concrete class from a parameter, so callers depend on the interface only.
An abstract factory is an interface for creating a family of related products, with one implementation per family, so
the products always match (a whole dark theme, or all the AWS implementations of storage and queue clients). Use the
first to hide which class you instantiate, the second to swap whole families at once.

*Follow-ups:* how does a registry-based factory support the open/closed principle (new types register themselves; the
factory's code never changes).

### Q: When would you use the Builder pattern?

When an object has many parameters, especially optional ones, so constructors would multiply (telescoping constructors)
or setters would allow half-initialized objects. The builder collects values with readable chained calls, validates
everything once in `build()`, and returns an immutable object. Examples: HTTP requests, query objects, test data,
`StringBuilder` in spirit, Lombok's `@Builder`.

*Follow-ups:* builder vs a record with a compact constructor (records suit a few required fields; builders suit many
optional ones).

## Gotchas

* Singleton overuse is the most criticized pattern answer in interviews; justify it.
* A factory with a giant `switch` that must be edited for every new type misses the point; use a registry or polymorphism.
* Builders that return mutable objects lose the main benefit.
* `Object.clone()` is shallow and awkward; prefer copy constructors or copy methods for Prototype.

## Where I Used It

[AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) picks its LLM provider client through configuration,
which is a factory decision, and Spring wires single shared instances (beans) instead of hand-written singletons.

## Related

* [LLD index](README.md)
* Next: [Structural Patterns](02_Structural_Patterns.md)
* [OOP: SOLID Principles](../OOP/07_SOLID.md)

## Sources

Gamma, Helm, Johnson and Vlissides, *Design Patterns: Elements of Reusable Object-Oriented Software* (1994), creational
patterns. Bloch, *Effective Java* (3rd ed.), item 1 (static factory methods), item 2 (builder), item 3 (singleton via
enum or private constructor) and item 13 (override clone judiciously). Refactoring.Guru, "Creational Design Patterns".
