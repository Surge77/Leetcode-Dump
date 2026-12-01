# Encapsulation and Access Modifiers

**Subject:** OOP · **Status:** Draft · **Asked by:** service

## One-Minute Answer

**Encapsulation** bundles an object's data with the methods that operate on it and keeps the data reachable only
through those methods, so the object can protect its own **invariants** (a balance never goes negative, an email is
always valid). In Java you make fields `private` and expose behaviour (`deposit`, `withdraw`) rather than raw
setters. **Data hiding** is the mechanism (restricting access with modifiers); encapsulation is the design goal it
serves. Java has four access levels: `private` (class only), package-private (no keyword, same package),
`protected` (package plus subclasses) and `public` (everyone). Python has no enforced privacy; `_x` is a convention
and `__x` triggers name mangling.

## Core Idea

| Modifier | Same class | Same package | Subclass (other package) | Anywhere |
|---|---|---|---|---|
| `private` | yes | no | no | no |
| *(none)* package-private | yes | yes | no | no |
| `protected` | yes | yes | yes | no |
| `public` | yes | yes | yes | yes |

Default to the most restrictive level that works; widening later is easy, narrowing breaks callers.

## Details

### Java: behaviour instead of setters

```java
class BankAccount {
    private final String owner;
    private long balancePaise;                        // never touched from outside

    BankAccount(String owner) { this.owner = owner; }

    public void deposit(long paise) {
        if (paise <= 0) throw new IllegalArgumentException("deposit must be positive");
        balancePaise += paise;
    }

    public void withdraw(long paise) {
        if (paise <= 0 || paise > balancePaise) throw new IllegalStateException("insufficient funds");
        balancePaise -= paise;
    }

    public long balance() { return balancePaise; }    // read-only view; no setBalance()
}

class Main {
    public static void main(String[] args) {
        BankAccount acct = new BankAccount("Asha");
        acct.deposit(50_000);
        acct.withdraw(20_000);
        assert acct.balance() == 30_000;
        try {
            acct.withdraw(1_000_000);
            assert false : "overdraft allowed";
        } catch (IllegalStateException expected) { }
        assert acct.balance() == 30_000;              // the failed call changed nothing
    }
}
```

A `setBalance(long)` method would be "encapsulation" in name only: any caller could still put the object in an
invalid state. Expose operations that keep the rules, not fields.

### Defensive copies

Returning an internal mutable object leaks it:

```java
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

class Course {
    private final List<String> students = new ArrayList<>();

    void enroll(String name) { students.add(name); }

    List<String> students() { return Collections.unmodifiableList(students); }   // read-only view
}

class Main {
    public static void main(String[] args) {
        Course c = new Course();
        c.enroll("Asha");
        try {
            c.students().add("Intruder");
            assert false : "caller modified internal list";
        } catch (UnsupportedOperationException expected) { }
        assert c.students().size() == 1;
    }
}
```

The same applies to mutable inputs: copy a `List` or `Date` passed to a constructor if the caller may keep
changing it (`List.copyOf(list)`).

### Python: 1. Encapsulation — bundle data with the methods that guard it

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

Encapsulation is putting state and the behaviour that manages it together in one unit, with a small public
interface, so the object is responsible for staying valid. Data hiding is the technique of making the state
inaccessible from outside (private fields). You can hide data and still break encapsulation (public setters for
every field), so the test is whether outside code can put the object in an invalid state.

*Follow-ups:* benefit beyond safety (you can change the internal representation, say paise instead of rupees,
without touching callers).

### Q: private, default (package), protected and public: who can see what?

`private`: only the declaring class. Package-private (no modifier): any class in the same package. `protected`:
the same package, plus subclasses in other packages through inheritance. `public`: everyone. Top-level classes can
only be `public` or package-private.

*Follow-ups:* can you override a method with a weaker access level (no; an override can widen access, never
narrow it); is `protected` more restrictive than package-private (no, it is wider).

### Q: Why use getters and setters instead of public fields?

A method is a place to put rules: validation, conversion, lazy computation, logging, or making a value read-only
by providing no setter. A public field gives all of that up permanently, because changing it to a method later
breaks every caller. But blindly generating a getter and setter for every field is no better than a public field;
prefer methods that express operations.

*Follow-ups:* what does Java's `record` give you (private final fields, accessors, `equals`/`hashCode`/`toString`,
for immutable data carriers).

### Q: How does Python approximate private members?

By convention: a single underscore (`_balance`) means "internal, don't touch". A double underscore (`__balance`)
triggers name mangling to `_ClassName__balance`, which prevents accidental clashes in subclasses but does not
stop determined access. `@property` gives getter and setter behaviour behind attribute syntax.

*Follow-ups:* why does Python not enforce privacy ("we are all consenting adults": the language trusts callers and
relies on documentation and convention).

## Gotchas

* Getters that return internal mutable collections let callers bypass every rule.
* `private` is per class, not per object: one `BankAccount` method can read another `BankAccount`'s private field.
* Lombok's `@Data` on an entity generates public setters for everything, which quietly removes encapsulation.
* Reflection (`setAccessible(true)`) can read private fields; access modifiers are a design tool, not security.

## Where I Used It

[ledger-engine](https://github.com/Surge77/ledger-engine) keeps balance changes behind posting operations: money
moves only through a double-entry transfer whose two legs commit together. No code path sets a balance directly,
which is the reconciliation job's invariant.

## Related

* [OOP index](README.md)
* Previous: [Classes, Objects and Constructors](01_Classes_Objects_Constructors.md)
* Next: [Abstraction, Abstract Classes and Interfaces](03_Abstraction_and_Interfaces.md)

## Sources

Oracle, *The Java Tutorials*, "Controlling Access to Members of a Class". Bloch, *Effective Java* (3rd ed.), item
15 (minimize the accessibility of classes and members), item 16 (accessor methods, not public fields) and item 50
(make defensive copies). Python documentation, "Classes", section 9.6 (private variables).
