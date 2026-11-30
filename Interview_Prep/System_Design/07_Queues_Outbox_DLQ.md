# Queues, the Outbox Pattern and Dead-Letter Queues

**Subject:** System Design · **Status:** Stub · **Asked by:** product

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Building Blocks and Their Trade-offs

* **Message queue / log** (Kafka, SQS, RabbitMQ): decouple producers from consumers, absorb spikes, retry failures. At-least-once delivery means consumers must be **idempotent**.

## Interview Questions

### Q: Why put a queue between two services?

Not answered yet.

### Q: At-most-once vs at-least-once vs exactly-once delivery?

Not answered yet.

### Q: What is the dual-write problem, and how does the transactional outbox solve it?

Not answered yet.

### Q: What is a dead-letter queue, and when does a message land there?

Not answered yet.

### Q: Kafka vs RabbitMQ vs SQS?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Candidates: Dream Monks drug-alert outbox (PostgreSQL trigger, claim and replay, delivered through Novu) and [AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) (Kafka consumer with retry, backoff and a dead-letter topic).

## Related

* [System Design index](README.md)
* Previous: [CAP, Consistency Models and Consensus](06_CAP_Consistency_Consensus.md)
* Next: [Reliability: Timeouts, Retries, Circuit Breakers, Rate Limits](08_Reliability_and_Rate_Limiting.md)

## Sources

Martin Kleppmann, *Designing Data-Intensive Applications*, ch. 11; Alex Xu, *System Design Interview* (vols. 1 and 2).
