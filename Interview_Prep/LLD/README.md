# Low-Level Design and Machine Coding

Machine-coding rounds (common at Indian product companies) give you 60–120 minutes to build a small working system in
clean, extensible code. LLD rounds ask for the classes and their interactions on a whiteboard. Both reward the same
habits. This folder has the design patterns as concept notes and ten machine-coding problems as case studies, solved in
Java (each `java` block is a runnable `class Main` that asserts its behaviour) with the original Python solutions kept
for the first three. SOLID and the four pillars are in [OOP](../OOP/README.md).

**Status** is `Stub` (outline), `Draft` (written in full, not yet reviewed) or `Reviewed` (checked and rewritten in
the author's own words). Every note follows [the concept template](../../LeetcodeTemplates/ConceptTemplate.md).

## The Approach (say it out loud)

1. **Clarify scope** (5 min): the 3–5 operations that must work; what's out (persistence, auth, UI).
2. **Nouns → classes, verbs → methods.** Find the entities and the one *service* class that coordinates them.
3. **Find what varies** (pricing rules, split types, strategies) and put it behind an interface. That's where interviewers add requirements mid-round.
4. **Code the happy path end to end first**, then validation and errors (custom exceptions, not prints).
5. **Demo it** with a short driver, and say what you'd add next (concurrency, persistence, tests).

Signals graders look for: small classes with one job, no god class, enums instead of magic strings, dependency injection for strategies, meaningful errors, and code that's easy to extend without editing existing classes (open/closed).

## Design Patterns You Will Actually Use

| Pattern | Use it when | Example |
|---|---|---|
| **Strategy** | an algorithm varies (pricing, splitting, eviction) | `SplitStrategy.equal/exact/percent` |
| **Factory** | creation depends on a type value | `VehicleFactory.create("car")` |
| **Observer** | others react to an event | notify riders when a parking slot frees up |
| **State** | behaviour depends on a lifecycle stage | order: created → paid → shipped |
| **Singleton** | exactly one shared instance (use sparingly; prefer injecting it) | a config or ID generator |
| **Builder** | many optional constructor arguments | `Query.builder().where(...).limit(10)` |
| **Decorator** | add behaviour without subclassing | caching or logging around a repository |

## Topics

| # | Topic | Status | Asked by |
|---|---|---|---|
| 01 | [Creational Patterns](01_Creational_Patterns.md) | Draft | product |
| 02 | [Structural Patterns](02_Structural_Patterns.md) | Draft | product |
| 03 | [Behavioral Patterns](03_Behavioral_Patterns.md) | Draft | product |

## Case Studies

| Case study | Status |
|---|---|
| [Parking Lot](case_studies/Parking_Lot.md) | Draft |
| [Splitwise (Expense Sharing)](case_studies/Splitwise.md) | Draft |
| [In-Memory Key-Value Store with TTL](case_studies/KV_Store_TTL.md) | Draft |
| [Elevator System](case_studies/Elevator.md) | Draft |
| [Movie Ticket Booking](case_studies/Movie_Booking.md) | Draft |
| [Vending Machine](case_studies/Vending_Machine.md) | Draft |
| [Library Management](case_studies/Library.md) | Draft |
| [Snake and Ladder](case_studies/Snake_and_Ladder.md) | Draft |
| [Logger and Rate Limiter](case_studies/Logger_and_Rate_Limiter.md) | Draft |
| [Tic-Tac-Toe (N x N)](case_studies/Tic_Tac_Toe.md) | Draft |

For each problem: write the class list in 5 minutes, then code the core flow in 45, then talk through extensions.
