# Observability

**Subject:** System Design · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Observability is being able to tell what a system is doing, and why, from what it emits. Its three signals are
**metrics** (numbers over time, cheap to store and alert on: request rate, error rate, latency percentiles),
**logs** (structured records of individual events, for detail) and **traces** (one request followed across services
via a propagated trace id, to find where time goes). Two checklists choose metrics: **RED** for services (Rate,
Errors, Duration) and **USE** for resources (Utilization, Saturation, Errors). Reliability targets are expressed as
**SLIs** (what you measure, such as the fraction of requests under 300 ms), **SLOs** (the target, such as 99.9% over
30 days) and the **error budget** (the 0.1% you may spend on failures and risky changes). Alert on symptoms users
feel, not on every internal cause.

## Core Idea

| Signal | Answers | Cost | Example |
|---|---|---|---|
| Metrics | Is something wrong, and how much? | Low (aggregated) | `http_requests_total{status="500"}`, p99 latency |
| Logs | What exactly happened in this event? | High (per event) | `{"level":"error","order_id":42,"err":"card_declined","trace_id":"ab12"}` |
| Traces | Where did this request spend its time? | Medium (sampled) | API 420 ms = auth 15 ms + DB 380 ms + render 25 ms |

The trace id ties the three together: a latency spike on a dashboard leads to slow traces, and a trace leads to the
logs of the exact requests.

## Details

### Concepts Interviewers Probe

* **Observability**: metrics (RED: rate, errors, duration), structured logs, traces, alerts on symptoms users feel.

### Percentiles, not averages, and the error budget

```python
import math


def percentile(samples, p):
    ordered = sorted(samples)
    rank = math.ceil(p / 100 * len(ordered))               # nearest-rank method
    return ordered[max(rank, 1) - 1]


latencies_ms = [40] * 95 + [900] * 5                       # 95 fast requests, 5 very slow ones
assert sum(latencies_ms) / len(latencies_ms) == 83         # the average looks fine...
assert percentile(latencies_ms, 50) == 40
assert percentile(latencies_ms, 99) == 900                 # ...p99 shows one user in 20 waits almost a second

slo = 0.999                                                # 99.9% of requests succeed, over 30 days
requests_per_month = 50_000_000
budget = round((1 - slo) * requests_per_month)
assert budget == 50_000                                    # failed requests you can afford this month
minutes = (1 - slo) * 30 * 24 * 60
assert round(minutes, 1) == 43.2                           # or about 43 minutes of full downtime
```

Averages hide tail latency, and in a page that makes 50 backend calls, nearly every page load hits some call's p99.
Track p50, p95 and p99 (computed from histograms, since percentiles cannot be averaged across servers).

### What good looks like

* **Structured logs** (JSON) with a request id, trace id, user or tenant id and no secrets or personal data; log
  levels used consistently; sampling for high-volume debug logs.
* **Metrics** per endpoint with low-cardinality labels (status class, route template), never user ids as labels.
* **Distributed tracing** with OpenTelemetry: each service starts or continues a span and forwards the `traceparent`
  header; sample (for example 1%, plus every error).
* **Dashboards** per service showing RED, plus USE for its databases and queues (queue depth and consumer lag are
  saturation).
* **Alerts** on SLO burn rate ("at this rate the month's budget is gone in 2 hours"), routed to an on-call rotation
  with a runbook link; everything else goes to a ticket, not a page.

### Health and synthetic checks

Internal metrics cannot see a DNS, TLS or CDN problem in front of the service, so add **synthetic monitoring**: probes
that call the public endpoint from several regions on a schedule, like a user would.

## Interview Questions

### Q: Metrics vs logs vs traces?

Metrics are numeric time series aggregated over many events: cheap, great for dashboards and alerts, but without
per-request detail. Logs are records of individual events with full context: essential for debugging but expensive at
volume. Traces follow one request through every service as a tree of timed spans, showing where latency and errors
come from in a distributed call graph. You use metrics to notice, traces to localize, and logs to explain.

*Follow-ups:* how do you connect them (put the trace id in every log line and attach exemplar trace ids to metric
spikes).

### Q: What are the RED and USE methods?

RED, for request-driven services: Rate (requests per second), Errors (failed requests per second or ratio) and Duration
(latency distribution). USE, for resources such as CPU, memory, disks, connection pools and queues: Utilization (how
busy), Saturation (how much work is waiting) and Errors. Together they give a minimal dashboard for any component.

*Follow-ups:* what is saturation for a database (connection-pool wait time, lock waits, replication lag).

### Q: What should page someone at 3 a.m., and what should not?

Page only for user-visible symptoms that need a human now: the error rate or latency SLO burning fast, the site down
for synthetic probes, data loss risk. Do not page for causes that may not hurt users (one instance's high CPU, a
single retry, a disk at 70%); send those to dashboards or tickets. Every page should be actionable and link to a
runbook; noisy alerts train people to ignore them.

*Follow-ups:* what is alert fatigue (too many low-value alerts, so real ones are missed).

### Q: What are SLIs, SLOs and error budgets?

An SLI is a measured indicator of service quality, usually a ratio of good events to total events (requests that
succeeded within 300 ms). An SLO is the target for that SLI over a window (99.9% over 30 days). The error budget is
what the SLO leaves: 0.1%, about 43 minutes or 50,000 of 50 million requests a month. While budget remains, teams ship
freely; when it is spent, they prioritize reliability work. An SLA is a contract with penalties, set looser than the
SLO.

*Follow-ups:* why not target 100% (it is impossible, infinitely expensive, and users cannot tell 99.99% from 100%
through their own flaky networks).

## Gotchas

* Averages hide outages that hit a minority of users; use percentiles.
* High-cardinality labels (user ids, raw URLs) explode metrics storage.
* Logging secrets, tokens or personal data turns logs into a breach.
* Health checks that pass while users fail (checking the process, not the dependency path) give false confidence.

## Where I Used It

* strata, my storage engine, reports counters, gauges, latency percentiles, LSM levels, compaction progress and
  recovery events through a JSON API. Its instrumentation costs about 3 ns per event.
* Uptick, my uptime monitor, is synthetic monitoring from several regions. It also keeps 30 days of raw results plus
  daily rollups, which is a standard metrics retention design.

## Related

* [System Design index](README.md)
* Previous: [Blob Storage, CDNs and Search](09_Storage_CDN_Search.md)
* Next: [Microservices and API Design](11_Microservices_and_APIs.md)
* [Approach and Estimation](01_Approach_and_Estimation.md) for availability arithmetic.

## Sources

Google, *Site Reliability Engineering*, ch. 4 (service level objectives) and ch. 6 (monitoring distributed systems, the
four golden signals); *The Site Reliability Workbook*, ch. 5 (alerting on SLOs, burn rates). Brendan Gregg, "The USE
Method". Tom Wilkie, "The RED Method". OpenTelemetry documentation, "Observability primer".
