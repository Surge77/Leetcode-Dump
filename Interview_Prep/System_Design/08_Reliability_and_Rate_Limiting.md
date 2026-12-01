# Reliability: Timeouts, Retries, Circuit Breakers, Rate Limits

**Subject:** System Design · **Status:** Draft · **Asked by:** product

## One-Minute Answer

In a distributed system every remote call can be slow or fail, so design for it. Every call gets a **timeout**, or one
slow dependency ties up all your threads. Failed calls are **retried** only when safe (idempotent, or carrying an
**idempotency key**), a bounded number of times, with **exponential backoff and jitter** so clients do not retry in
lockstep. A **circuit breaker** stops calling a dependency that keeps failing (open), fails fast instead, and
periodically lets a trial request through (half-open) to detect recovery. **Rate limiting** protects a service from
overload and abuse: a **token bucket** allows short bursts up to its capacity while enforcing an average rate; sliding
windows count requests over a rolling interval. **Bulkheads** isolate resources per dependency so one failure cannot
sink everything.

## Core Idea

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Open : failures reach the threshold
    Open --> HalfOpen : cool-down elapsed
    HalfOpen --> Closed : trial request succeeds
    HalfOpen --> Open : trial request fails
```

Closed: calls pass through and failures are counted. Open: calls fail immediately without touching the dependency.
Half-open: one probe decides whether to close again.

## Details

### Building Blocks and Their Trade-offs

* **Rate limiter**: token bucket (allows bursts) or sliding window, usually in Redis at the gateway.

### Concepts Interviewers Probe

* **Idempotency keys** make retries of `POST /payments` safe: the server stores the key and returns the first result for duplicates.
* **Back-pressure and timeouts**: every remote call needs a timeout, bounded retries with exponential backoff + jitter, and a circuit breaker so a slow dependency doesn't take you down.

### Token bucket and circuit breaker, with a fake clock

```python
import random


class TokenBucket:
    def __init__(self, capacity, refill_per_sec, now=0.0):
        self.capacity, self.rate = capacity, refill_per_sec
        self.tokens, self.last = float(capacity), now

    def allow(self, now):
        self.tokens = min(self.capacity, self.tokens + (now - self.last) * self.rate)   # lazy refill
        self.last = now
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False                                       # caller answers 429 with Retry-After


bucket = TokenBucket(capacity=5, refill_per_sec=1)
burst = [bucket.allow(now=0.0) for _ in range(7)]
assert burst == [True] * 5 + [False] * 2                   # a burst of 5 is allowed, then throttled
assert bucket.allow(now=1.0) and not bucket.allow(now=1.0)  # one new token per second


class CircuitBreaker:
    def __init__(self, threshold=3, cooldown=10.0):
        self.threshold, self.cooldown = threshold, cooldown
        self.failures, self.state, self.opened_at = 0, "closed", 0.0

    def call(self, fn, now):
        if self.state == "open":
            if now - self.opened_at < self.cooldown:
                return "fail fast"                         # do not even try the dependency
            self.state = "half-open"
        try:
            result = fn()
        except Exception:
            self.failures += 1
            if self.state == "half-open" or self.failures >= self.threshold:
                self.state, self.opened_at = "open", now
            return "error"
        self.failures, self.state = 0, "closed"
        return result


def down():
    raise TimeoutError


breaker = CircuitBreaker()
assert [breaker.call(down, now=t) for t in (0, 1, 2)] == ["error"] * 3 and breaker.state == "open"
assert breaker.call(down, now=5) == "fail fast"            # inside the cool-down: no call made
assert breaker.call(lambda: "ok", now=13) == "ok" and breaker.state == "closed"   # half-open probe succeeded


def backoff_delays(attempts, base=0.1, cap=10.0, rng=random.Random(7)):
    return [rng.uniform(0, min(cap, base * 2 ** i)) for i in range(attempts)]     # "full jitter"


delays = backoff_delays(6)
assert all(0 <= d <= min(10.0, 0.1 * 2 ** i) for i, d in enumerate(delays))   # bounded, growing ceiling
```

### Timeouts and retries done right

* Set timeouts from measured latency (a little above p99), and make the caller's timeout longer than the callee's
  total retry time, or retries are wasted.
* Retry only **transient** failures (timeouts, 503, connection resets), never 4xx validation errors.
* Use a **retry budget** (for example, retries may add at most 10% extra load) so retries cannot multiply an outage:
  three layers each retrying three times turn one request into 27.
* **Idempotency keys** make `POST` retries safe: the server stores the key with the first result in a unique column and
  returns that result for repeats.
* **Hedged requests:** for latency-critical reads, send a second request if the first is slower than p95 and take
  whichever returns first.

### Rate-limiting algorithms

| Algorithm | Allows bursts? | Memory per key | Notes |
|---|---|---|---|
| Token bucket | Yes, up to capacity | Two numbers | The common default (API gateways, Stripe) |
| Leaky bucket | No: drains at a fixed rate | A queue | Smooths traffic into a backend |
| Fixed window counter | Yes, up to 2x at window edges | One counter | Simple, but bursty at boundaries |
| Sliding window log | No edge burst | Every timestamp | Exact, memory-heavy |
| Sliding window counter | Small | Two counters | Weighted blend of current and previous windows; a good approximation |

Store state in Redis and update it atomically (a Lua script), key by user or API key, and return `429 Too Many
Requests` with `Retry-After`.

## Interview Questions

### Q: Why must every remote call have a timeout?

Without one, a call to a hung dependency waits forever, holding a thread, a connection and memory. Under load, every
worker ends up stuck waiting, and the slow dependency takes down its callers, then their callers: a cascading failure.
A timeout bounds the damage and lets the caller fail fast, fall back or retry.

*Follow-ups:* connect timeout vs read timeout (how long to establish the connection vs how long to wait for data).

### Q: Exponential backoff with jitter: why the jitter?

Exponential backoff spaces retries out (100 ms, 200 ms, 400 ms...) so a struggling service gets room to recover. Without
jitter, every client that failed at the same moment retries at the same moments too, producing synchronized waves that
knock the service down again. Randomizing each delay (for example uniformly between 0 and the exponential ceiling)
spreads retries out.

*Follow-ups:* what is a thundering herd (many clients waking or retrying at once; jitter and request coalescing
prevent it).

### Q: How does a circuit breaker work (closed, open, half-open)?

Closed: requests pass and failures are counted; when failures cross a threshold the breaker opens. Open: requests fail
immediately without calling the dependency, protecting both sides and freeing resources; after a cool-down it goes
half-open. Half-open: a limited number of trial requests are let through; success closes the breaker, failure opens it
again.

*Follow-ups:* what does the caller do while open (serve a cached or default response, degrade the feature, or try
another provider).

### Q: How do idempotency keys make retries safe?

The client generates a unique key per logical operation and sends it with every attempt. The server records the key and
the operation's result in the same transaction as the operation, under a unique constraint. A retry with the same key
finds the record and returns the stored result instead of performing the operation again, so a timeout followed by a
retry cannot charge a card twice.

*Follow-ups:* how long to keep keys (at least as long as clients may retry; hours to days).

### Q: Token bucket vs sliding window rate limiting?

A token bucket refills tokens at a steady rate up to a capacity, and each request spends one: it permits bursts up to
the capacity while enforcing the average rate, using two numbers per key. A sliding window counts requests in the last
interval: a sliding log is exact but stores every timestamp; a sliding counter approximates by weighting the previous
fixed window. Use a token bucket when short bursts are acceptable, a sliding window when the limit must hold over any
interval.

*Follow-ups:* fail open or fail closed when Redis is down (open favours availability, closed favours protection; say
which and why).

## Gotchas

* Retries without idempotency create duplicates; retries without backoff create outages.
* Timeouts that are too short cause failures under normal load; derive them from measured latency.
* A circuit breaker per instance sees only that instance's traffic; tune thresholds accordingly.
* Rate limits keyed by IP punish users behind shared NAT (offices, mobile carriers).

## Where I Used It

* [DevTrends](https://github.com/Surge77/DevTrends) runs its LLM features through a fault-tolerant layer: a 7-endpoint
  fallback across 3 vendors with circuit breakers and key rotation.
* [ledger-engine](https://github.com/Surge77/ledger-engine) makes transfers exactly-once under concurrent retries with
  an `Idempotency-Key` stored under a unique constraint.
* [AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) retries Kafka consumption with backoff before
  dead-lettering.

## Related

* [System Design index](README.md)
* Previous: [Queues, the Outbox Pattern and Dead-Letter Queues](07_Queues_Outbox_DLQ.md)
* Next: [Blob Storage, CDNs and Search](09_Storage_CDN_Search.md)
* [Case Study: Rate Limiter](case_studies/Rate_Limiter.md)

## Sources

Michael Nygard, *Release It!* (2nd ed.), ch. 4-5 (stability antipatterns and patterns: timeouts, circuit breakers,
bulkheads). Marc Brooker, "Exponential Backoff and Jitter" (AWS Architecture Blog, 2015). Google, *Site Reliability
Engineering*, ch. 22 (addressing cascading failures, retry budgets). Alex Xu, *System Design Interview* (vol. 1), ch. 4
(design a rate limiter). Stripe documentation, "Idempotent requests".
