# Inheritance

**Subject:** OOP · **Status:** Draft · **Asked by:** service

## One-Minute Answer

Inheritance lets a class (the **subclass** or child) reuse and extend another (the **superclass** or parent): the
child gets the parent's fields and methods, can add its own, and can **override** behaviour. It models an "is-a"
relationship (a `SavingsAccount` is an `Account`) and enables polymorphism. The forms are single, multilevel
(A → B → C), hierarchical (one parent, many children), multiple (two parents) and hybrid. Java allows only single
inheritance of **classes**, to avoid the **diamond problem**, but a class may implement many interfaces; Python
allows multiple inheritance and resolves the diamond with its **method resolution order (MRO)**. `super` calls
the parent's constructor or methods. Prefer composition when you only want to reuse code.

## Core Idea

```mermaid
classDiagram
    Account <|-- SavingsAccount
    Account <|-- CurrentAccount
    SavingsAccount <|-- FixedDeposit
    Account : +deposit()
    Account : +withdraw()
    SavingsAccount : +addInterest()
    CurrentAccount : +withdraw()
```

Hierarchical (one parent, two children) plus multilevel (`FixedDeposit` under `SavingsAccount`). Every Java class
ultimately extends `Object`.

## Details

### Java: extending, overriding, `super`

```java
class Account {
    protected long balance;
    Account(long opening) { balance = opening; }
    void withdraw(long amount) {
        if (amount > balance) throw new IllegalStateException("insufficient funds");
        balance -= amount;
    }
    String kind() { return "account"; }
}

class CurrentAccount extends Account {
    private final long overdraftLimit;
    CurrentAccount(long opening, long overdraftLimit) {
        super(opening);                                   // parent constructor first
        this.overdraftLimit = overdraftLimit;
    }
    @Override void withdraw(long amount) {                // override: same signature, new rule
        if (amount > balance + overdraftLimit) throw new IllegalStateException("over the overdraft limit");
        balance -= amount;
    }
    @Override String kind() { return "current " + super.kind(); }   // reuse the parent's version
}

interface Swimmer { default String move() { return "swim"; } }
interface Walker  { default String move() { return "walk"; } }

class Duck implements Swimmer, Walker {                   // the interface diamond must be resolved by hand
    @Override public String move() { return Walker.super.move() + "+" + Swimmer.super.move(); }
}

class Main {
    public static void main(String[] args) {
        Account a = new CurrentAccount(1_000, 500);       // a parent reference to a child object
        a.withdraw(1_400);                                // CurrentAccount's rule runs
        assert a.balance == -400;
        assert a.kind().equals("current account");
        assert a instanceof Account && a instanceof CurrentAccount;
        assert new Duck().move().equals("walk+swim");
    }
}
```

* `@Override` asks the compiler to check that the method really overrides something; without it, a typo in the
  name silently creates a new method.
* `final` on a method stops overriding; `final` on a class stops extension (`String`).
* Constructors are not inherited; each subclass constructor calls a parent constructor, implicitly `super()`.
* `private` members are not visible to the subclass; `protected` ones are.

### The diamond problem

`B` and `C` both extend `A` and override `greet()`; `D` extends both. Which `greet()` does `D` get, and does it
hold one copy of `A`'s fields or two? C++ makes you choose (virtual inheritance). Java avoids the question for
classes by allowing one superclass; for interface default methods it forces the class to override, as `Duck` does.

### Python: multiple inheritance and the MRO

```python
class A:
    def greet(self):
        return "A"


class B(A):
    def greet(self):
        return "B>" + super().greet()


class C(A):
    def greet(self):
        return "C>" + super().greet()


class D(B, C):
    pass


assert [k.__name__ for k in D.__mro__] == ["D", "B", "C", "A", "object"]
assert D().greet() == "B>C>A"        # super() follows the MRO, so A runs once, after both B and C
```

Python linearizes the hierarchy with the C3 algorithm: children before parents, and the left-to-right order of the
bases is kept. `super()` means "the next class in the MRO", not "my parent", which is how cooperative multiple
inheritance calls each class once.

### 3. Inheritance — reuse and extend an existing type ("is-a")

```python
class Employee:
    def __init__(self, name: str, salary: int):
        self.name, self.salary = name, salary

    def annual_pay(self) -> int:
        return 12 * self.salary


class Manager(Employee):
    def __init__(self, name: str, salary: int, bonus: int):
        super().__init__(name, salary)  # reuse the parent's constructor
        self.bonus = bonus

    def annual_pay(self) -> int:  # override
        return super().annual_pay() + self.bonus


assert Manager("Kiran", 100, 50).annual_pay() == 1250
assert isinstance(Manager("Kiran", 1, 1), Employee)
```

* **Java:** single class inheritance (`extends`), multiple interfaces (`implements`). Python allows multiple inheritance and resolves methods with the MRO (C3 linearisation).

## Interview Questions

### Q: Types of inheritance, and which ones Java supports for classes.

Single (B extends A), multilevel (C extends B extends A), hierarchical (B and C both extend A), multiple (C extends
A and B) and hybrid (a mix). Java supports single, multilevel and hierarchical for classes; multiple inheritance only
of types, through interfaces. C++ and Python support multiple inheritance of classes.

*Follow-ups:* why did Java leave out multiple class inheritance (the diamond's ambiguity and duplicated state,
traded for simplicity).

### Q: What is the diamond problem, and how do Java and Python resolve it?

When a class inherits from two classes that share a common ancestor, a method both parents override, or the
ancestor's state, becomes ambiguous. Java forbids multiple class inheritance, and when two interfaces supply the
same default method it refuses to compile until the class overrides it (optionally delegating with
`Interface.super.method()`). Python computes one linear method resolution order with C3, so each class appears
once and `super()` walks that order.

*Follow-ups:* print Python's order (`D.__mro__` or `D.mro()`).

### Q: What does `super` do?

In a constructor, `super(args)` calls the parent's constructor and must come first; if omitted, Java inserts
`super()`. In a method, `super.method()` calls the parent's implementation, usually to extend rather than replace
it. In Python, `super()` returns a proxy for the next class in the MRO.

*Follow-ups:* can you call `super.super.method()` (no; Java deliberately does not allow skipping a level).

### Q: Why prefer composition over inheritance?

Inheritance couples the child to the parent's implementation: a change in the parent can break every child (the
fragile base class problem), and the child inherits methods that may not make sense for it (`Stack extends Vector`
exposes `insertElementAt`). Composition holds a reference to another object and delegates to it, so you reuse
behaviour through its public interface, can swap the part at runtime, and avoid deep hierarchies. Use inheritance
for a true is-a relationship where the child can stand in for the parent everywhere.

*Follow-ups:* how to tell if inheritance is wrong (if the child must throw "unsupported" for an inherited method,
it is not really a subtype: a Liskov violation, see [SOLID](07_SOLID.md)).

## Gotchas

* Fields are not polymorphic: a field with the same name in the child *hides* the parent's, and which one you get
  depends on the reference type.
* Static methods are hidden, not overridden.
* A subclass cannot reduce the visibility of an overridden method or throw broader checked exceptions.
* Deep hierarchies (more than two or three levels) are hard to change; flatten them with composition.

## Where I Used It

Not used in a project yet as a standalone exercise.

## Related

* [OOP index](README.md)
* Previous: [Abstraction, Abstract Classes and Interfaces](03_Abstraction_and_Interfaces.md)
* Next: [Polymorphism and Binding](05_Polymorphism_and_Binding.md)
* [Relationships, Coupling and Cohesion](06_Relationships_Coupling_Cohesion.md) for composition.

## Sources

Oracle, *The Java Tutorials*, "Inheritance" (overriding and hiding methods, using `super`). Bloch, *Effective Java*
(3rd ed.), item 18 (favor composition over inheritance) and item 19 (design and document for inheritance or else
prohibit it). Python documentation, "The Python 2.3 Method Resolution Order" (C3 linearization).
