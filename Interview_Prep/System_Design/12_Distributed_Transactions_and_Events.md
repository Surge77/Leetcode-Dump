# Distributed Transactions, Sagas and Event Sourcing

**Subject:** System Design · **Status:** Draft · **Asked by:** product

## One-Minute Answer

When one business operation spans several services, each with its own database, a single ACID transaction is no longer
available. **Two-phase commit (2PC)** coordinates participants (prepare, then commit or abort) to get atomicity, but it
holds locks across the network and **blocks** if the coordinator fails after prepare, so it is rarely used between
microservices. The common alternative is a **saga**: a sequence of local transactions, each publishing an event or
reply, where a failure triggers **compensating transactions** that semantically undo the completed steps (refund the
payment, release the stock). Sagas are **orchestrated** (a central coordinator tells each service what to do) or
**choreographed** (services react to each other's events). They give eventual consistency and need idempotent steps.
**Event sourcing** stores every change as an immutable event and rebuilds state by replaying them; **CQRS** separates the
write model from read models built for queries, often fed by those events.

## Core Idea

```mermaid
sequenceDiagram
    participant O as Order saga (orchestrator)
    participant Inv as Inventory
    participant Pay as Payment
    participant Ship as Shipping
    O->>Inv: reserve stock
    Inv-->>O: reserved
    O->>Pay: charge card
    Pay-->>O: charged
    O->>Ship: create shipment
    Ship-->>O: FAILED (no courier)
    O->>Pay: refund (compensation)
    O->>Inv: release stock (compensation)
    Note over O: order -> CANCELLED, each step idempotent
```

## Details

### A saga with compensations, and an event-sourced account, checked

```python
def run_saga(steps, log):
    """steps: [(name, action, compensation)]. On failure, compensate completed steps in reverse order."""
    done = []
    for name, action, compensate in steps:
        try:
            action()
            log.append(f"{name}: ok")
            done.append((name, compensate))
        except Exception as err:
            log.append(f"{name}: failed ({err})")
            for prev, undo in reversed(done):
                undo()
                log.append(f"{prev}: compensated")
            return "CANCELLED"
    return "COMPLETED"


state = {"stock": 5, "charged": 0}


def reserve(): state["stock"] -= 1
def release(): state["stock"] += 1
def charge(): state["charged"] += 499
def refund(): state["charged"] -= 499
def ship_fails(): raise RuntimeError("no courier")
def ship_ok(): pass


log = []
assert run_saga([("inventory", reserve, release), ("payment", charge, refund), ("shipping", ship_fails, lambda: None)], log) == "CANCELLED"
assert state == {"stock": 5, "charged": 0}                    # every completed step was undone
assert log == ["inventory: ok", "payment: ok", "shipping: failed (no courier)", "payment: compensated", "inventory: compensated"]
assert run_saga([("inventory", reserve, release), ("payment", charge, refund), ("shipping", ship_ok, lambda: None)], []) == "COMPLETED"
assert state == {"stock": 4, "charged": 499}

# Event sourcing: the event log is the source of truth; state is a fold over it.
events = [("opened", 0), ("deposited", 1_000), ("withdrew", 300), ("deposited", 50)]


def balance_at(events, upto=None):
    total = 0
    for kind, amount in events[:upto]:
        total += amount if kind == "deposited" else -amount if kind == "withdrew" else 0
    return total


assert balance_at(events) == 750
assert balance_at(events, upto=3) == 700                      # time travel: state as of any earlier point
read_model = {"transactions": sum(k != "opened" for k, _ in events), "balance": balance_at(events)}   # a CQRS projection
assert read_model == {"transactions": 3, "balance": 750}
```

### 2PC vs sagas

| | Two-phase commit | Saga |
|---|---|---|
| Consistency | Atomic (all or nothing) | Eventual; intermediate states are visible |
| Isolation | Locks held until commit | None across steps: other requests can see partial progress |
| Failure of the coordinator | Participants may block holding locks | Saga state is persisted and resumed |
| Coupling and availability | All participants must be up | Steps proceed independently, asynchronously |
| Undo | Rollback | Compensating actions (a refund is not "un-charging") |
| Use | Inside one database cluster, XA between a few resources | Business workflows across microservices |

### Orchestration vs choreography

* **Orchestration:** a saga orchestrator (a service or a workflow engine such as Temporal or Hatchet) sends commands and
  tracks state. The flow is explicit and easy to monitor; the orchestrator must not accumulate business logic of every
  service.
* **Choreography:** each service listens for events and emits its own ("OrderCreated" → inventory reserves → emits
  "StockReserved" → payment charges...). There is no central coordinator, but the flow is implicit and hard to follow as
  it grows.
* Either way: publish events reliably with the [transactional outbox](07_Queues_Outbox_DLQ.md), make every step and
  compensation **idempotent**, and design compensations that are always possible (or add a manual-intervention state).

### Event sourcing and CQRS

* **Event sourcing:** append events (`MoneyDeposited`, `MoneyWithdrawn`) instead of updating rows; current state is
  rebuilt by replay, accelerated with snapshots. You get a full audit trail, time travel and easy new projections; you pay
  with event schema evolution, replay cost and eventual consistency of read models.
* **CQRS:** commands go to a write model that enforces rules; queries are served by read models (denormalized tables,
  search indexes, caches) updated from events. Each side scales and is shaped independently.
* Use them where auditability and complex reads justify the complexity (ledgers, orders, collaboration history), not for
  simple CRUD.

## Interview Questions

### Q: How do you keep data consistent across microservices?

Avoid needing distributed transactions where possible (keep data that must change atomically in one service). Otherwise
use a saga: a sequence of local transactions coordinated by events or an orchestrator, each with a compensating action,
with events published through an outbox so none are lost, idempotent handlers so redeliveries are harmless, and explicit
states (PENDING, CONFIRMED, CANCELED) visible to users. Accept eventual consistency and design the UX for it.

*Follow-ups:* what about reads that join data from several services (API composition at the gateway, or a read model
built from events: CQRS).

### Q: Why is two-phase commit avoided between microservices?

Participants hold locks from prepare until the coordinator's decision, so a slow or failed coordinator blocks them, and
every participant must be available for any transaction to commit, which couples services' availability and latency. Many
message brokers and NoSQL stores do not support it either. Sagas trade atomic isolation for availability and loose
coupling.

*Follow-ups:* where is 2PC still used (inside distributed databases such as Spanner or CockroachDB, combined with
consensus so the coordinator itself is replicated).

### Q: Orchestration vs choreography?

Orchestration centralizes the workflow in one coordinator that sends commands and handles replies and compensations: easy
to understand, test and monitor, at the risk of a smart central service. Choreography lets services react to each other's
events with no coordinator: loosely coupled and simple for short flows, but the overall process becomes hard to see,
debug and change as steps multiply. Many teams orchestrate complex, long-running workflows and choreograph simple
reactions.

*Follow-ups:* what tooling helps (workflow engines with durable state and retries: Temporal, AWS Step Functions, Hatchet).

### Q: What is event sourcing, and when would you use it?

Persisting every state change as an immutable, ordered event and deriving current state by replaying them. It gives an
exact audit log, the ability to rebuild or add projections, and debugging by replay. It costs complexity: event
versioning, snapshotting for long streams, eventual consistency of read models, and harder ad-hoc queries. Use it for
domains where history is the product (accounting, payments, order lifecycles, collaborative edits).

*Follow-ups:* how does it relate to a database's write-ahead log (the same idea at the application level: the log is
the truth and tables are derived views).

## Gotchas

* Compensation is not rollback: other systems may have observed the intermediate state (an email was sent).
* Non-idempotent saga steps plus at-least-once delivery produce double charges.
* Event schemas are a public contract; changing them needs versioning and upcasting.
* CQRS read models lag the write side; read-your-writes needs explicit handling.

## Where I Used It

* My Dream Monks medicine ETL runs as a 6-step workflow on Hatchet, a durable workflow engine (orchestration), with
  idempotent upserts and failure reports. The drug-alert notifications use a transactional outbox.
* [ledger-engine](https://github.com/Surge77/ledger-engine) is a double-entry ledger whose append-only entries are the
  event-sourcing idea applied to money. Its outbox publishes changes, and a reconciliation job checks the invariant.
* Atelier stores document versions as a snapshot plus operations.

## Related

* [System Design index](README.md)
* Previous: [Microservices and API Design](11_Microservices_and_APIs.md)
* Next: [Bloom Filters](13_Bloom_Filters.md)
* [Queues, the Outbox Pattern and Dead-Letter Queues](07_Queues_Outbox_DLQ.md)
* [DBMS: Transactions and Serializability](../DBMS/04_Transactions_and_Serializability.md)

## Sources

Garcia-Molina and Salem, "Sagas" (SIGMOD 1987). Chris Richardson, *Microservices Patterns* (2018), ch. 4 (managing
transactions with sagas) and ch. 6-7 (event sourcing, CQRS). Kleppmann, *Designing Data-Intensive Applications*, ch. 9
(atomic commit and 2PC) and ch. 11 (event sourcing). Martin Fowler, "Event Sourcing" and "CQRS".
