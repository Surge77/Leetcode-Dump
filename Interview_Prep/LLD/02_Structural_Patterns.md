# Structural Patterns

**Subject:** Low-Level Design and Machine Coding · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Structural patterns are about **composing objects** so they fit together without tight coupling. **Adapter** wraps a
class with an incompatible interface so it can be used where another interface is expected (a third-party payment SDK
behind your `PaymentGateway`). **Decorator** wraps an object that has the same interface to add behaviour (caching,
logging, retries) without subclassing, and decorators stack. **Facade** offers one simple entry point to a complex
subsystem (`checkout()` hiding inventory, payment and shipping). **Proxy** stands in for another object with the same
interface to control access: lazy loading, access checks, remote calls, or caching. **Composite** treats individual
objects and groups uniformly as a tree (files and folders, menu items and submenus). The tell-tale difference between
Adapter, Decorator and Proxy is intent: change the interface, add behaviour, or control access.

## Core Idea

| Pattern | Wraps | Interface exposed | Intent |
|---|---|---|---|
| Adapter | An incompatible class | A *different* interface (the one clients expect) | Make it fit |
| Decorator | An object of the same interface | The *same* interface | Add responsibilities, stackable |
| Proxy | An object of the same interface | The *same* interface | Control access (lazy, remote, protection, caching) |
| Facade | A whole subsystem | A new, simpler interface | Simplify |
| Composite | Children of the same interface | The *same* interface for leaf and group | Treat part and whole alike |

## Details

### Five patterns, checked

```java
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

// Adapter: a vendor SDK with a different shape, adapted to our interface.
interface PaymentGateway { boolean pay(String orderId, long paise); }
final class VendorSdk {                                         // cannot change this class
    String makeCharge(double rupees, String reference) { return rupees > 0 ? "SUCCESS:" + reference : "FAILED"; }
}
final class VendorAdapter implements PaymentGateway {
    private final VendorSdk sdk = new VendorSdk();
    public boolean pay(String orderId, long paise) { return sdk.makeCharge(paise / 100.0, orderId).startsWith("SUCCESS"); }
}

// Decorator: add caching and counting around any repository, stackable.
interface PriceRepo { long price(String sku); }
final class DbPriceRepo implements PriceRepo {
    int dbCalls = 0;
    public long price(String sku) { dbCalls++; return sku.length() * 1000L; }
}
final class CachingRepo implements PriceRepo {
    private final PriceRepo inner; private final Map<String, Long> cache = new HashMap<>();
    CachingRepo(PriceRepo inner) { this.inner = inner; }
    public long price(String sku) { return cache.computeIfAbsent(sku, inner::price); }
}
final class LoggingRepo implements PriceRepo {
    private final PriceRepo inner; final List<String> log = new ArrayList<>();
    LoggingRepo(PriceRepo inner) { this.inner = inner; }
    public long price(String sku) { log.add("price " + sku); return inner.price(sku); }
}

// Proxy: same interface, controls access.
interface Report { String content(); }
final class SalaryReport implements Report { public String content() { return "salaries..."; } }
final class ProtectedReport implements Report {
    private final Report real; private final String role;
    ProtectedReport(Report real, String role) { this.real = real; this.role = role; }
    public String content() {
        if (!role.equals("HR")) throw new SecurityException("forbidden");
        return real.content();
    }
}

// Composite: files and folders through one interface.
interface Node { long size(); }
record FileNode(long size) implements Node {}
final class Folder implements Node {
    private final List<Node> children = new ArrayList<>();
    Folder add(Node n) { children.add(n); return this; }
    public long size() { return children.stream().mapToLong(Node::size).sum(); }   // recursion through the tree
}

// Facade: one call hides a subsystem.
final class CheckoutFacade {
    final List<String> steps = new ArrayList<>();
    private final PaymentGateway gateway;
    CheckoutFacade(PaymentGateway gateway) { this.gateway = gateway; }
    boolean checkout(String orderId, long paise) {
        steps.add("reserve stock");
        if (!gateway.pay(orderId, paise)) { steps.add("release stock"); return false; }
        steps.add("create shipment");
        return true;
    }
}

class Main {
    public static void main(String[] args) {
        PaymentGateway gw = new VendorAdapter();
        assert gw.pay("A17", 49_900) && !gw.pay("A18", 0);

        DbPriceRepo db = new DbPriceRepo();
        LoggingRepo repo = new LoggingRepo(new CachingRepo(db));      // decorators stack
        repo.price("pen"); repo.price("pen"); repo.price("book");
        assert db.dbCalls == 2 && repo.log.size() == 3;                // cached once, logged every time

        assert new ProtectedReport(new SalaryReport(), "HR").content().startsWith("salaries");
        try { new ProtectedReport(new SalaryReport(), "intern").content(); assert false; } catch (SecurityException expected) { }

        Node root = new Folder().add(new FileNode(10)).add(new Folder().add(new FileNode(5)).add(new FileNode(7)));
        assert root.size() == 22;

        CheckoutFacade shop = new CheckoutFacade(gw);
        assert shop.checkout("A19", 1_000) && shop.steps.equals(List.of("reserve stock", "create shipment"));
    }
}
```

### Where they show up

* **Adapter:** wrapping legacy systems or vendor SDKs; `InputStreamReader` adapts a byte stream to a character reader;
  `Arrays.asList` adapts an array to a `List`.
* **Decorator:** Java I/O (`new BufferedReader(new InputStreamReader(in))`), `Collections.unmodifiableList`, HTTP
  middleware, retry/caching wrappers around clients.
* **Proxy:** Spring's `@Transactional` and `@Cacheable` (generated proxies wrap your beans), Hibernate lazy-loading
  proxies, RPC client stubs.
* **Facade:** a service class that orchestrates repositories and clients; SLF4J as a facade over logging libraries.
* **Composite:** file systems, UI component trees, organization charts, expression trees.

## Interview Questions

### Q: Adapter vs Decorator vs Proxy?

All three wrap another object. An adapter converts an interface into a different one the client expects, without
changing behaviour. A decorator keeps the same interface and adds behaviour around calls, and several can be layered. A
proxy keeps the same interface and controls access to the real object: creating it lazily, checking permissions,
caching, or forwarding to a remote server. The difference is intent, which is what interviewers listen for.

*Follow-ups:* is Spring AOP a proxy or a decorator (implemented with proxies; the advice it applies, such as transactions
or logging, works like a decorator).

### Q: Why prefer Decorator over subclassing?

Subclassing fixes combinations at compile time and multiplies classes: caching, logging and retrying in every combination
needs many subclasses. Decorators add one responsibility each and are combined at runtime in any order, follow the
open/closed principle, and keep each class small. The cost is more small objects and indirection when debugging.

*Follow-ups:* show a stack (`new LoggingRepo(new CachingRepo(new DbRepo()))`, as in the code above).

### Q: When would you use a Facade, and what is the risk?

When clients need a simple operation that involves many subsystem classes, such as placing an order (inventory, payment,
shipping, notifications). The facade gives one entry point, hides ordering and error handling, and decouples clients from
subsystem changes. The risk is that it grows into a god class; keep it thin and delegating.

*Follow-ups:* facade vs adapter (a facade simplifies a subsystem with a new interface; an adapter converts one interface
into another that already exists).

## Gotchas

* A decorator that does not implement the full interface breaks substitutability.
* Deep decorator stacks make stack traces long and ordering bugs subtle (caching before or after logging changes logs).
* Calling a Spring-proxied method from inside the same class bypasses the proxy (no transaction, no cache).
* Composite operations on large trees need care with recursion depth and cycles.

## Where I Used It

[AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) puts LLM providers (Groq, Gemini) behind one interface,
which is the Adapter pattern. Redis diff caching sits in front of GitHub API calls in a Decorator or Proxy role, and
Spring's proxies handle transactions.

## Related

* [LLD index](README.md)
* Previous: [Creational Patterns](01_Creational_Patterns.md)
* Next: [Behavioral Patterns](03_Behavioral_Patterns.md)
* [OOP: Relationships, Coupling and Cohesion](../OOP/06_Relationships_Coupling_Cohesion.md) for composition.

## Sources

Gamma, Helm, Johnson and Vlissides, *Design Patterns* (1994), structural patterns (Adapter, Composite, Decorator, Facade,
Proxy). Freeman and Robson, *Head First Design Patterns* (2nd ed.), ch. 3 (Decorator), 7 (Adapter and Facade), 9
(Composite) and 11 (Proxy). Spring Framework documentation, "AOP Proxies".
