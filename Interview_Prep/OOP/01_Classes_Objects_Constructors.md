# Classes, Objects and Constructors

**Subject:** OOP · **Status:** Draft · **Asked by:** service

## One-Minute Answer

A **class** is a blueprint: it declares the fields an object holds and the methods that act on them. An **object**
is one instance of that blueprint, with its own copy of the instance fields, created with `new` in Java. A
**constructor** is the special method that runs once when an object is created and puts it into a valid starting
state; it has the class's name and no return type. Java gives you a **default** no-argument constructor only if
you write none; you can **overload** constructors with different parameters and **chain** them with `this(...)`
(same class) or `super(...)` (parent), which must be the first statement. `this` refers to the current object.

## Core Idea

```text
class Account            <- one definition (in the method area / metaspace)
   |  new Account("Asha", 500)
   v
object #1 (heap): owner="Asha", balance=500      <- its own fields
object #2 (heap): owner="Ravi", balance=0
reference variables (stack): a1 -> #1, a2 -> #2
```

Objects live on the heap; variables hold references to them. Two references can point at the same object, and an
object with no reachable references becomes eligible for garbage collection.

## Details

### Constructors in Java

```java
class Account {
    private final String owner;
    private long balance;
    private static int created = 0;                // one copy shared by all objects

    Account(String owner, long balance) {          // parameterized constructor
        if (balance < 0) throw new IllegalArgumentException("negative opening balance");
        this.owner = owner;                        // `this` disambiguates field vs parameter
        this.balance = balance;
        created++;
    }

    Account(String owner) {                        // overloaded constructor
        this(owner, 0);                            // chaining: must be the first statement
    }

    Account(Account other) {                       // copy constructor (Java has no built-in one)
        this(other.owner, other.balance);
    }

    String owner() { return owner; }
    long balance() { return balance; }
    static int created() { return created; }
}

class Main {
    public static void main(String[] args) {
        Account a = new Account("Asha", 500);
        Account b = new Account("Ravi");
        Account c = new Account(a);
        assert b.balance() == 0 && c.balance() == 500 && c.owner().equals("Asha");
        assert c != a;                             // a copy is a different object
        assert Account.created() == 3;
        try {
            new Account("Bad", -1);
            assert false : "invalid state accepted";
        } catch (IllegalArgumentException expected) { }
        assert Account.created() == 3;             // the failed constructor never counted
    }
}
```

* **Default constructor:** the compiler adds `Account() {}` only if the class declares no constructor at all. Once
  you write `Account(String)`, `new Account()` stops compiling.
* **Initialization order** when `new` runs: memory is zeroed (fields get 0, `false`, `null`), the parent's
  constructor runs (`super(...)`, implicit if omitted), then field initializers and instance initializer blocks in
  source order, then the rest of the constructor body.
* **Private constructor:** used for singletons, factory methods (`List.of`), and utility classes that must not be
  instantiated (`Math`).

### The same in Python

```python
class Account:
    created = 0                                   # class attribute, shared

    def __init__(self, owner, balance=0):         # one initializer; defaults replace overloading
        if balance < 0:
            raise ValueError("negative opening balance")
        self.owner = owner                        # `self` is explicit in Python
        self.balance = balance
        Account.created += 1

    @classmethod
    def copy_of(cls, other):                      # alternative constructor
        return cls(other.owner, other.balance)


a = Account("Asha", 500)
b = Account.copy_of(a)
assert (b.owner, b.balance) == ("Asha", 500) and b is not a
assert Account.created == 2
```

Python's `__new__` creates the object and `__init__` initializes it; you rarely override `__new__`. Python has no
constructor overloading, so default arguments and `@classmethod` factories do the job.

### Frequently asked follow-ups

| Question | Short answer |
|---|---|
| What is a constructor? | Code that initialises a new object (`__init__` in Python, a method named after the class in Java). Java can overload constructors. |
| `this` / `self`? | The current object; Java passes it implicitly, Python explicitly as the first parameter. |
| Can a constructor be private? | Yes — used for singletons and factory methods. |

## Interview Questions

### Q: Class vs object?

A class is the type: it describes fields and behaviour but holds no per-object data. An object is an instance
created from it at runtime, with its own state on the heap. One `Account` class, many account objects.

*Follow-ups:* where are static fields stored (once per class, not per object); is a class itself an object (in
Java, each loaded class has a `java.lang.Class` object; in Python, classes are objects of `type`).

### Q: Default, parameterized and copy constructors; constructor chaining with this() and super().

A default constructor takes no arguments; Java supplies one only when you declare none. A parameterized
constructor takes the values needed for a valid object. A copy constructor builds a new object from an existing
one; Java has none built in, so you write `Account(Account other)`. Chaining calls another constructor of the same
class with `this(...)` or the parent's with `super(...)`; either must be the first statement, so you cannot call
both.

*Follow-ups:* what happens if the parent has no no-arg constructor (the child must call `super(args)`
explicitly, or it does not compile); copy constructor vs `clone()` (prefer the constructor; `clone` is shallow by
default and awkward to get right).

### Q: Can a constructor be private, static, final or return a value?

Private: yes, to control creation (singleton, factory methods, utility classes). Static, final or abstract: no;
constructors are not inherited or overridden, and static makes no sense because a constructor works on a new
instance. Return a value: no; it has no return type, and a method with the class's name and a `void` return type is
just an oddly named method.

*Follow-ups:* can a constructor throw an exception (yes, and then no object reference escapes to the caller).

### Q: What do `this` and `self` refer to?

The object the method was called on. Java passes it implicitly; you write `this.x` to separate a field from a
parameter of the same name, `this(...)` to chain constructors, or pass `this` to other objects. Python passes it
explicitly as the first parameter of every instance method, named `self` by convention.

*Follow-ups:* can you use `this` in a static method (no; there is no current object).

### Q: How is an object created and garbage collected in Java?

`new` loads and initializes the class if needed, allocates memory on the heap, zeroes the fields, runs the
constructor chain from `Object` down, and returns a reference. The garbage collector later frees objects that no
live reference chain from a GC root (stack variables, static fields, active threads) can reach. You cannot free an
object yourself; setting a reference to `null` only makes it eligible.

*Follow-ups:* what is a memory leak in Java (objects still reachable but no longer needed, such as entries in a
static map that never shrinks).

## Gotchas

* Declaring any constructor removes the free default one.
* Calling an overridable method from a constructor runs the subclass version before the subclass's fields are
  initialized.
* `Account a2 = a1;` copies the reference, not the object.
* Static counters like `created` are shared across all instances and, in real code, across threads.

## Where I Used It

Not used in a project yet as a standalone exercise.

## Related

* [OOP index](README.md)
* Next: [Encapsulation and Access Modifiers](02_Encapsulation_and_Access.md)
* [Java Specifics Interviewers Ask](08_Java_Specifics.md) for `static`, `final` and garbage collection.

## Sources

Oracle, *The Java Tutorials: Learning the Java Language*, "Classes and Objects" (constructors, `this`, initializing
fields). Gosling et al., *The Java Language Specification* (SE 17), section 8.8 (constructor declarations) and
12.5 (creation of new class instances). Python documentation, "Classes" tutorial.
