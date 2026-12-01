# Approach and Back-of-the-Envelope Estimation

**Subject:** System Design · **Status:** Draft · **Asked by:** both

## One-Minute Answer

A system design interview grades how you reason, so use the same structure every time: **clarify requirements**
(functional features and non-functional needs: scale, latency, availability vs consistency), **estimate** load and
storage, define the **API**, the **data model**, draw the **high-level design** and walk one request through it, then
**deep-dive** into the hardest one or two parts and finish with **bottlenecks and trade-offs**. Estimation is rough
arithmetic to find what dominates: 1 day ≈ 10^5 seconds, so 1 million requests a day is about 12 per second; peak is
2-3x average; storage = items per day x size x retention. Say every assumption aloud and round aggressively.

## Core Idea

```mermaid
flowchart LR
    R["Requirements (5 min)"] --> E["Estimates (5)"] --> A["API (5)"] --> D["Data model (5)"]
    D --> H["High-level design (10)"] --> X["Deep dives (10)"] --> W["Wrap-up (5)"]
```

Interviewers interrupt; the structure is what lets you get back on track.

## Details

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

### A worked estimate: a photo-sharing app with 10 M daily users

```python
DAY = 86_400
daily_users = 10_000_000
uploads_per_user, views_per_user = 0.5, 30
photo_bytes, metadata_bytes = 500_000, 1_000            # 500 KB compressed photo, 1 KB row

upload_qps = daily_users * uploads_per_user / DAY
view_qps = daily_users * views_per_user / DAY
assert round(upload_qps) == 58 and round(view_qps) == 3_472
assert round(view_qps * 3) == 10_417                       # plan for peak at about 3x average

storage_per_day = daily_users * uploads_per_user * (photo_bytes + metadata_bytes)
five_years = storage_per_day * 365 * 5
assert round(storage_per_day / 1e12, 1) == 2.5             # ~2.5 TB of new photos a day
assert round(five_years / 1e15, 1) == 4.6                  # ~4.6 PB over five years: object storage, not a DB

egress_per_second = view_qps * photo_bytes
assert round(egress_per_second * 8 / 1e9, 1) == 13.9       # ~14 Gbit/s average: a CDN is mandatory
```

Conclusions you would state: reads outnumber writes 60:1, so cache and CDN dominate; photos go to object storage with
metadata in a database; bandwidth, not CPU, is the cost to optimize.

### Clarifying questions worth asking

* Who are the users, how many, and where? Read-heavy or write-heavy?
* Which features are in scope for this interview? Which are explicitly out?
* Latency targets (p99), availability target, durability needs.
* Consistency: is it acceptable for a user to see stale data for a few seconds?
* Growth: design for current scale, mention what changes at 10x.

### Signals interviewers look for

* Requirements written down before boxes are drawn.
* A trade-off stated for every component ("cache-aside, so writes must invalidate").
* Numbers used to justify choices, not decoration.
* Awareness of failure: what happens when a node, a region or a dependency fails.
* Simplicity first; scale out only where the estimate says it is needed.

## Interview Questions

### Q: Walk through your 45-minute structure.

Five minutes on requirements, saying back the core features and the scale and consistency needs, and naming what is
out of scope; five on estimates; five on the API; five on the data model and storage choice; ten on a high-level
design walked end to end with one request; ten on deep dives into the hardest parts such as hot keys or fan-out; five
on bottlenecks, failure handling and what changes at 10x scale.

*Follow-ups:* what if the interviewer jumps straight to a deep dive (follow them, but state the requirements you are
assuming first).

### Q: Estimate QPS and five-year storage for a service with 10 M daily users.

State the assumptions: each user uploads 0.5 photos and views 30 a day; a photo is 500 KB. Uploads: 5 M a day ≈ 58 per
second; views: 300 M a day ≈ 3,500 per second, about 10,000 at peak. Storage: 5 M x 500 KB = 2.5 TB a day, about 4.6
PB over five years. Egress: 3,500 x 500 KB ≈ 14 Gbit/s average. So the design is read-heavy, needs object storage and
a CDN, and the database only holds metadata.

*Follow-ups:* add replication (multiply storage by the replication factor, often 3).

### Q: Which latency numbers should you know by heart?

Roughly: L1 cache about 1 ns, main memory about 100 ns, SSD random read about 100 µs, a round trip within a data
centre about 0.5 ms, a disk seek about 10 ms, a round trip across a continent 50-150 ms. Each step is about two to
three orders of magnitude, which is why caching in memory, keeping data close and avoiding cross-region round trips
dominate design decisions.

*Follow-ups:* how long to read 1 GB sequentially from memory vs SSD (well under a second from memory, about a second
from a fast SSD).

### Q: What does 99.9% vs 99.99% availability mean in downtime?

99.9% allows about 8.8 hours of downtime a year (43 minutes a month); 99.99% allows about 53 minutes a year (4.3 minutes
a month). Components in series multiply: two 99.9% services that both must work give about 99.8%. Redundant components
in parallel raise availability.

*Follow-ups:* what is an error budget (the allowed downtime; spending it on risky releases is fine until it runs out).

## Gotchas

* Jumping to a diagram before requirements.
* Precise arithmetic is not the goal; a factor of two either way is fine if stated.
* Forgetting peak load and replication in estimates.
* Designing for Google scale when the requirements say 1,000 users.

## Where I Used It

Not used in a project yet as an interview exercise. Uptick, my uptime monitor, made the availability arithmetic
concrete. It computes each service's SLA from incident durations, and it keeps its status page in a separate failure
domain from the probes.

## Related

* [System Design index](README.md)
* Next: [Scaling and Load Balancing](02_Scaling_and_Load_Balancing.md)
* [Case studies](README.md) apply this structure end to end.

## Sources

Alex Xu, *System Design Interview: An Insider's Guide* (vol. 1), ch. 2 (back-of-the-envelope estimation) and ch. 3 (a
framework for system design interviews). Kleppmann, *Designing Data-Intensive Applications*, ch. 1 (reliability,
scalability, maintainability; describing load and performance). Jeff Dean, "Numbers Everyone Should Know".
