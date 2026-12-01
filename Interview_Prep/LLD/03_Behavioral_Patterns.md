# Behavioral Patterns

**Subject:** Low-Level Design and Machine Coding · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Behavioral patterns organize **how objects communicate and share responsibility**. **Strategy** puts interchangeable
algorithms behind one interface and picks one at runtime (pricing, split rules, eviction), and it is the single most
useful pattern in machine-coding rounds. **Observer** lets subscribers react to an event without the publisher knowing
them (notify waiting users when a slot frees). **State** moves behaviour that depends on a lifecycle stage into one class
per state, replacing sprawling `if`/`switch` blocks (a vending machine, an order). **Command** turns a request into an
object, enabling queues, logging and undo. **Template Method** fixes an algorithm's skeleton in a base class and lets
subclasses fill in steps. **Chain of Responsibility** passes a request along handlers until one deals with it
(middleware, approval levels). **Iterator** walks a collection without exposing its internals.

## Core Idea

| Pattern | Replaces | Machine-coding example |
|---|---|---|
| Strategy | `if (type == ...)` chains choosing an algorithm | Split strategies, fee calculators, slot allocation |
| Observer | Hard-coded calls to everyone who cares | Display boards, notifications, waitlists |
| State | `switch (state)` in every method | Vending machine, elevator, order lifecycle |
| Command | Direct calls you cannot queue or undo | Editor actions with undo, job queues |
| Template Method | Copy-pasted algorithms with small differences | Report exporters (CSV, PDF) sharing steps |
| Chain of Responsibility | One method checking every rule | Request validation, discount rules, expense approvals |
| Iterator | Exposing internal arrays or lists | Paged results, custom collections |

## Details

### Six patterns, checked

```java
import java.util.*;
import java.util.function.Consumer;

// Strategy
interface FeeStrategy { long fee(long hours); }
final class FlatFee implements FeeStrategy { public long fee(long h) { return 50; } }
final class HourlyFee implements FeeStrategy { public long fee(long h) { return Math.max(1, h) * 20; } }

// Observer
final class SlotBoard {
    private final List<Consumer<String>> subscribers = new ArrayList<>();
    void subscribe(Consumer<String> s) { subscribers.add(s); }
    void slotFreed(String slot) { subscribers.forEach(s -> s.accept(slot)); }
}

// State: each state decides what the operations mean
interface OrderState { OrderState pay(); OrderState ship(); String name(); }
final class Created implements OrderState {
    public OrderState pay() { return new Paid(); }
    public OrderState ship() { throw new IllegalStateException("pay first"); }
    public String name() { return "CREATED"; }
}
final class Paid implements OrderState {
    public OrderState pay() { throw new IllegalStateException("already paid"); }
    public OrderState ship() { return new Shipped(); }
    public String name() { return "PAID"; }
}
final class Shipped implements OrderState {
    public OrderState pay() { throw new IllegalStateException("already paid"); }
    public OrderState ship() { throw new IllegalStateException("already shipped"); }
    public String name() { return "SHIPPED"; }
}

// Command with undo
interface Command { void execute(); void undo(); }
final class Editor {
    final StringBuilder text = new StringBuilder();
    private final Deque<Command> history = new ArrayDeque<>();
    void run(Command c) { c.execute(); history.push(c); }
    void undo() { if (!history.isEmpty()) history.pop().undo(); }
    Command type(String s) {
        return new Command() {
            public void execute() { text.append(s); }
            public void undo() { text.setLength(text.length() - s.length()); }
        };
    }
}

// Template Method
abstract class Exporter {
    final String export(List<String> rows) { return header() + String.join(separator(), rows) + footer(); }   // fixed skeleton
    abstract String header(); abstract String separator();
    String footer() { return ""; }                                     // optional hook
}
final class CsvExporter extends Exporter { String header() { return "name\n"; } String separator() { return "\n"; } }
final class HtmlExporter extends Exporter {
    String header() { return "<ul><li>"; } String separator() { return "</li><li>"; } String footer() { return "</li></ul>"; }
}

// Chain of Responsibility: approval by amount
abstract class Approver {
    private Approver next;
    Approver then(Approver n) { next = n; return n; }
    String approve(long amount) { return canApprove(amount) ? name() : next == null ? "REJECTED" : next.approve(amount); }
    abstract boolean canApprove(long amount); abstract String name();
}
final class Lead extends Approver { boolean canApprove(long a) { return a <= 10_000; } String name() { return "lead"; } }
final class Manager extends Approver { boolean canApprove(long a) { return a <= 100_000; } String name() { return "manager"; } }
final class Director extends Approver { boolean canApprove(long a) { return a <= 1_000_000; } String name() { return "director"; } }

class Main {
    public static void main(String[] args) {
        Map<String, FeeStrategy> pricing = Map.of("mall", new FlatFee(), "airport", new HourlyFee());
        assert pricing.get("mall").fee(5) == 50 && pricing.get("airport").fee(5) == 100;

        SlotBoard board = new SlotBoard();
        List<String> notified = new ArrayList<>();
        board.subscribe(s -> notified.add("display:" + s));
        board.subscribe(s -> notified.add("sms:" + s));
        board.slotFreed("F1-07");
        assert notified.equals(List.of("display:F1-07", "sms:F1-07"));

        OrderState order = new Created();
        try { order.ship(); assert false; } catch (IllegalStateException expected) { }
        order = order.pay().ship();
        assert order.name().equals("SHIPPED");

        Editor ed = new Editor();
        ed.run(ed.type("Hello"));
        ed.run(ed.type(", world"));
        ed.undo();
        assert ed.text.toString().equals("Hello");

        List<String> rows = List.of("asha", "ravi");
        assert new CsvExporter().export(rows).equals("name\nasha\nravi");
        assert new HtmlExporter().export(rows).equals("<ul><li>asha</li><li>ravi</li></ul>");

        Approver chain = new Lead();
        chain.then(new Manager()).then(new Director());
        assert chain.approve(5_000).equals("lead") && chain.approve(50_000).equals("manager");
        assert chain.approve(500_000).equals("director") && chain.approve(5_000_000).equals("REJECTED");

        Iterator<Integer> evens = new Iterator<>() {                    // Iterator: walk without exposing storage
            int next = 0;
            public boolean hasNext() { return next <= 6; }
            public Integer next() { int v = next; next += 2; return v; }
        };
        List<Integer> seen = new ArrayList<>();
        evens.forEachRemaining(seen::add);
        assert seen.equals(List.of(0, 2, 4, 6));
    }
}
```

### Choosing quickly in a machine-coding round

* A requirement says "different ways to compute X" or "the interviewer may add another rule": **Strategy**.
* "Notify", "subscribe", "when X happens, also do Y": **Observer** (or an event bus).
* An entity with a lifecycle and operations that are valid only in some stages: **State**.
* "Undo", "replay", "queue these operations": **Command**.
* "Same steps, small differences per variant": **Template Method** (or Strategy for the varying step, preferred when
  composition fits).
* "Several rules or levels, first one that applies wins": **Chain of Responsibility**.

## Interview Questions

### Q: Strategy vs State?

Both delegate to an object behind an interface. In Strategy, the client chooses the algorithm and strategies are
independent of each other (flat or hourly pricing). In State, the object's behaviour changes as its internal state
changes, and states usually decide the transitions themselves (a paid order can ship; a created one cannot). Strategy is
about *how* something is done; State is about *what is allowed now*.

*Follow-ups:* how does State remove switch statements (each state class implements every operation for that state, so
adding a state adds a class rather than editing every switch).

### Q: Explain the Observer pattern and a pitfall.

A subject keeps a list of observers and notifies them when something happens, so the subject does not depend on what
they do with it: displays, notifications and analytics can subscribe independently. Pitfalls: observers that are never
unsubscribed leak memory, notification order is implicit, a slow or failing observer can block the subject, and
cascades of updates are hard to trace. In distributed systems the same idea becomes pub/sub over a message broker.

*Follow-ups:* Observer vs pub/sub (Observer is in-process and direct; pub/sub puts a broker between publishers and
subscribers).

### Q: How would you implement undo/redo?

Represent each user action as a Command with `execute` and `undo`, push executed commands on an undo stack, and on undo
pop one, call `undo`, and push it on a redo stack (cleared when a new command runs). For large state, store compact
inverse operations rather than full snapshots, or use the Memento pattern to snapshot and restore.

*Follow-ups:* what about collaborative editors (undo must apply only the user's own operations, transformed against
others').

### Q: When is Chain of Responsibility a good fit?

When several handlers might process a request and the sender should not know which: request validation and
authentication middleware, logging levels, discount rules, or approval limits by amount. Each handler handles or passes
the request on, and the chain can be reordered or extended without touching the sender.

*Follow-ups:* the risk (a request can fall off the end unhandled; define a default).

## Gotchas

* Pattern-stuffing a 45-minute round (a factory for every class) costs time and readability; use patterns where
  requirements vary.
* Template Method couples subclasses to the base class; prefer Strategy when the varying part is small.
* Observer notifications inside a loop that modifies the subscriber list throw `ConcurrentModificationException`.

## Where I Used It

[AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) uses Strategy (provider selection) and an event-driven
Observer idea at system scale: webhooks feed Kafka, and decoupled consumers act on the events.

## Related

* [LLD index](README.md)
* Previous: [Structural Patterns](02_Structural_Patterns.md)
* [OOP: SOLID Principles](../OOP/07_SOLID.md) for the open/closed principle behind Strategy.
* [Case Study: Vending Machine](case_studies/Vending_Machine.md) and [Elevator System](case_studies/Elevator.md) use State.

## Sources

Gamma, Helm, Johnson and Vlissides, *Design Patterns* (1994), behavioral patterns (Chain of Responsibility, Command,
Iterator, Observer, State, Strategy, Template Method). Freeman and Robson, *Head First Design Patterns* (2nd ed.), ch. 1
(Strategy), 2 (Observer), 6 (Command), 8 (Template Method) and 10 (State). Refactoring.Guru, "Behavioral Design
Patterns".
