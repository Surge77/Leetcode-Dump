# Case Study: Vending Machine

**Subject:** Low-Level Design and Machine Coding · **Status:** Draft · **Asked by:** product

## One-Minute Answer

A vending machine is the textbook **State pattern** problem: the same buttons mean different things depending on
whether the machine is **idle**, **has money** inserted, or is **dispensing** (and possibly **out of service**). Each
state is a class implementing the operations (`insertCoin`, `select`, `cancel`, `dispense`), so invalid actions are
rejected in one place instead of scattered `if` checks. Other parts: an **inventory** of products per slot with prices
and counts, a **coin inventory** for making change, and the rule that a purchase only completes if the product is in
stock **and** exact change can be returned; otherwise the money is refunded. Keep money in integer units. Extensions:
card payments (a payment strategy), admin restocking, and reporting sales.

## Core Idea

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> HasMoney : insert coin
    HasMoney --> HasMoney : insert more coins
    HasMoney --> Idle : cancel (refund)
    HasMoney --> Dispensing : select item (enough money, in stock, change possible)
    Dispensing --> Idle : item and change delivered
```

## Details

### Java solution

```java
import java.util.*;

interface MachineState {
    void insert(VendingMachine m, int coin);
    void select(VendingMachine m, String code);
    List<Integer> cancel(VendingMachine m);
}

final class Idle implements MachineState {
    public void insert(VendingMachine m, int coin) { m.accept(coin); m.state = new HasMoney(); }
    public void select(VendingMachine m, String code) { throw new IllegalStateException("insert money first"); }
    public List<Integer> cancel(VendingMachine m) { return List.of(); }
}

final class HasMoney implements MachineState {
    public void insert(VendingMachine m, int coin) { m.accept(coin); }
    public void select(VendingMachine m, String code) {
        VendingMachine.Item item = m.items.get(code);
        if (item == null || item.count == 0) throw new IllegalStateException("sold out: " + code);
        if (m.balance < item.price) throw new IllegalStateException("insert " + (item.price - m.balance) + " more");
        List<Integer> change = m.makeChange(m.balance - item.price);
        if (change == null) throw new IllegalStateException("exact change only");     // refuse rather than short-change
        m.state = new Dispensing();
        m.deliver(item, change);
        m.state = new Idle();
    }
    public List<Integer> cancel(VendingMachine m) { List<Integer> refund = m.refundAll(); m.state = new Idle(); return refund; }
}

final class Dispensing implements MachineState {
    public void insert(VendingMachine m, int coin) { throw new IllegalStateException("busy dispensing"); }
    public void select(VendingMachine m, String code) { throw new IllegalStateException("busy dispensing"); }
    public List<Integer> cancel(VendingMachine m) { throw new IllegalStateException("busy dispensing"); }
}

final class VendingMachine {
    static final class Item { final String name; final int price; int count; Item(String n, int p, int c) { name = n; price = p; count = c; } }
    static final Set<Integer> ACCEPTED = Set.of(1, 2, 5, 10, 20);
    final Map<String, Item> items = new HashMap<>();
    final TreeMap<Integer, Integer> coins = new TreeMap<>(Comparator.reverseOrder());   // denomination -> count in the machine
    private final List<Integer> inserted = new ArrayList<>();
    MachineState state = new Idle();
    int balance = 0;
    final List<String> dispensed = new ArrayList<>();
    List<Integer> lastChange = List.of();

    void accept(int coin) {
        if (!ACCEPTED.contains(coin)) throw new IllegalArgumentException("coin not accepted: " + coin);
        inserted.add(coin); balance += coin; coins.merge(coin, 1, Integer::sum);
    }

    List<Integer> makeChange(int amount) {                    // greedy over available coins; null if impossible
        List<Integer> out = new ArrayList<>();
        Map<Integer, Integer> left = new HashMap<>(coins);
        for (int coin : coins.keySet()) {
            while (amount >= coin && left.get(coin) > 0) { amount -= coin; left.merge(coin, -1, Integer::sum); out.add(coin); }
        }
        return amount == 0 ? out : null;
    }

    void deliver(Item item, List<Integer> change) {
        item.count--; dispensed.add(item.name);
        change.forEach(c -> coins.merge(c, -1, Integer::sum));
        lastChange = change; balance = 0; inserted.clear();
    }

    List<Integer> refundAll() {
        List<Integer> refund = new ArrayList<>(inserted);
        refund.forEach(c -> coins.merge(c, -1, Integer::sum));
        inserted.clear(); balance = 0;
        return refund;
    }

    void insert(int coin) { state.insert(this, coin); }
    void select(String code) { state.select(this, code); }
    List<Integer> cancel() { return state.cancel(this); }
}

class Main {
    public static void main(String[] args) {
        VendingMachine m = new VendingMachine();
        m.items.put("A1", new VendingMachine.Item("chips", 15, 2));
        m.items.put("B1", new VendingMachine.Item("cola", 25, 0));
        m.coins.put(5, 2); m.coins.put(2, 0); m.coins.put(1, 0);

        try { m.select("A1"); assert false; } catch (IllegalStateException expected) { }   // Idle: no money yet

        m.insert(20);
        m.select("A1");
        assert m.dispensed.equals(List.of("chips")) && m.lastChange.equals(List.of(5)) && m.state instanceof Idle;

        m.insert(10); m.insert(10);
        try { m.select("B1"); assert false; } catch (IllegalStateException expected) { }   // sold out, money kept
        assert m.cancel().equals(List.of(10, 10)) && m.state instanceof Idle;

        VendingMachine noChange = new VendingMachine();
        noChange.items.put("C1", new VendingMachine.Item("gum", 7, 5));
        noChange.insert(10);
        try { noChange.select("C1"); assert false; } catch (IllegalStateException e) { assert e.getMessage().equals("exact change only"); }
        try { noChange.insert(3); assert false; } catch (IllegalArgumentException expected) { }
    }
}
```

### Design notes

* **States:** Idle, HasMoney, Dispensing, OutOfService. Each implements every operation, throwing for invalid ones,
  so adding "maintenance mode" is one new class.
* **Inventory:** slot code → product, price, count; admin operations restock and collect cash.
* **Change-making:** greedy works for canonical coin systems (1, 2, 5, 10, 20) when coins are unlimited; with limited
  coins, greedy can fail where another combination exists, so a robust machine runs a small dynamic program (the
  [coin change](../../../DP_Knapsack/README.md) problem) or refuses non-exact payments.
* **Atomicity:** dispense and change must succeed together; on a mechanical failure, refund.

## Interview Questions

### Q: What are the requirements and core entities?

Accept coins (and maybe notes or cards), let the user select a product, dispense it with correct change or refund, allow
cancel, track product and coin inventory, and support restocking. Entities: VendingMachine (context), State
implementations, Product/Slot inventory, coin inventory, and a payment abstraction.

*Follow-ups:* what if two items are requested at once (the machine is single-user by nature; one transaction at a time).

### Q: Walk through buying an item.

In Idle, inserting a coin records it and moves to HasMoney. More coins add to the balance. Selecting checks stock and
price, computes change from available coins, and if possible moves to Dispensing, releases the item and change, and
returns to Idle; if the item is sold out, the price not covered, or change impossible, the machine stays in HasMoney with
a message, and cancel refunds the coins.

*Follow-ups:* why refund the exact coins inserted on cancel (users expect their own coins back, and it never depends on
the change inventory).

### Q: Why use the State pattern here?

Every operation's meaning depends on the current state, so without the pattern each method becomes a `switch` on state,
and adding a state means editing all of them. With one class per state, each state's rules live together, invalid
operations are rejected naturally, and new states are added without touching existing ones (open/closed).

*Follow-ups:* who changes the state (here the states set the next state on the context; alternatively a transition table).

### Q: How do you make change, and when does greedy fail?

Greedily give the largest coin not exceeding the remaining amount while coins of that denomination remain. With unlimited
coins of a canonical system (like 1, 2, 5, 10, 20), greedy is optimal. With limited coins it can fail: to return 6 with
coins {5, 3, 3} greedy takes 5 and is stuck, while 3 + 3 works. Then use dynamic programming over available coins, or
refuse the sale.

*Follow-ups:* the DP (bounded coin change over the coin inventory, minimizing the number of coins).

## Gotchas

* Accepting the money before checking stock and change, then having no way to refund correctly.
* Floating-point prices; use integer units.
* Forgetting to return to Idle after an exception in Dispensing.

## Where I Used It

Not used in a project yet.

## Related

* [LLD index](../README.md)
* [Behavioral Patterns](../03_Behavioral_Patterns.md) for State.

## Sources

Gamma et al., *Design Patterns* (1994): State. Freeman and Robson, *Head First Design Patterns* (2nd ed.), ch. 10 (the
State pattern, using a gumball machine). Kozen and Zaks, "Optimal bounds for the change-making problem" (1994) on when
greedy change-making is optimal.
