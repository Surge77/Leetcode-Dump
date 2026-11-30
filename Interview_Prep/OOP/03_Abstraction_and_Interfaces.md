# Abstraction, Abstract Classes and Interfaces

**Subject:** OOP · **Status:** Stub · **Asked by:** service

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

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

Not answered yet.

### Q: Abstract class vs interface, and what changed with Java 8 default methods?

Not answered yet.

### Q: Can an abstract class have a constructor? Can an interface have state?

Not answered yet.

### Q: When do you pick an interface over an abstract class?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [OOP index](README.md)
* Previous: [Encapsulation and Access Modifiers](02_Encapsulation_and_Access.md)
* Next: [Inheritance](04_Inheritance.md)

## Sources

Oracle, *The Java Tutorials: Learning the Java Language*; Joshua Bloch, *Effective Java* (3rd ed.); Java Tutorials: Interfaces and Inheritance.
