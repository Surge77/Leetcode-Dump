# SOLID Principles

**Subject:** OOP · **Status:** Draft · **Asked by:** both

## One-Minute Answer

SOLID is five design principles for classes that are easy to change. **Single responsibility:** a class has one
reason to change. **Open/closed:** add behaviour by adding code (a new class), not by editing working code.
**Liskov substitution:** a subclass must be usable anywhere its parent is expected without surprising the caller.
**Interface segregation:** prefer several small, focused interfaces to one fat one, so clients depend only on what
they use. **Dependency inversion:** high-level policy should depend on abstractions, and so should the low-level
details that implement them. Together they push you toward small classes, interfaces at the seams and composition,
which is exactly what machine-coding rounds grade.

## Core Idea

| Principle | Smell it fixes | Typical fix |
|---|---|---|
| S | A class that changes for unrelated reasons (`InvoiceService` computes tax *and* sends email *and* writes PDF) | Split by reason to change |
| O | A growing `if/else` or `switch` on a type code | Strategy or polymorphism: one class per case |
| L | A subclass that throws "unsupported" or weakens a guarantee | Fix the hierarchy; use composition or a different abstraction |
| I | Implementers forced to stub methods they do not need | Split the interface by client |
| D | Business logic constructing concrete database or HTTP clients | Depend on an interface; inject the implementation |

## Details

### Liskov substitution: the square that breaks rectangles

```java
class Rectangle {
    protected int w, h;
    void setWidth(int w)  { this.w = w; }
    void setHeight(int h) { this.h = h; }
    int area() { return w * h; }
}

class Square extends Rectangle {               // "a square is a rectangle" in geometry...
    @Override void setWidth(int w)  { this.w = w; this.h = w; }
    @Override void setHeight(int h) { this.w = h; this.h = h; }
}

class Main {
    static int stretch(Rectangle r) {           // written against Rectangle's contract:
        r.setWidth(5);                          // setting the height must not change the width
        r.setHeight(4);
        return r.area();
    }

    public static void main(String[] args) {
        assert stretch(new Rectangle()) == 20;
        assert stretch(new Square()) == 16;     // ...but not in code: the caller's expectation breaks
    }
}
```

`Square` compiles and type-checks, yet code written for `Rectangle` gets a wrong answer, so it is not a valid
subtype. Fixes: make shapes immutable (a square then never needs a setter that changes one side), or model them as
siblings under a `Shape` interface. Liskov's rule in contract terms: a subclass may not strengthen preconditions,
weaken postconditions, or break invariants of the parent.

### Open/closed and dependency inversion: a strategy

```java
import java.util.Map;

interface DiscountPolicy { long apply(long amountPaise); }            // abstraction (D)

class NoDiscount implements DiscountPolicy { public long apply(long a) { return a; } }
class FestiveDiscount implements DiscountPolicy { public long apply(long a) { return a * 90 / 100; } }
class FlatOff implements DiscountPolicy {                             // new rule = new class (O)
    private final long off;
    FlatOff(long off) { this.off = off; }
    public long apply(long a) { return Math.max(0, a - off); }
}

class Checkout {                                                      // one job: total the cart (S)
    private final DiscountPolicy policy;
    Checkout(DiscountPolicy policy) { this.policy = policy; }         // injected (D)
    long total(long amount) { return policy.apply(amount); }
}

class Main {
    public static void main(String[] args) {
        Map<String, DiscountPolicy> policies =
            Map.of("none", new NoDiscount(), "festive", new FestiveDiscount(), "flat", new FlatOff(5_000));
        assert new Checkout(policies.get("none")).total(100_000) == 100_000;
        assert new Checkout(policies.get("festive")).total(100_000) == 90_000;
        assert new Checkout(policies.get("flat")).total(100_000) == 95_000;   // added without touching Checkout
    }
}
```

The alternative, `if (type.equals("festive")) ... else if (type.equals("flat")) ...` inside `Checkout`, must be
edited and retested for every new rule, and every rule's change risks the others.

### Interface segregation

A `Machine` interface with `print()`, `scan()` and `fax()` forces a simple printer to implement `fax()` by throwing.
Split it into `Printer`, `Scanner` and `Fax`, and let a multifunction device implement all three. The JDK's
`Collections.unmodifiableList` throwing `UnsupportedOperationException` on `add` is a well-known ISP and LSP
compromise.

### SOLID in One Line Each

* **S**ingle responsibility — a class has one reason to change.
* **O**pen/closed — open for extension, closed for modification (add a new subclass instead of editing a big `if`).
* **L**iskov substitution — a subclass must work wherever its parent is expected.
* **I**nterface segregation — many small interfaces beat one fat one.
* **D**ependency inversion — depend on abstractions, not concrete classes.

```python
from abc import ABC, abstractmethod


class Notifier(ABC):  # abstraction (D) with one job (S)
    @abstractmethod
    def send(self, message: str) -> str: ...


class EmailNotifier(Notifier):
    def send(self, message: str) -> str:
        return f"email: {message}"


class SmsNotifier(Notifier):  # new channel = new class, no edits elsewhere (O)
    def send(self, message: str) -> str:
        return f"sms: {message}"


class OrderService:
    def __init__(self, notifier: Notifier):  # depends on the abstraction (D)
        self.notifier = notifier

    def place(self, item: str) -> str:
        return self.notifier.send(f"order placed: {item}")


assert OrderService(SmsNotifier()).place("book") == "sms: order placed: book"  # any Notifier works (L)
```

## Interview Questions

### Q: State each SOLID principle in one line.

S: a class should have one reason to change. O: open for extension, closed for modification. L: subtypes must be
substitutable for their base types. I: clients should not depend on methods they do not use. D: depend on
abstractions, not concretions; high-level modules should not depend on low-level ones.

*Follow-ups:* who coined them (Robert C. Martin collected them; Michael Feathers named the acronym; Liskov's
principle is from Barbara Liskov, 1987).

### Q: Show a Liskov substitution violation (square and rectangle).

A `Square` that extends a mutable `Rectangle` must keep both sides equal, so `setWidth` also changes the height. Code
that sets width 5 and height 4 on a `Rectangle` and expects area 20 gets 16 from a `Square`. The subclass broke the
parent's postcondition, so substituting it changed program behaviour. Make the shapes immutable, or do not relate
them by inheritance.

*Follow-ups:* other examples (a read-only collection that extends a mutable one and throws on `add`; a `Penguin`
that extends `Bird` with `fly()`).

### Q: How does the open/closed principle show up with the strategy pattern?

The class that varies (pricing, notification channel, payment method) depends on an interface; each behaviour is
its own implementation. Adding a behaviour means adding a class and registering it, while the existing, tested
classes stay untouched, so they are closed for modification and open for extension.

*Follow-ups:* where does the `if` go then (into one factory or a map from key to strategy, built at startup).

### Q: Interface segregation vs single responsibility?

Single responsibility is about a class's reasons to change; interface segregation is about what a client is forced
to depend on. A class can be cohesive yet expose a fat interface to clients that each use a small part; ISP splits
the interface by client so each depends only on what it calls, and a change for one client does not ripple to
others.

*Follow-ups:* can one class implement several segregated interfaces (yes, that is the usual shape).

## Gotchas

* SOLID applied blindly produces an interface for every class and five-line classes nobody can follow; apply it
  where change actually happens.
* Liskov is about behaviour, not types; the compiler cannot catch it.
* Dependency inversion is not the same as dependency injection: inversion is the design rule, injection is one way
  to supply the implementation.
* "Single responsibility" means one reason to change, not one method.

## Where I Used It

[AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) follows the dependency-inversion shape. The review
pipeline depends on a provider abstraction, the Groq and Gemini clients implement it, and configuration picks one,
so adding a provider means a new class, not edits to the pipeline.

## Related

* [OOP index](README.md)
* Previous: [Relationships, Coupling and Cohesion](06_Relationships_Coupling_Cohesion.md)
* Next: [Java Specifics Interviewers Ask](08_Java_Specifics.md)
* [Low-Level Design](../Low_Level_Design.md) for SOLID under machine-coding time pressure.

## Sources

Robert C. Martin, *Clean Architecture*, part III (design principles: SRP, OCP, LSP, ISP, DIP). Barbara Liskov and
Jeannette Wing, "A Behavioral Notion of Subtyping" (ACM TOPLAS, 1994). Gamma et al., *Design Patterns*, "Strategy".
