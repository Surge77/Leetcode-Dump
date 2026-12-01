# Case Study: Payments and a Ledger

**Subject:** System Design · **Status:** Draft · **Asked by:** product

## One-Minute Answer

A payment system must never lose or double-move money, so correctness beats throughput. Record money in a
**double-entry ledger**: every transfer writes balanced entries (a debit on one account and an equal credit on another)
in **one database transaction**, so the sum of all entries is always zero and balances are derived from entries.
Every request carries an **idempotency key** stored under a unique constraint, so client retries apply once.
Concurrent transfers lock the affected account rows in a fixed order (or use serializable transactions with retry).
Calls to external processors (card networks, UPI) are asynchronous and unreliable, so payments move through a
**state machine** driven by webhooks and polling, and a **reconciliation** job compares the ledger with the
processor's settlement reports. Use a strongly consistent relational database and integer amounts in minor units
(paise), never floats.

## Core Idea

```mermaid
stateDiagram-v2
    [*] --> Created : POST /payments (Idempotency-Key)
    Created --> Authorized : processor approves
    Created --> Failed : declined / timeout
    Authorized --> Captured : capture request
    Captured --> Settled : settlement report matches
    Captured --> Refunded : refund
    Settled --> Refunded : refund
```

Every state change writes ledger entries and an outbox event in the same transaction.

## Details

### A double-entry ledger with idempotent transfers, checked

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE accounts (id TEXT PRIMARY KEY, allow_negative INTEGER NOT NULL DEFAULT 0);
CREATE TABLE transfers (idempotency_key TEXT PRIMARY KEY, amount INTEGER NOT NULL CHECK (amount > 0));
CREATE TABLE entries (transfer TEXT REFERENCES transfers(idempotency_key), account TEXT, amount INTEGER NOT NULL);
INSERT INTO accounts VALUES ('world', 1), ('asha', 0), ('ravi', 0);
""")


def balance(account):
    return db.execute("SELECT COALESCE(SUM(amount), 0) FROM entries WHERE account = ?", (account,)).fetchone()[0]


def transfer(key, src, dst, paise):
    try:
        with db:                                                 # both legs and the key, or nothing
            db.execute("INSERT INTO transfers VALUES (?, ?)", (key, paise))       # duplicate key -> IntegrityError
            negative_ok = db.execute("SELECT allow_negative FROM accounts WHERE id = ?", (src,)).fetchone()[0]
            if not negative_ok and balance(src) < paise:
                raise ValueError("insufficient funds")           # rolls back the transfers row too
            db.executemany("INSERT INTO entries VALUES (?, ?, ?)", [(key, src, -paise), (key, dst, paise)])
        return "applied"
    except sqlite3.IntegrityError:
        return "duplicate"
    except ValueError as err:
        return str(err)


assert transfer("dep-1", "world", "asha", 50_000) == "applied"           # money enters: 500.00 rupees
assert transfer("t-1", "asha", "ravi", 20_000) == "applied"
assert transfer("t-1", "asha", "ravi", 20_000) == "duplicate"            # client retry: applied once
assert transfer("t-2", "ravi", "asha", 99_999) == "insufficient funds"
assert (balance("asha"), balance("ravi")) == (30_000, 20_000)
assert db.execute("SELECT SUM(amount) FROM entries").fetchone() == (0,)  # the invariant reconciliation checks
assert db.execute("SELECT COUNT(*) FROM transfers").fetchone() == (2,)   # the failed transfer left nothing
```

In production the balance check and the entries must also be protected against concurrent transfers: lock both
account rows (`SELECT ... FOR UPDATE`, ascending id order) before reading the balance, or run the transaction at
`SERIALIZABLE` and retry.

### Design details

* **Amounts:** integers in the smallest unit (paise, cents), plus a currency code; floats lose money to rounding.
* **Immutability:** never update or delete entries; a correction is a new reversing entry, which keeps an audit trail.
* **Idempotency everywhere:** client to API (idempotency key), API to processor (the processor's idempotency key or
  your payment id), and webhook handling (dedup by event id), because every hop can retry.
* **External calls:** never inside a database transaction. Write "pending" and an outbox event, call the processor
  from a worker, and advance the state on the response or webhook. Timeouts leave the outcome **unknown**: query the
  processor before retrying.
* **Reconciliation:** a daily job matches internal records with processor settlement files and flags mismatches;
  plus a continuous invariant check (entries sum to zero, derived balances match cached balances).
* **Security:** never store raw card numbers; tokenize through the processor (PCI DSS scope reduction).

## Interview Questions

### Q: What are the functional and non-functional requirements, and what is out of scope?

Functional: accept a payment from a customer to a merchant through a payment processor, handle authorization, capture,
refunds, and record balances; expose payment status. Non-functional: correctness above all (no money created, lost or
moved twice), exactly-once effects despite retries, durability, auditability, strong consistency for balances,
security and compliance. Out of scope unless asked: fraud scoring, payouts to banks, currency conversion.

*Follow-ups:* which matters more, availability or consistency (consistency: better to fail a payment than to move money
twice).

### Q: What do the estimates say dominates: reads, writes, storage or bandwidth?

Volume is modest compared with social systems: 10 M transactions a day is about 115 per second average and perhaps
1,000 at peak, well within a single strongly consistent relational database with replicas. Each transfer writes a few
small rows, so storage grows by gigabytes a month. The dominant concerns are correctness, contention on hot accounts
(a merchant receiving thousands of payments a second), and latency of external processors, not raw throughput.

*Follow-ups:* how do you handle a hot merchant account (split it into sub-accounts and sum them, or batch credits).

### Q: What are the API and the data model?

`POST /payments` with header `Idempotency-Key` and body `{amount, currency, payer, payee, method_token}` returns `201
{payment_id, status}`; `GET /payments/{id}`; `POST /payments/{id}/refund`; processor webhooks at `POST /webhooks/psp`.
Data: `payments(id, idempotency_key UNIQUE, status, amount, currency, psp_reference)`, `accounts(id, type)`,
`ledger_entries(id, payment_id, account_id, amount)` (append-only), `outbox(id, payload, published)`, and a webhook
`processed_events(event_id UNIQUE)`.

*Follow-ups:* why store a cached balance at all (reads are fast; it is updated in the same transaction as the entries
and checked by reconciliation).

### Q: Walk one request end to end through the high-level design.

The client sends `POST /payments` with an idempotency key. The service inserts the payment as `CREATED` under the
unique key (a retry finds the existing row and returns it) and writes an outbox event in the same transaction. A worker
calls the processor with the payment id as its idempotency key. The processor answers, or later sends a webhook; the
handler deduplicates the event, moves the payment to `AUTHORIZED`/`CAPTURED` and writes the balanced ledger entries in
one transaction. Daily reconciliation compares captured payments with the processor's settlement report.

*Follow-ups:* what if the processor call times out (mark the outcome unknown, query the processor by your payment id,
and only then retry or fail).

### Q: What are the two hardest parts, and how do you handle them?

Exactly-once money movement across retries and failures: idempotency keys with unique constraints at every boundary,
ledger entries and state changes in single transactions, outbox for side effects, and no external calls inside
transactions. Consistency under concurrency and external uncertainty: lock rows in a fixed order or use serializable
transactions with retries; drive payments through an explicit state machine; and reconcile against the processor so
any drift is detected and corrected.

*Follow-ups:* how do you prove it works (crash tests that kill the process mid-load, concurrent retry tests, and an
invariant check after each run).

## Gotchas

* Floats for money.
* Calling the processor inside a database transaction (long locks, and a commit failure after a successful charge).
* Treating a timeout as a failure and retrying blindly: the first charge may have succeeded.
* Updating balances in place without entries leaves no audit trail.

## Where I Used It

[ledger-engine](https://github.com/Surge77/ledger-engine) is this design built and tested. It is a double-entry ledger
on PostgreSQL. Transfers are exactly-once under concurrent retries through an `Idempotency-Key` unique constraint, and
each transfer locks both account rows `FOR UPDATE` in ascending id order. It writes an outbox row per post and runs a
reconciliation job that reports drift. A `kill -9` mid-load left 158 transfers committed, 0 half-posted and 0 drift.
Throughput is about 1,990 transfers per second on disjoint accounts, or about 330 per second on one hot account.

## Related

* [System Design index](../README.md)
* [Reliability: Timeouts, Retries, Circuit Breakers, Rate Limits](../08_Reliability_and_Rate_Limiting.md)
* [DBMS: Isolation Levels and Anomalies](../../DBMS/05_Isolation_Levels.md)

## Sources

Alex Xu, *System Design Interview* (vol. 2), ch. 11 (payment system: double-entry ledger, idempotency, reconciliation,
handling failed payments). Martin Kleppmann, *Designing Data-Intensive Applications*, ch. 7 and 12 (transactions,
end-to-end argument for exactly-once). Stripe documentation, "Idempotent requests". Martin Fowler, "Accounting
Patterns" (account and entry).
