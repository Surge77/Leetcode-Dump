# Encapsulation and Access Modifiers

**Subject:** OOP · **Status:** Stub · **Asked by:** service

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### 1. Encapsulation — bundle data with the methods that guard it

```python
class BankAccount:
    def __init__(self, owner: str, balance: int = 0):
        self.owner = owner
        self._balance = balance  # "_" = internal by convention

    @property
    def balance(self) -> int:  # read-only from outside
        return self._balance

    def deposit(self, amount: int) -> None:
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self._balance += amount


acct = BankAccount("Asha")
acct.deposit(500)
assert acct.balance == 500
try:
    acct.deposit(-5)
except ValueError:
    pass
else:
    raise AssertionError("invalid deposit was accepted")
```

* **Why:** the object protects its own invariants (balance never changes except through `deposit`).
* **Java:** `private` fields + public getters/setters. Python has no real `private`; `_x` is a convention and `__x` triggers name mangling.

## Interview Questions

### Q: What is encapsulation, and how is it different from data hiding?

Not answered yet.

### Q: private, default (package), protected and public: who can see what?

Not answered yet.

### Q: Why use getters and setters instead of public fields?

Not answered yet.

### Q: How does Python approximate private members?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [OOP index](README.md)
* Previous: [Classes, Objects and Constructors](01_Classes_Objects_Constructors.md)
* Next: [Abstraction, Abstract Classes and Interfaces](03_Abstraction_and_Interfaces.md)

## Sources

Oracle, *The Java Tutorials: Learning the Java Language*; Joshua Bloch, *Effective Java* (3rd ed.); Java Tutorials: Controlling Access.
