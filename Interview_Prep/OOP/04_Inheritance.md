# Inheritance

**Subject:** OOP · **Status:** Stub · **Asked by:** service

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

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

Not answered yet.

### Q: What is the diamond problem, and how do Java and Python resolve it?

Not answered yet.

### Q: What does `super` do?

Not answered yet.

### Q: Why prefer composition over inheritance?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [OOP index](README.md)
* Previous: [Abstraction, Abstract Classes and Interfaces](03_Abstraction_and_Interfaces.md)
* Next: [Polymorphism and Binding](05_Polymorphism_and_Binding.md)

## Sources

Oracle, *The Java Tutorials: Learning the Java Language*; Joshua Bloch, *Effective Java* (3rd ed.); Java Tutorials: Inheritance.
