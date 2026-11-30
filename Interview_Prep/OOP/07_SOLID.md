# SOLID Principles

**Subject:** OOP · **Status:** Stub · **Asked by:** both

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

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

Not answered yet.

### Q: Show a Liskov substitution violation (square and rectangle).

Not answered yet.

### Q: How does the open/closed principle show up with the strategy pattern?

Not answered yet.

### Q: Interface segregation vs single responsibility?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Candidate: [AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot), layered controller/service/persistence design with swappable LLM providers.

## Related

* [OOP index](README.md)
* Previous: [Relationships, Coupling and Cohesion](06_Relationships_Coupling_Cohesion.md)
* Next: [Java Specifics Interviewers Ask](08_Java_Specifics.md)

## Sources

Oracle, *The Java Tutorials: Learning the Java Language*; Joshua Bloch, *Effective Java* (3rd ed.); Robert C. Martin, *Clean Architecture*, part III.
