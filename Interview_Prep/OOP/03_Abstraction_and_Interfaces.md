# Abstraction, Abstract Classes and Interfaces

**Subject:** OOP · **Status:** Draft · **Asked by:** service

## One-Minute Answer

**Abstraction** means exposing *what* an object does and hiding *how*: a caller asks a `PaymentGateway` to
`charge(amount)` without knowing whether it talks to Razorpay or Stripe. Java expresses it with **abstract
classes** and **interfaces**. An abstract class can hold state, constructors and implemented methods next to
abstract ones, and a class can extend only one. An interface is a contract of methods with no instance state; a
class can implement many, and since Java 8 interfaces may carry `default` and `static` methods (Java 9 adds private
ones). Use an interface for a capability many unrelated types share, and an abstract class for a family of closely
related types that share code and state.

## Core Idea

| | Abstract class | Interface |
|---|---|---|
| Instance fields | Yes | No (only `public static final` constants) |
| Constructors | Yes (run by subclasses via `super`) | No |
| Method bodies | Abstract and concrete | `abstract` by default; `default`, `static`, `private` with bodies |
| Inheritance | `extends` one class | `implements` many interfaces |
| Access of members | Any | Methods `public` (or `private` helpers) |
| Models | "is a kind of" with shared code | "can do" (a capability) |

Abstraction is about the design (hide complexity behind an interface); encapsulation is about protection (hide
state behind methods). They usually appear together.

## Details

### Java: both, working together

```java
import java.util.ArrayList;
import java.util.List;

interface Notifier {                                     // capability: anything that can notify
    String send(String to, String message);

    default String sendAll(List<String> recipients, String message) {   // Java 8 default method
        StringBuilder out = new StringBuilder();
        for (String r : recipients) out.append(send(r, message)).append(';');
        return out.toString();
    }
}

abstract class Shape {                                   // family with shared state and code
    private final String name;
    protected Shape(String name) { this.name = name; }   // abstract classes have constructors
    abstract double area();                              // each subclass must supply this
    String describe() { return name + " with area " + Math.round(area()); }   // template method
}

class Circle extends Shape {
    private final double r;
    Circle(double r) { super("circle"); this.r = r; }
    @Override double area() { return Math.PI * r * r; }
}

class Rect extends Shape {
    private final double w, h;
    Rect(double w, double h) { super("rect"); this.w = w; this.h = h; }
    @Override double area() { return w * h; }
}

class Main {
    public static void main(String[] args) {
        Notifier sms = (to, msg) -> "sms:" + to + ":" + msg;      // one abstract method: a lambda works
        assert sms.sendAll(List.of("a", "b"), "hi").equals("sms:a:hi;sms:b:hi;");

        List<Shape> shapes = new ArrayList<>(List.of(new Circle(1), new Rect(2, 3)));
        assert shapes.get(0).describe().equals("circle with area 3");
        assert shapes.get(1).describe().equals("rect with area 6");
        // new Shape("x") would not compile: abstract classes cannot be instantiated.
    }
}
```

`describe()` is the **template method** pattern: the abstract class fixes the algorithm and subclasses fill in
the step (`area`). An interface with one abstract method is a **functional interface**, which a lambda can
implement.

### Default methods and the diamond

If a class implements two interfaces with the same `default` method, it must override it and may pick one with
`InterfaceName.super.method()`. A method inherited from a class always wins over an interface default ("class
wins").

### 2. Abstraction — expose *what* an object does, hide *how*

```python
from abc import ABC, abstractmethod


class PaymentMethod(ABC):
    @abstractmethod
    def pay(self, amount: int) -> str: ...


class Upi(PaymentMethod):
    def pay(self, amount: int) -> str:
        return f"UPI paid {amount}"


try:
    PaymentMethod()
except TypeError:
    pass  # abstract classes cannot be instantiated
else:
    raise AssertionError("abstract class was instantiated")
assert Upi().pay(100) == "UPI paid 100"
```

* **Java:** `abstract class` (can have state and implemented methods) or `interface` (a contract; Java 8+ allows `default` methods).

### Frequently asked follow-ups

| Question | Short answer |
|---|---|
| Abstract class vs interface (Java)? | Abstract class: can hold state and constructors, single inheritance. Interface: a contract with no instance state; a class can implement many. |

## Interview Questions

### Q: Abstraction vs encapsulation?

Abstraction decides what to show: a simple interface (`charge`, `refund`) that hides implementation detail and
lets callers ignore which gateway is behind it. Encapsulation decides how to protect: keeping state private and
reachable only through methods that maintain invariants. Abstraction is achieved with interfaces and abstract
classes; encapsulation with access modifiers.

*Follow-ups:* a real example of abstraction in the JDK (`List` with `ArrayList` and `LinkedList` behind it; JDBC's
`Connection` across database drivers).

### Q: Abstract class vs interface, and what changed with Java 8 default methods?

An abstract class can have fields, constructors and any mix of abstract and concrete methods, but a class extends
only one. An interface has no instance state and a class can implement many. Java 8 added `default` methods (with
bodies) and `static` methods to interfaces, mainly so the JDK could add methods like `List.forEach` without
breaking every implementation; Java 9 added `private` interface methods. The remaining difference is state and
constructors.

*Follow-ups:* can an interface extend another interface (yes, several: `interface A extends B, C`).

### Q: Can an abstract class have a constructor? Can an interface have state?

An abstract class can and often does have constructors; they cannot be called with `new` directly but run when a
subclass calls `super(...)`, initializing the shared fields. An interface cannot have instance state; any field
declared in it is implicitly `public static final`, a constant.

*Follow-ups:* can an abstract class have no abstract methods (yes; it just cannot be instantiated, for example
`HttpServlet`); can an abstract method be `private` or `static` (no, it must be overridable).

### Q: When do you pick an interface over an abstract class?

Pick an interface when unrelated classes should share a capability (`Comparable`, `Runnable`, `Notifier`), when a
class needs several such capabilities, or when you want to allow lambdas. Pick an abstract class when related
subclasses share real state and code and you want a template method. A common pattern combines them: an interface
as the public type and an abstract skeleton class that implements the boring parts (`List` and `AbstractList`).

*Follow-ups:* why is coding to interfaces good for testing (you can pass a fake implementation of the interface).

## Gotchas

* An abstract class with all methods abstract and no state is usually better as an interface.
* Interface fields are constants; declaring `int count = 0;` in an interface does not give each implementation a
  counter.
* Adding an abstract method to a widely implemented interface breaks every implementation; add a `default` one.
* Python's `ABC` with `@abstractmethod` blocks instantiation only when the class is created, not on import.

## Where I Used It

[AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) switches LLM providers (Groq or Gemini) through
configuration because the review pipeline depends on an abstraction, not on a vendor client.

## Related

* [OOP index](README.md)
* Previous: [Encapsulation and Access Modifiers](02_Encapsulation_and_Access.md)
* Next: [Inheritance](04_Inheritance.md)
* [SOLID Principles](07_SOLID.md): dependency inversion is abstraction applied to dependencies.

## Sources

Oracle, *The Java Tutorials*, "Interfaces and Inheritance" (abstract methods and classes, default methods). Bloch,
*Effective Java* (3rd ed.), item 20 (prefer interfaces to abstract classes) and item 21 (design interfaces for
posterity). Gamma et al., *Design Patterns*, "Template Method". Python documentation, `abc` module.
