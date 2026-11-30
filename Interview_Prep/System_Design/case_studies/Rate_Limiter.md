# Case Study: Rate Limiter

**Subject:** System Design · **Status:** Stub · **Asked by:** product

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Worked Sketch 3: Rate Limiter

* **Where**: at the API gateway, keyed by user ID or API key (by IP for anonymous users).
* **Algorithm**: token bucket per key, with `capacity` and a `refill_rate`. Store `(tokens, last_refill)` in Redis and make the read, decision and write one atomic step with a Lua script (or `WATCH` plus `MULTI`/`EXEC` with a retry; `MULTI` alone does not protect the read). Sliding-window counters enforce a limit over a rolling window but can still admit the whole limit at once; to smooth traffic into a backend, use a leaky bucket that queues requests and drains them at a fixed rate.
* **Response**: `429` with `Retry-After` and `X-RateLimit-Remaining` headers.
* **Failure**: if Redis is down, fail open (availability) or closed (protection), and say which you chose and why.
* **Distributed accuracy**: a local in-memory bucket per node, synced periodically, trades exactness for latency.

## Interview Questions

### Q: What are the functional and non-functional requirements, and what is out of scope?

Not answered yet.

### Q: What do the estimates say dominates: reads, writes, storage or bandwidth?

Not answered yet.

### Q: What are the API and the data model?

Not answered yet.

### Q: Walk one request end to end through the high-level design.

Not answered yet.

### Q: What are the two hardest parts, and how do you handle them?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [System Design index](../README.md)

## Sources

Martin Kleppmann, *Designing Data-Intensive Applications*, ch. 1-12; Alex Xu, *System Design Interview* (vols. 1 and 2).
