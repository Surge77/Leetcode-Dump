# Queues, the Outbox Pattern and Dead-Letter Queues

**Subject:** System Design · **Status:** Draft · **Asked by:** product

## One-Minute Answer

A message queue or log (Kafka, RabbitMQ, SQS) sits between services so the producer does not wait for the consumer:
it absorbs traffic spikes, lets each side scale and fail independently, and retries failed work. Delivery is
**at-most-once** (may lose), **at-least-once** (may duplicate, the practical default) or effectively-once, which in
practice means at-least-once delivery plus **idempotent consumers** that ignore duplicates. Saving to a database and
publishing an event are two separate systems, so doing both risks the **dual-write problem** (one succeeds, the other
does not). The **transactional outbox** fixes it: write the event into an `outbox` table in the same database
transaction as the change, and let a relay publish outbox rows afterwards. Messages that keep failing go to a
**dead-letter queue** after a few retries, instead of blocking everything behind them.

## Core Idea

```mermaid
flowchart LR
    subgraph TX["One database transaction"]
        W["UPDATE orders"] --- O["INSERT INTO outbox"]
    end
    TX --> Relay["Relay (poller or CDC)"] --> Q["Queue / Kafka topic"]
    Q --> C["Consumer (idempotent)"]
    C -->|fails N times| DLQ["Dead-letter queue"]
    C -->|ok| Done["Processed ids table"]
```

The database commit is the single source of truth: if the order exists, its event will eventually be published.

## Details

### Building Blocks and Their Trade-offs

* **Message queue / log** (Kafka, SQS, RabbitMQ): decouple producers from consumers, absorb spikes, retry failures. At-least-once delivery means consumers must be **idempotent**.

### Outbox, relay and an idempotent consumer, simulated

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE orders (id INTEGER PRIMARY KEY, status TEXT);
CREATE TABLE outbox (id INTEGER PRIMARY KEY, payload TEXT, published INTEGER DEFAULT 0);
CREATE TABLE processed (event_id INTEGER PRIMARY KEY);              -- consumer-side dedup
""")


def place_order(order_id):
    with db:                                                         # one transaction: both rows or neither
        db.execute("INSERT INTO orders VALUES (?, 'PLACED')", (order_id,))
        db.execute("INSERT INTO outbox (payload) VALUES (?)", (f"order {order_id} placed",))


queue, emails_sent = [], []


def relay(crash_before_marking=False):
    rows = db.execute("SELECT id, payload FROM outbox WHERE published = 0 ORDER BY id").fetchall()
    for event_id, payload in rows:
        queue.append((event_id, payload))                            # publish...
        if crash_before_marking:
            return                                                   # ...crash before recording it
        with db:
            db.execute("UPDATE outbox SET published = 1 WHERE id = ?", (event_id,))


def consume():
    while queue:
        event_id, payload = queue.pop(0)
        try:
            with db:
                db.execute("INSERT INTO processed VALUES (?)", (event_id,))   # fails on a duplicate
                emails_sent.append(payload)                          # the side effect, done once per event
        except sqlite3.IntegrityError:
            pass                                                     # already handled: ignore the redelivery


place_order(1)
relay(crash_before_marking=True)          # event 1 is on the queue but still marked unpublished
relay()                                   # after restart the relay publishes it again: at-least-once
assert [e for e, _ in queue] == [1, 1]
consume()
assert emails_sent == ["order 1 placed"]  # the duplicate was absorbed by the processed-ids check

try:                                      # and a failed transaction leaves no orphan event
    with db:
        db.execute("INSERT INTO outbox (payload) VALUES ('order 2 placed')")
        db.execute("INSERT INTO orders VALUES (1, 'DUPLICATE')")     # primary-key violation rolls both back
except sqlite3.IntegrityError:
    pass
assert db.execute("SELECT COUNT(*) FROM outbox").fetchone() == (1,)
```

In a real system the side effect and the dedup record must commit together (same database), or the side effect itself
must be idempotent (an upsert, or an external call with an idempotency key).

### Retries and dead letters

```python
def deliver(handler, message, max_attempts=3):
    for attempt in range(1, max_attempts + 1):
        try:
            return handler(message), attempt
        except Exception:
            continue                       # real code: exponential backoff with jitter between attempts
    return "dead-lettered", max_attempts   # park it, alert, and let the rest of the queue flow


flaky_calls = []


def flaky(msg):
    flaky_calls.append(msg)
    if len(flaky_calls) < 2:
        raise TimeoutError("downstream slow")
    return "sent"


def poison(msg):
    raise ValueError("malformed payload")  # will never succeed, however often it is retried


assert deliver(flaky, "m1") == ("sent", 2)
assert deliver(poison, "m2") == ("dead-lettered", 3)
```

A DLQ needs an owner: alerting on its depth, tooling to inspect messages, and a way to replay them after a fix.

### Choosing a broker

| | Kafka | RabbitMQ | SQS |
|---|---|---|---|
| Model | Partitioned, replicated, append-only log; consumers track offsets | Broker with exchanges and queues; messages deleted on ack | Managed queue |
| Ordering | Per partition | Per queue (with one consumer) | Best effort (FIFO queues: per group) |
| Replay | Yes, re-read from any retained offset | No | No |
| Strengths | Huge throughput, event streaming, multiple independent consumer groups | Flexible routing, per-message acks, priorities | No operations, scales automatically |

## Interview Questions

### Q: Why put a queue between two services?

To decouple them in time and in failure: the producer finishes quickly without waiting for slow work; spikes are
buffered instead of overwhelming the consumer; consumers scale independently and retry failures; and if the consumer is
down, messages wait instead of being lost. Typical uses are sending emails, processing uploads, fanning events out to
several services, and smoothing write bursts.

*Follow-ups:* what does the queue cost (eventual consistency between services, operational complexity, and the need
for idempotent consumers and monitoring of lag).

### Q: At-most-once vs at-least-once vs exactly-once delivery?

At-most-once: acknowledge before processing, so a crash loses the message. At-least-once: acknowledge after
processing, so a crash after processing but before acknowledging causes a redelivery. Exactly-once end to end is not
achievable over an unreliable network in general; systems get "effectively once" with at-least-once delivery plus
idempotent processing (dedup by event id, or idempotent writes), or with transactions spanning the consumption and the
output inside one system, as Kafka transactions do.

*Follow-ups:* how to make a consumer idempotent (store processed event ids with a unique constraint in the same
transaction as the effect, or make the effect an upsert).

### Q: What is the dual-write problem, and how does the transactional outbox solve it?

A service that updates its database and then publishes an event can crash between the two, or the publish can fail,
leaving the database and the rest of the system disagreeing; publishing first has the mirror problem. The outbox pattern
inserts the event into an outbox table in the same local transaction as the business change, so both commit or
neither does. A separate relay polls the outbox (or tails the database log with change data capture such as Debezium)
and publishes, retrying until it succeeds, which gives at-least-once publication.

*Follow-ups:* how do you keep event order (publish in outbox id order per aggregate, and partition the topic by
aggregate id).

### Q: What is a dead-letter queue, and when does a message land there?

A separate queue for messages that could not be processed after a set number of attempts: malformed payloads, bugs, or
a dependency down for longer than the retry window. Moving them aside keeps one bad message from blocking the queue
and from being retried forever; operators inspect, fix and replay them.

*Follow-ups:* should transient and permanent errors be treated the same (no: retry transient errors with backoff;
dead-letter validation errors immediately).

### Q: Kafka vs RabbitMQ vs SQS?

Kafka is a distributed log: messages are retained, ordered per partition, and consumed by offset, so several consumer
groups read independently and can replay history; it suits event streaming at very high throughput. RabbitMQ is a
traditional broker with flexible routing, per-message acknowledgements and priorities, good for task queues. SQS is a
fully managed queue with almost no operations, good when you are on AWS and need simple decoupling.

*Follow-ups:* how does Kafka scale consumers (one consumer per partition within a group; more partitions allow more
parallel consumers).

## Gotchas

* "Exactly-once" in marketing usually means at-least-once plus deduplication; design for duplicates.
* Retrying without backoff turns a slow dependency into an outage.
* Ordering is per partition or queue, not global.
* An outbox table needs cleanup (delete or archive published rows) or it grows forever.

## Where I Used It

* The Dream Monks drug-alert notifications (my internship) use a transactional outbox. A PostgreSQL trigger writes the
  outbox row in the alert's transaction, and claim and replay functions hand rows to a worker that delivers through
  Novu. Outage, retry and replay drills showed no duplicates, across 168 tests.
* [AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) consumes GitHub webhook events from Kafka, retries
  with backoff, and sends repeated failures to a dead-letter topic.
* [ledger-engine](https://github.com/Surge77/ledger-engine) writes an outbox row in the same transaction as each
  posted transfer.

## Related

* [System Design index](README.md)
* Previous: [CAP, Consistency Models and Consensus](06_CAP_Consistency_Consensus.md)
* Next: [Reliability: Timeouts, Retries, Circuit Breakers, Rate Limits](08_Reliability_and_Rate_Limiting.md)
* [Case Study: Notification System](case_studies/Notifications.md)

## Sources

Kleppmann, *Designing Data-Intensive Applications*, ch. 11 (stream processing: message brokers, logs, change data
capture, exactly-once and idempotence). Chris Richardson, *Microservices Patterns*, ch. 3 (transactional outbox,
transaction log tailing, idempotent consumers). Apache Kafka documentation, "Message Delivery Semantics". AWS
documentation, "Amazon SQS dead-letter queues".
