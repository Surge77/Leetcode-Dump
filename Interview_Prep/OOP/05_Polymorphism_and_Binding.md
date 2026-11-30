# Polymorphism and Binding

**Subject:** OOP · **Status:** Stub · **Asked by:** service

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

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

Not answered yet.

### Q: Overloading vs overriding, and the rules for overriding (return type, access, exceptions).

Not answered yet.

### Q: Static vs dynamic binding; can you override a static or private method?

Not answered yet.

### Q: What is a virtual method table?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [OOP index](README.md)
* Previous: [Inheritance](04_Inheritance.md)
* Next: [Relationships, Coupling and Cohesion](06_Relationships_Coupling_Cohesion.md)

## Sources

Oracle, *The Java Tutorials: Learning the Java Language*; Joshua Bloch, *Effective Java* (3rd ed.); Java Tutorials: Polymorphism.
