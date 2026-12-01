# Relationships, Coupling and Cohesion

**Subject:** OOP · **Status:** Draft · **Asked by:** both

## One-Minute Answer

Objects relate in four ways. **Association**: one object uses or knows another, each living independently (a
teacher and a student). **Aggregation**: a weak "has-a" where the part can exist without the whole (a department
has professors who outlive it). **Composition**: a strong "has-a" where the part's lifetime is owned by the whole (a
house and its rooms; delete the house, the rooms go). **Inheritance**: "is-a". Good designs have **high cohesion**
(each class does one focused job) and **low coupling** (classes depend on few others, through small interfaces), so
a change stays local. **Dependency injection** lowers coupling by handing a class its collaborators instead of
letting it construct them, which also makes it easy to test with fakes.

## Core Idea

```mermaid
classDiagram
    Teacher --> Student : association
    Department o-- Professor : aggregation
    House *-- Room : composition
    Vehicle <|-- Car : inheritance
```

| Relationship | UML | Lifetime | Example |
|---|---|---|---|
| Association | plain line / arrow | Independent | Doctor and patient |
| Aggregation | hollow diamond | Part outlives the whole | Team and players |
| Composition | filled diamond | Part dies with the whole | Order and its order lines |
| Inheritance | hollow triangle | — | Car is a Vehicle |

## Details

### Composition and dependency injection in Java

```java
import java.util.ArrayList;
import java.util.List;

interface Clock { long now(); }                             // a seam for testing

class Order {
    private final List<String> lines = new ArrayList<>();   // composition: lines exist only inside the order
    void add(String item) { lines.add(item); }
    int size() { return lines.size(); }
}

class OrderService {
    private final Clock clock;                              // association, injected, not constructed here
    OrderService(Clock clock) { this.clock = clock; }       // constructor injection

    String place(Order order) {
        if (order.size() == 0) throw new IllegalArgumentException("empty order");
        return "placed " + order.size() + " item(s) at " + clock.now();
    }
}

class Main {
    public static void main(String[] args) {
        Clock fixed = () -> 1_700_000_000L;                 // a fake clock: deterministic test
        OrderService service = new OrderService(fixed);
        Order order = new Order();
        order.add("book");
        order.add("pen");
        assert service.place(order).equals("placed 2 item(s) at 1700000000");
    }
}
```

If `OrderService` called `System.currentTimeMillis()` itself, it would be coupled to the real clock and its output
could not be asserted. Injecting the dependency through the constructor makes the coupling explicit and
replaceable; frameworks such as Spring do the wiring, but the idea needs no framework.

### Coupling and cohesion

* **Cohesion** is how closely the responsibilities inside one class belong together. High: `InvoiceCalculator`
  only computes totals and taxes. Low: a `Utils` class that formats dates, sends email and parses CSV.
* **Coupling** is how much a class depends on the internals of others. Tight: reaching through objects
  (`order.getCustomer().getAddress().getCity()`), sharing mutable globals, depending on concrete classes. Loose:
  depending on a small interface, passing data rather than objects with behaviour.
* The **Law of Demeter** ("talk only to your immediate friends") reduces coupling: ask `order.shippingCity()`
  instead of walking the chain.
* Aim for high cohesion and low coupling together; they are two views of the same goal: changes stay local.

### Composition vs inheritance

Inheritance reuses a parent's implementation and fixes the relationship at compile time. Composition reuses
behaviour by holding and delegating to another object, chosen at runtime (the strategy pattern). Prefer
composition unless the subclass really is a substitutable subtype; see [Inheritance](04_Inheritance.md).

### Frequently asked follow-ups

| Question | Short answer |
|---|---|
| Composition vs inheritance? | Composition = "has-a" (an object holds other objects); inheritance = "is-a". Prefer composition when you only need to reuse behaviour — it keeps classes loosely coupled. |

## Interview Questions

### Q: Association vs aggregation vs composition, with one example each.

Association: objects know each other but neither owns the other (a doctor treats patients). Aggregation: a whole
holds parts it does not own; the parts exist independently (a playlist holds songs that remain in the library when
the playlist is deleted). Composition: the whole owns the parts and controls their lifetime (an order's line items
are deleted with the order). In code, composition usually means the whole creates the parts and never shares them.

*Follow-ups:* how does composition show in a database (child rows with `ON DELETE CASCADE`, or a weak entity).

### Q: What are coupling and cohesion, and which way should each go?

Cohesion measures how related the responsibilities within a module are; you want it high. Coupling measures how
dependent modules are on each other; you want it low. Together they mean each class has one clear job and can
change without rippling into others.

*Follow-ups:* name a smell of low cohesion (a class whose methods share no fields, or a name like `Manager` or
`Helper`); a smell of tight coupling (a change in one class forces edits in many others: shotgun surgery).

### Q: Composition vs inheritance?

Inheritance is an "is-a" relationship fixed at compile time; the child depends on the parent's implementation and
inherits everything. Composition is a "has-a" relationship: the object holds collaborators behind interfaces and
delegates to them, so behaviour can be swapped at runtime and nothing irrelevant is inherited. Default to
composition; use inheritance for genuine subtypes that honour the parent's contract.

*Follow-ups:* which design patterns are built on composition (strategy, decorator, composite, adapter).

### Q: What is dependency injection, and why does it help testing?

Instead of a class constructing its own dependencies (`new SmtpClient()`), they are passed in, usually through the
constructor, typed as interfaces. The class no longer knows which implementation it gets, so a test can pass a fake
(a fixed clock, an in-memory repository, a recording notifier) and assert exact results without network, disk or
time.

*Follow-ups:* constructor vs setter vs field injection (constructor injection makes dependencies required and
fields `final`; field injection hides them and needs a framework to test).

## Gotchas

* Aggregation vs composition is about ownership and lifetime, not about which object has a field.
* A class with many injected dependencies (six or more) is usually doing too much: low cohesion.
* "Loose coupling" does not mean adding an interface for every class; add one where you need a second
  implementation or a test seam.
* Getters that expose internal objects reintroduce coupling the design tried to remove.

## Where I Used It

[AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) is built in layers (controller, service,
persistence). Its LLM provider is chosen by configuration and injected, which is also how its 104 Testcontainers and
WireMock tests replace real services.

## Related

* [OOP index](README.md)
* Previous: [Polymorphism and Binding](05_Polymorphism_and_Binding.md)
* Next: [SOLID Principles](07_SOLID.md)
* [Low-Level Design](../Low_Level_Design.md) puts these relationships into machine-coding problems.

## Sources

Martin Fowler, *UML Distilled* (3rd ed.), ch. 3 and 5 (class diagrams: associations, aggregation and composition).
Bloch, *Effective Java* (3rd ed.), item 5 (prefer dependency injection to hardwiring resources) and item 18 (favor
composition over inheritance). Hunt and Thomas, *The Pragmatic Programmer*, "Decoupling".
