# Case Study: Rate Limiter

**Subject:** System Design · **Status:** Draft · **Asked by:** product

## One-Minute Answer

A distributed rate limiter sits at the API gateway (or as middleware) and decides per request whether a client is
within its quota, keyed by API key or user id (by IP for anonymous traffic). Use a **token bucket** when short bursts
are fine, or a **sliding window counter** for a smoother limit; keep the per-key state in **Redis** and update it
atomically with a **Lua script**, so every gateway instance sees the same counts. Rejected requests get `429 Too Many
Requests` with `Retry-After`. Decide upfront whether to **fail open** (allow traffic if Redis is down: availability)
or **fail closed** (block: protection). Rules (limits per plan and endpoint) live in configuration loaded into memory.

## Core Idea

```mermaid
flowchart LR
    C["Client"] --> GW["API gateway + limiter middleware"]
    GW -->|"EVAL lua(key, now)"| R[("Redis cluster: counters by key")]
    GW -->|allowed| API["Backend services"]
    GW -->|"429 + Retry-After"| C
    Rules["Rules config (per plan, per endpoint)"] -. cached .-> GW
```

## Details

### Worked Sketch 3: Rate Limiter

* **Where**: at the API gateway, keyed by user ID or API key (by IP for anonymous users).
* **Algorithm**: token bucket per key, with `capacity` and a `refill_rate`. Store `(tokens, last_refill)` in Redis and make the read, decision and write one atomic step with a Lua script (or `WATCH` plus `MULTI`/`EXEC` with a retry; `MULTI` alone does not protect the read). Sliding-window counters enforce a limit over a rolling window but can still admit the whole limit at once; to smooth traffic into a backend, use a leaky bucket that queues requests and drains them at a fixed rate.
* **Response**: `429` with `Retry-After` and `X-RateLimit-Remaining` headers.
* **Failure**: if Redis is down, fail open (availability) or closed (protection), and say which you chose and why.
* **Distributed accuracy**: a local in-memory bucket per node, synced periodically, trades exactness for latency.

### Sliding window counter, checked

```python
class SlidingWindowCounter:
    """Approximate rolling limit: weight last window's count by how much of it still overlaps the rolling window."""

    def __init__(self, limit, window):
        self.limit, self.window, self.counts = limit, window, {}

    def allow(self, key, now):
        current = int(now // self.window)
        prev_count = self.counts.get((key, current - 1), 0)
        cur_count = self.counts.get((key, current), 0)
        overlap = 1 - (now % self.window) / self.window              # share of the previous window still in view
        if prev_count * overlap + cur_count >= self.limit:
            return False
        self.counts[(key, current)] = cur_count + 1
        return True


limiter = SlidingWindowCounter(limit=10, window=60)
assert sum(limiter.allow("k", now=50) for _ in range(12)) == 10      # first minute: 10 allowed, 2 rejected
assert sum(limiter.allow("k", now=65) for _ in range(6)) == 1       # 5 s into minute 2: 10 * 0.92 = 9.2 still counts
assert sum(limiter.allow("k", now=110) for _ in range(5)) == 5       # 50 s in: 10 * 0.17 = 1.7 + 1, room for more
```

A fixed window would have allowed 10 requests at 0:59 and 10 more at 1:00: 20 in two seconds. The sliding counter
blocks that burst with only two counters per key.

### Distributed concerns

* **Atomicity:** read-check-increment as separate commands races between gateway instances; a Lua script runs
  atomically inside Redis.
* **Latency:** one Redis round trip (about 1 ms) per request; for extreme scale, keep a local bucket per instance and
  sync periodically, accepting slight over-admission.
* **Hot keys:** a single huge customer's key lands on one Redis shard; split the key or rate-limit locally first.
* **Multiple limits:** per second and per day, per user and per endpoint; check all, reject on the first exceeded.
* **Headers:** `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `Retry-After` help clients back off politely.

## Interview Questions

### Q: What are the functional and non-functional requirements, and what is out of scope?

Functional: limit requests per client by configurable rules (per API key, user, IP; per endpoint; per time window),
reject excess requests with a clear response, and support different limits per plan. Non-functional: adds very little
latency (around 1 ms), works across many gateway instances, stays accurate under concurrency, and is highly available.
Out of scope unless asked: billing for usage, DDoS protection at the network layer.

*Follow-ups:* should the limiter be in each service or at the gateway (the gateway, so limits are enforced once and
consistently).

### Q: What do the estimates say dominates: reads, writes, storage or bandwidth?

Every request does one read-and-increment, so the limiter must handle the full API request rate: at 100,000 requests a
second, Redis needs to absorb 100,000 atomic operations a second, which a small Redis cluster can. Storage is tiny: a
few counters per active key, with TTLs. Latency is the critical resource, not storage.

*Follow-ups:* memory for 10 M active keys (a couple of small values each, on the order of a gigabyte).

### Q: What are the API and the data model?

Internally: `allow(key, cost=1) → {allowed, remaining, retry_after}`. Externally: unchanged API endpoints that may return
`429` with `Retry-After` and rate-limit headers. Data: rules `(plan, endpoint) → (limit, window)` loaded from
configuration; in Redis, per key either `(tokens, last_refill)` for a token bucket or two counters for a sliding window,
each with an expiry slightly longer than the window.

*Follow-ups:* how do you change limits without a deploy (rules in a config service, cached with a short TTL).

### Q: Walk one request end to end through the high-level design.

The request reaches the gateway, which authenticates it and derives the key (API key plus endpoint). The middleware runs
the Lua script in Redis with the key and the current time; the script refills or weighs the counters, decides, updates
state atomically and returns the decision and remaining quota. Allowed requests continue to the backend with rate-limit
headers on the response; rejected ones get `429` and `Retry-After` immediately.

*Follow-ups:* what if Redis is slow (a strict timeout on the limiter call, then fail open or closed per policy).

### Q: What are the two hardest parts, and how do you handle them?

Accuracy across many gateway instances: centralize state in Redis and make the check-and-update atomic with Lua, so
concurrent requests cannot both take the last token. Availability and latency of the limiter itself: keep it to one
round trip, time it out aggressively, choose fail-open or fail-closed deliberately, and add local pre-limiting for
abusive keys so they never reach Redis.

*Follow-ups:* rate limiting across regions (per-region limits that sum to the global quota, or asynchronous
synchronization accepting brief overshoot).

## Gotchas

* Fixed windows allow double bursts at window edges.
* Non-atomic read-then-write lets concurrent requests exceed the limit.
* IP-based limits punish everyone behind a shared NAT.
* Forgetting expiries on limiter keys leaks Redis memory.

## Where I Used It

Not used in a project yet as a standalone service.

## Related

* [System Design index](../README.md)
* [Reliability: Timeouts, Retries, Circuit Breakers, Rate Limits](../08_Reliability_and_Rate_Limiting.md)

## Sources

Alex Xu, *System Design Interview* (vol. 1), ch. 4 (design a rate limiter). Cloudflare blog, "How we built rate limiting
capable of scaling to millions of domains" (sliding window counters). Redis documentation, "Scripting with Lua" and
rate-limiting patterns. RFC 6585, section 4 (429 Too Many Requests).
