# Case Study: Splitwise (Expense Sharing)

**Subject:** Low-Level Design and Machine Coding · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Users add expenses paid by one person and split among several, **equally**, by **exact amounts** or by **percentage**;
the system shows who owes whom and suggests settlements with few transfers. Keep money in **integer paise** and hand out
rounding remainders deterministically so shares always sum to the total. Put each split rule behind a **`SplitStrategy`**
interface (adding "by shares" is one new class) and validate inputs (exact amounts must sum to the total, percentages to
100). Track a **net balance** per user (positive: is owed, negative: owes) and record every expense so balances can be
recomputed. To settle, greedily match the largest creditor with the largest debtor, which needs at most n − 1 transfers;
the true minimum is NP-hard, so greedy is the standard answer.

## Core Idea

```mermaid
classDiagram
    ExpenseService --> SplitStrategy
    SplitStrategy <|.. EqualSplit
    SplitStrategy <|.. ExactSplit
    SplitStrategy <|.. PercentSplit
    ExpenseService --> Expense : records
    ExpenseService : +addExpense()
    ExpenseService : +balances()
    ExpenseService : +settle()
```

## Details

### Java solution

```java
import java.util.*;

interface SplitStrategy { Map<String, Long> shares(long totalPaise, List<String> users, List<Long> params); }

final class EqualSplit implements SplitStrategy {
    public Map<String, Long> shares(long total, List<String> users, List<Long> ignored) {
        Map<String, Long> out = new LinkedHashMap<>();
        long base = total / users.size(), extra = total % users.size();
        for (int i = 0; i < users.size(); i++) out.put(users.get(i), base + (i < extra ? 1 : 0));   // remainder to the first few
        return out;
    }
}
final class ExactSplit implements SplitStrategy {
    public Map<String, Long> shares(long total, List<String> users, List<Long> amounts) {
        if (amounts.stream().mapToLong(Long::longValue).sum() != total) throw new IllegalArgumentException("exact amounts must sum to the total");
        Map<String, Long> out = new LinkedHashMap<>();
        for (int i = 0; i < users.size(); i++) out.put(users.get(i), amounts.get(i));
        return out;
    }
}
final class PercentSplit implements SplitStrategy {
    public Map<String, Long> shares(long total, List<String> users, List<Long> percents) {
        if (percents.stream().mapToLong(Long::longValue).sum() != 100) throw new IllegalArgumentException("percentages must sum to 100");
        Map<String, Long> out = new LinkedHashMap<>();
        long assigned = 0;
        for (int i = 0; i < users.size(); i++) {
            long share = i == users.size() - 1 ? total - assigned : total * percents.get(i) / 100;   // last absorbs rounding
            out.put(users.get(i), share);
            assigned += share;
        }
        return out;
    }
}

record Transfer(String from, String to, long paise) {}

final class ExpenseService {
    private final Map<String, Long> net = new TreeMap<>();                 // + is owed, - owes
    void addExpense(String paidBy, long total, List<String> users, SplitStrategy split, List<Long> params) {
        Map<String, Long> shares = split.shares(total, users, params);
        net.merge(paidBy, total, Long::sum);
        shares.forEach((user, share) -> net.merge(user, -share, Long::sum));
    }
    Map<String, Long> balances() { return Collections.unmodifiableMap(net); }

    List<Transfer> settle() {                                              // greedy: biggest debtor pays biggest creditor
        PriorityQueue<long[]> creditors = new PriorityQueue<>((a, b) -> Long.compare(b[0], a[0]));
        PriorityQueue<long[]> debtors = new PriorityQueue<>((a, b) -> Long.compare(b[0], a[0]));
        List<String> names = new ArrayList<>(net.keySet());
        for (int i = 0; i < names.size(); i++) {
            long v = net.get(names.get(i));
            if (v > 0) creditors.add(new long[]{v, i});
            if (v < 0) debtors.add(new long[]{-v, i});
        }
        List<Transfer> out = new ArrayList<>();
        while (!creditors.isEmpty() && !debtors.isEmpty()) {
            long[] c = creditors.poll(), d = debtors.poll();
            long amount = Math.min(c[0], d[0]);
            out.add(new Transfer(names.get((int) d[1]), names.get((int) c[1]), amount));
            if (c[0] > amount) creditors.add(new long[]{c[0] - amount, c[1]});
            if (d[0] > amount) debtors.add(new long[]{d[0] - amount, d[1]});
        }
        return out;
    }
}

class Main {
    public static void main(String[] args) {
        assert new EqualSplit().shares(100, List.of("a", "b", "c"), List.of()).values().stream().toList().equals(List.of(34L, 33L, 33L));

        ExpenseService s = new ExpenseService();
        s.addExpense("asha", 3_000_00, List.of("asha", "ravi", "meera"), new EqualSplit(), List.of());          // dinner 3,000
        s.addExpense("ravi", 1_200_00, List.of("asha", "ravi"), new ExactSplit(), List.of(800_00L, 400_00L));    // cab 1,200
        s.addExpense("meera", 1_000_00, List.of("asha", "ravi", "meera"), new PercentSplit(), List.of(50L, 30L, 20L));
        Map<String, Long> b = s.balances();
        assert b.values().stream().mapToLong(Long::longValue).sum() == 0;          // money is conserved
        assert b.equals(Map.of("asha", 700_00L, "meera", -200_00L, "ravi", -500_00L));

        List<Transfer> plan = s.settle();
        assert plan.equals(List.of(new Transfer("ravi", "asha", 500_00), new Transfer("meera", "asha", 200_00)));

        try {
            s.addExpense("asha", 100, List.of("asha", "ravi"), new ExactSplit(), List.of(30L, 30L));
            assert false;
        } catch (IllegalArgumentException expected) { }
    }
}
```

Check of the balances: Asha paid 3,000 and owes 1,000 + 800 + 500 → +700; Ravi paid 1,200 and owes 1,000 + 400 + 300 →
−500; Meera paid 1,000 and owes 1,000 + 200 → −200.

### Python solution (original)

Requirements: add an expense paid by one user and split equally, by exact amounts or by percentage; show balances; settle up with the fewest transfers.

```python
from collections import defaultdict


class InvalidSplit(Exception):
    pass


def equal(amount, users, _):
    share, extra = divmod(round(amount * 100), len(users))  # work in paise to avoid float drift
    return {u: (share + (1 if i < extra else 0)) / 100 for i, u in enumerate(users)}


def exact(amount, users, values):
    if round(sum(values) * 100) != round(amount * 100):
        raise InvalidSplit("exact amounts must add up to the total")
    return dict(zip(users, values))


def percent(amount, users, values):
    if round(sum(values), 6) != 100:
        raise InvalidSplit("percentages must add up to 100")
    return {u: round(amount * p / 100, 2) for u, p in zip(users, values)}


class Ledger:
    def __init__(self):
        self.net = defaultdict(float)  # > 0: is owed money, < 0: owes money

    def add_expense(self, payer, amount, users, split=equal, values=None):
        for user, owed in split(amount, users, values).items():
            self.net[user] -= owed
        self.net[payer] += amount

    def settle(self):
        """Fewest transfers (greedy): the biggest debtor pays the biggest creditor."""
        debtors = sorted((v, u) for u, v in self.net.items() if v < -0.005)
        creditors = sorted(((-v, u) for u, v in self.net.items() if v > 0.005))
        transfers = []
        while debtors and creditors:
            debt, d = debtors.pop(0)
            credit, c = creditors.pop(0)
            paid = round(min(-debt, -credit), 2)
            transfers.append((d, c, paid))
            if round(-debt - paid, 2) > 0:
                debtors.insert(0, (debt + paid, d))
            if round(-credit - paid, 2) > 0:
                creditors.insert(0, (credit + paid, c))
        return transfers


ledger = Ledger()
ledger.add_expense("asha", 300, ["asha", "ben", "chen"])
ledger.add_expense("ben", 100, ["asha", "ben"], split=exact, values=[60, 40])
assert ledger.settle() == [("chen", "asha", 100.0), ("ben", "asha", 40.0)]
```

Talking points: money as integer paise (never floats in production), the split rules as a strategy (adding "shares" is one function), groups, an expense history so balances can be recomputed, and why the greedy settle isn't always optimal (true minimum transfers is NP-hard; greedy is the standard answer).

## Interview Questions

### Q: What are the requirements and core entities?

Add an expense with a payer, an amount, participants and a split type (equal, exact, percent); show each user's balance
and pairwise debts; suggest settlements; optionally groups and expense history. Entities: User, Group, Expense (payer,
amount, splits), Split strategies, and an ExpenseService (or BalanceSheet) that applies expenses and computes balances.

*Follow-ups:* store net balances or pairwise debts (net per user is enough for settlement; pairwise is needed to show
"Ravi owes Asha" before simplification).

### Q: Walk through adding an expense.

Validate the input for its split type, compute each participant's share in paise with the strategy (handing out rounding
remainders deterministically), credit the payer with the full amount and debit each participant their share, and record
the expense so balances can be rebuilt or edited later. The sum of all balances must stay zero.

*Follow-ups:* how do you edit or delete an expense (apply its reverse, then apply the new version; or recompute balances
from the expense log).

### Q: Which parts are likely to change, and which pattern handles them?

Split rules are the obvious variation point: new rules (by shares, by item, with tax and tip) become new SplitStrategy
classes chosen by a factory from the split type, without touching the service. Settlement can also be a strategy (greedy,
or keep only within groups). Notifications on new expenses are Observers.

*Follow-ups:* why integers for money (floating point cannot represent 0.10 exactly, and rounding errors accumulate).

### Q: How do you minimize the number of settlement transfers?

Compute each user's net balance, then repeatedly let the largest debtor pay the largest creditor the smaller of the two
amounts, removing whoever reaches zero; at most n − 1 transfers result. Finding the true minimum is NP-hard (it relates to
partitioning balances into zero-sum groups), so the greedy heuristic is the expected answer.

*Follow-ups:* the same with priority queues (two max-heaps keyed by amount, as in the Java code).

## Gotchas

* Equal splits of amounts that do not divide evenly must still sum to the total.
* Percentages that sum to 99 or 101 must be rejected, not silently normalized.
* Rounding in the percent split goes to one deterministic person, or balances drift by a paisa.

## Where I Used It

Not used in a project yet. [ledger-engine](https://github.com/Surge77/ledger-engine) applies the same invariant at
production scale: double-entry postings must sum to zero, and a reconciliation job checks it.

## Related

* [LLD index](../README.md)
* [Behavioral Patterns](../03_Behavioral_Patterns.md) for Strategy.
* [System Design: Case Study: Payments and a Ledger](../../System_Design/case_studies/Payments.md)

## Sources

Gamma, Helm, Johnson and Vlissides, *Design Patterns* (1994): Strategy, Factory Method. Verhoeff, "Settling Multiple Debts
Efficiently: An Invitation to Computing Science" (2004) on minimizing transfers. The Python version is this repository's
original solution, kept unchanged.
