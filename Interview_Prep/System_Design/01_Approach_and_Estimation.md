# Approach and Back-of-the-Envelope Estimation

**Subject:** System Design · **Status:** Stub · **Asked by:** both

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### The 45-Minute Structure

1. **Requirements (5 min).** Functional: the 3–4 core features, said back. Non-functional: scale (users, QPS), latency, availability vs consistency, durability. Write down what is **out of scope**.
2. **Estimates (5 min).** QPS (average and peak ≈ 2–3×), storage per day/year, bandwidth, read:write ratio. Round hard; the point is to find what dominates.
3. **API (5 min).** 3–5 endpoints with inputs and outputs, e.g. `POST /urls {long} → {short}`, `GET /{code} → 301`.
4. **Data model (5 min).** Entities, keys, access patterns → SQL or NoSQL, and the partition key.
5. **High-level design (10 min).** Client → load balancer → stateless services → cache → database, plus queues and object storage where needed. Walk one request end to end.
6. **Deep dives (10 min).** The 1–2 hardest parts: hot keys, fan-out, consistency, ID generation, failure handling.
7. **Wrap-up (5 min).** Bottlenecks, single points of failure, monitoring, what you'd do at 10× the scale.

### Numbers to Estimate With

| | |
|---|---|
| 1 day | ≈ 86,400 s ≈ 10⁵ s, so 1 M requests/day ≈ 12 QPS |
| Memory read / SSD read / same-DC round trip / cross-continent | ~100 ns / ~100 µs / ~0.5 ms / ~150 ms |
| One server | ~10k simple QPS for a cache, ~1k for a web app, a few k writes/s for a relational database |
| Char / int / UUID / tweet-sized row | 1 B / 4–8 B / 16 B / ~300 B |
| Availability | 99.9% ≈ 8.8 h down a year; 99.99% ≈ 53 min |

## Interview Questions

### Q: Walk through your 45-minute structure.

Not answered yet.

### Q: Estimate QPS and five-year storage for a service with 10 M daily users.

Not answered yet.

### Q: Which latency numbers should you know by heart?

Not answered yet.

### Q: What does 99.9% vs 99.99% availability mean in downtime?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [System Design index](README.md)
* Next: [Scaling and Load Balancing](02_Scaling_and_Load_Balancing.md)

## Sources

Martin Kleppmann, *Designing Data-Intensive Applications*, ch. 1; Alex Xu, *System Design Interview* (vols. 1 and 2).
