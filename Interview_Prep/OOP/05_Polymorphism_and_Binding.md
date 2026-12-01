# Polymorphism and Binding

**Subject:** OOP · **Status:** Draft · **Asked by:** service

## One-Minute Answer

Polymorphism means one interface, many forms: the same call does different things depending on the object.
**Compile-time (static) polymorphism** is **method overloading**: several methods with the same name but different
parameter lists, and the compiler picks one from the argument types. **Runtime (dynamic) polymorphism** is
**method overriding**: a subclass redefines a parent method with the same signature, and the JVM picks the version
from the object's actual class at runtime (**dynamic binding**, implemented with a virtual method table). Static,
private and final methods, and fields, are bound at compile time and are not polymorphic. Runtime polymorphism is
what lets code depend on `Shape` and work with any future subclass.

## Core Idea

| | Overloading | Overriding |
|---|---|---|
| Where | Same class (or inherited) | Subclass redefines a parent method |
| Signature | Same name, **different parameters** | Same name **and** parameters |
| Return type | Can differ | Same or a subtype (covariant) |
| Decided | At compile time, from the **reference and argument types** | At runtime, from the **object's class** |
| Access | Any | Same or wider, never narrower |
| Checked exceptions | Any | Same, narrower or none |

## Details

### Java: both kinds, and what is not polymorphic

```java
class Printer {
    String print(int x)    { return "int " + x; }          // overloads: chosen at compile time
    String print(long x)   { return "long " + x; }
    String print(Object o) { return "object " + o; }
}

class Animal {
    String sound() { return "..."; }
    static String category() { return "animal"; }          // static: hidden, not overridden
    String name = "animal";                                 // fields are never polymorphic
}

class Dog extends Animal {
    @Override String sound() { return "woof"; }
    static String category() { return "dog"; }
    String name = "dog";
}

class Main {
    public static void main(String[] args) {
        Printer p = new Printer();
        assert p.print(5).equals("int 5");
        assert p.print(5L).equals("long 5");
        assert p.print("hi").equals("object hi");
        Object boxed = 5;
        assert p.print(boxed).equals("object 5");           // static type Object decides, not the value

        Animal a = new Dog();                               // parent reference, child object
        assert a.sound().equals("woof");                    // dynamic binding: the object's class wins
        assert a.name.equals("animal");                     // field access uses the reference type
        assert Animal.category().equals("animal") && Dog.category().equals("dog");
    }
}
```

* Overload resolution happens in phases: exact match and widening (`int` to `long`) first, then boxing (`int` to
  `Integer`), then varargs. `print(5)` picks `int` before `long` before `Object`.
* Changing only the return type is not an overload; it does not compile.
* A **covariant return**: `Dog clone()` may override `Animal clone()`.

### How dynamic binding works

Each class has a **virtual method table** (vtable): an array of pointers to the implementations of its overridable
methods, where a subclass's table copies the parent's and replaces the entries it overrides. A call `a.sound()`
compiles to "slot k of the receiver's table", so at runtime the JVM looks up the receiver's class and jumps to its
slot. Static, private and final methods need no table lookup, which is why they bind statically (and why the JIT
can inline aggressively when a call site only ever sees one class).

### 4. Polymorphism — one interface, many forms

```python
class Shape:
    def area(self) -> float:
        raise NotImplementedError


class Rectangle(Shape):
    def __init__(self, w: float, h: float):
        self.w, self.h = w, h

    def area(self) -> float:
        return self.w * self.h


class Circle(Shape):
    def __init__(self, r: float):
        self.r = r

    def area(self) -> float:
        return 3.14159 * self.r * self.r


shapes = [Rectangle(2, 3), Circle(1)]
assert [round(s.area(), 2) for s in shapes] == [6, 3.14]  # same call, different behaviour
```

* **Runtime polymorphism** = method **overriding** (the call is resolved by the object's actual type).
* **Compile-time polymorphism** = method **overloading** (same name, different parameter lists). Java supports it; Python does not (a later `def` with the same name replaces the earlier one) — use default arguments or `*args` instead.

### Frequently asked follow-ups

| Question | Short answer |
|---|---|
| Overloading vs overriding? | Overloading: same name, different parameters, same class, resolved at compile time. Overriding: subclass redefines a parent method with the same signature, resolved at runtime. |

## Interview Questions

### Q: Compile-time vs runtime polymorphism?

Compile-time polymorphism is overloading (and, in some languages, operator overloading and generics): the compiler
chooses the method from the declared types of the arguments. Runtime polymorphism is overriding: the call is
dispatched on the actual class of the object when the program runs, so a `List<Shape>` can hold circles and
rectangles and `shape.area()` calls the right one.

*Follow-ups:* which one gives extensibility (runtime: new subclasses work with old code unchanged).

### Q: Overloading vs overriding, and the rules for overriding (return type, access, exceptions).

Overloading: same name, different parameter lists, resolved at compile time. Overriding: a subclass method with the
same name and parameters as an inherited one, resolved at runtime. Override rules: same parameters; same return
type or a subtype; access the same or wider; no new or broader checked exceptions; the parent method must not be
`final`, `static` or `private`. `@Override` makes the compiler verify all of this.

*Follow-ups:* is `main` overloadable (yes, but the JVM only calls `main(String[])`).

### Q: Static vs dynamic binding; can you override a static or private method?

Static binding resolves the target at compile time: overloads, static, private and final methods, and field
access. Dynamic binding resolves it at runtime from the object's class: overridden instance methods. A static
method with the same signature in a subclass **hides** the parent's (which one runs depends on the reference type);
a private method is not visible to the subclass, so a same-named method there is a new, unrelated method.

*Follow-ups:* why does field access use the reference type (fields are not dispatched through the vtable).

### Q: What is a virtual method table?

A per-class table of pointers to the implementations of its virtual (overridable) methods. A subclass's table
starts as a copy of its parent's with overridden entries replaced and new methods appended. A virtual call loads the
object's class, reads the method's slot, and jumps there, which is constant-time dynamic dispatch.

*Follow-ups:* are all Java instance methods virtual (yes, unless `private`, `final` or `static`; C++ methods are
non-virtual unless declared `virtual`).

## Gotchas

* `print(null)` with `print(String)` and `print(Object)` overloads picks the most specific (`String`); with two
  unrelated reference types it is ambiguous and does not compile.
* Overloading on boxed vs primitive types (`remove(int index)` vs `remove(Object o)` on `List<Integer>`) is a
  classic bug.
* Fields and static methods look polymorphic but are not.
* Python has no overloading by signature; a second `def` with the same name replaces the first.

## Where I Used It

Not used in a project yet as a standalone exercise.

## Related

* [OOP index](README.md)
* Previous: [Inheritance](04_Inheritance.md)
* Next: [Relationships, Coupling and Cohesion](06_Relationships_Coupling_Cohesion.md)

## Sources

Oracle, *The Java Tutorials*, "Polymorphism" and "Overriding and Hiding Methods". *The Java Language Specification*
(SE 17), section 8.4.8 (inheritance, overriding and hiding) and 15.12 (method invocation and overload resolution).
Bloch, *Effective Java* (3rd ed.), item 52 (use overloading judiciously).
