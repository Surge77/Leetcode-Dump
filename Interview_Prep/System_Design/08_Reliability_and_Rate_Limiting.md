# Reliability: Timeouts, Retries, Circuit Breakers, Rate Limits

**Subject:** System Design · **Status:** Stub · **Asked by:** product

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Building Blocks and Their Trade-offs

* **Rate limiter**: token bucket (allows bursts) or sliding window, usually in Redis at the gateway.

### Concepts Interviewers Probe

* **Idempotency keys** make retries of `POST /payments` safe: the server stores the key and returns the first result for duplicates.
* **Back-pressure and timeouts**: every remote call needs a timeout, bounded retries with exponential backoff + jitter, and a circuit breaker so a slow dependency doesn't take you down.

## Interview Questions

### Q: Why must every remote call have a timeout?

Not answered yet.

### Q: Exponential backoff with jitter: why the jitter?

Not answered yet.

### Q: How does a circuit breaker work (closed, open, half-open)?

Not answered yet.

### Q: How do idempotency keys make retries safe?

Not answered yet.

### Q: Token bucket vs sliding window rate limiting?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Candidate: [DevTrends](https://github.com/Surge77/DevTrends) (7-endpoint LLM fallback across 3 vendors with circuit breakers and key rotation).

## Related

* [System Design index](README.md)
* Previous: [Queues, the Outbox Pattern and Dead-Letter Queues](07_Queues_Outbox_DLQ.md)
* Next: [Blob Storage, CDNs and Search](09_Storage_CDN_Search.md)

## Sources

Martin Kleppmann, *Designing Data-Intensive Applications*, ch. 8; Alex Xu, *System Design Interview* (vols. 1 and 2).
