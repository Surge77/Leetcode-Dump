# Microservices and API Design

**Subject:** System Design · **Status:** Draft · **Asked by:** both

## One-Minute Answer

A **monolith** is one deployable application; it is simpler to build, test, deploy and debug, and it is the right
default for small teams and new products. **Microservices** split the system into independently deployable services,
each owning one business capability and **its own data**, communicating over APIs or events. They let large
organizations deploy and scale parts independently and isolate failures, at the price of distributed-systems problems:
network calls that fail, data consistency across services, operational overhead, and harder debugging. Supporting
pieces: an **API gateway** (one entry point: routing, authentication, rate limiting), **service discovery** (finding
healthy instances), observability with distributed tracing, and resilience patterns. APIs between services are
**REST** (resources over HTTP, simple, cacheable), **gRPC** (binary, contract-first, fast, streaming, good internally)
or **GraphQL** (clients ask for exactly the fields they need, good for varied front ends). Good APIs are versioned,
paginated, idempotent where retried, and consistent in errors.

## Core Idea

```mermaid
flowchart LR
    C["Web / mobile clients"] --> GW["API gateway: auth, routing, rate limits"]
    GW --> O["Order service"] --> ODB[("orders DB")]
    GW --> P["Payment service"] --> PDB[("payments DB")]
    GW --> U["User service"] --> UDB[("users DB")]
    O -->|"events"| BUS["Message broker"] --> N["Notification service"]
    O -. "discovery" .-> REG["Service registry / DNS"]
```

Each service owns its database; others get its data through its API or its events, never by querying its tables.

## Details

### Cursor pagination and a service registry, checked

```python
import itertools

rows = [{"id": i, "title": f"post {i}"} for i in range(1, 11)]        # newest = highest id


def page_offset(data, offset, limit):
    newest_first = sorted(data, key=lambda r: -r["id"])
    return [r["id"] for r in newest_first[offset:offset + limit]]


def page_cursor(data, before_id, limit):
    newest_first = sorted(data, key=lambda r: -r["id"])
    return [r["id"] for r in newest_first if before_id is None or r["id"] < before_id][:limit]


first = page_offset(rows, 0, 3)
assert first == [10, 9, 8]
rows.append({"id": 11, "title": "new post"})                         # a new item arrives between page requests
assert page_offset(rows, 3, 3) == [8, 7, 6]                          # offset: 8 is shown twice
assert page_cursor(rows, before_id=first[-1], limit=3) == [7, 6, 5]  # cursor: continues exactly after 8


class Registry:
    """Instances register with a heartbeat; clients get healthy instances, round robin."""

    def __init__(self, ttl):
        self.ttl, self.instances, self.cursor = ttl, {}, {}

    def heartbeat(self, service, address, now):
        self.instances.setdefault(service, {})[address] = now

    def resolve(self, service, now):
        healthy = sorted(a for a, seen in self.instances.get(service, {}).items() if now - seen < self.ttl)
        if not healthy:
            raise LookupError(f"no healthy {service}")
        it = self.cursor.setdefault(service, itertools.count())
        return healthy[next(it) % len(healthy)]


reg = Registry(ttl=30)
reg.heartbeat("payments", "10.0.0.5:8080", now=0)
reg.heartbeat("payments", "10.0.0.6:8080", now=0)
assert [reg.resolve("payments", now=10) for _ in range(3)] == ["10.0.0.5:8080", "10.0.0.6:8080", "10.0.0.5:8080"]
reg.heartbeat("payments", "10.0.0.6:8080", now=40)                  # .5 stopped sending heartbeats
assert reg.resolve("payments", now=45) == "10.0.0.6:8080"
```

### Monolith vs microservices

| | Monolith (or modular monolith) | Microservices |
|---|---|---|
| Deploy | One unit | Each service independently |
| Scaling | The whole app | Per service |
| Data | One database, joins and transactions are easy | A database per service; consistency via events or sagas |
| Failure | A bug can take everything down | Isolated, if resilience patterns are in place |
| Team fit | One or a few teams | Many teams owning services end to end |
| Cost | Low operational overhead | High: CI/CD per service, observability, networking, on-call |

A **modular monolith** (clear internal module boundaries, one deployable) gets most of the design benefit and is the
usual first step; split out services later along boundaries that change or scale differently (the strangler pattern).

### REST vs gRPC vs GraphQL

| | REST | gRPC | GraphQL |
|---|---|---|---|
| Transport and format | HTTP/1.1 or 2, usually JSON | HTTP/2, Protocol Buffers (binary) | HTTP, JSON |
| Contract | OpenAPI (optional) | `.proto` files, code generated | Schema with types |
| Strengths | Simple, cacheable, universal | Fast, typed, streaming, great service-to-service | Clients pick fields; one round trip for nested data |
| Weaknesses | Over- or under-fetching, many round trips | Not browser-native, harder to debug by hand | Caching and rate limiting are harder; N+1 resolvers |
| Typical | Public APIs | Internal microservices | Front ends with varied screens (backend-for-frontend) |

### API design checklist

* Resource-oriented URLs and correct methods and status codes ([HTTP and REST](../Computer_Networks/08_HTTP_and_REST.md)).
* **Versioning** (`/v1/...` or a header) and backward-compatible changes (add fields, never repurpose or remove them
  without a deprecation period).
* **Pagination** with cursors for feeds and large lists; filters and sorting as query parameters.
* **Idempotency keys** on unsafe operations clients may retry.
* Consistent **error format** (code, message, details, request id), validation errors as 400/422.
* **Authentication and authorization** at the gateway and in the service; rate limits per client.
* **Timeouts, retries and circuit breakers** on every service-to-service call
  ([Reliability](08_Reliability_and_Rate_Limiting.md)); **distributed tracing** with a propagated trace id.

## Interview Questions

### Q: Monolith vs microservices: when would you choose each?

Start with a monolith (ideally modular) when the team is small, the domain is still being discovered, or speed of
delivery matters most: one codebase, one deploy, easy transactions and debugging. Move to microservices when many teams
need to deploy independently, parts of the system have very different scaling or reliability needs, or the codebase has
clear boundaries that keep colliding. Microservices trade code complexity for operational and distributed-data
complexity, so the organization must be ready for it.

*Follow-ups:* how do you migrate (the strangler fig pattern: route specific endpoints to new services one at a time, behind
the gateway, until the monolith shrinks).

### Q: What does an API gateway do?

It is the single entry point for clients: it routes requests to services, terminates TLS, authenticates and authorizes,
applies rate limits, aggregates or transforms responses, handles CORS, and centralizes logging and metrics. Clients then
need not know the internal topology. Risks: it becomes a bottleneck or a single point of failure, so it is scaled
horizontally and kept free of business logic.

*Follow-ups:* gateway vs backend-for-frontend (a BFF is a gateway tailored to one client type, such as mobile, shaping
responses for that UI).

### Q: How do services find each other?

Through service discovery: instances register (or are registered by the platform) with a registry such as Consul, etcd,
Eureka, or Kubernetes' API server, and send heartbeats; callers resolve a service name to healthy instances, either
client-side (the client picks an instance and load-balances) or server-side (a load balancer or Kubernetes Service and DNS
does it). Unhealthy instances drop out when heartbeats stop.

*Follow-ups:* what is a service mesh (sidecar proxies such as Envoy, configured by Istio or Linkerd, that handle discovery,
retries, mTLS and telemetry for every call).

### Q: REST vs gRPC vs GraphQL?

REST models resources over HTTP with JSON: simple, cacheable and universal, ideal for public APIs. gRPC uses HTTP/2 and
Protocol Buffers with generated, strongly typed clients: efficient, supports streaming, ideal between internal services.
GraphQL exposes a typed schema and lets clients request exactly the fields they need in one request, which suits front
ends with many different screens, at the cost of harder caching and protection against expensive queries.

*Follow-ups:* why is offset pagination a problem for feeds (inserted or deleted rows shift pages, causing duplicates and
gaps; cursors continue from the last item seen, as the code shows).

## Gotchas

* Shared databases between microservices recreate a monolith with worse failure modes.
* Chatty synchronous chains (A calls B calls C calls D) multiply latency and failure probability; prefer fewer calls,
  caching or events.
* Splitting too early, along the wrong boundaries, produces a "distributed monolith" that must deploy in lockstep.
* Breaking API changes without versioning break every client at once.

## Where I Used It

[AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) separates webhook intake from review workers with Kafka
in between, an event-driven split along a scaling boundary. The Dream Monks CRM integration is a separate NestJS service
that syncs data into Frappe CRM over REST and documents its API with OpenAPI.

## Related

* [System Design index](README.md)
* Previous: [Observability](10_Observability.md)
* Next: [Distributed Transactions, Sagas and Event Sourcing](12_Distributed_Transactions_and_Events.md)
* [Computer Networks: HTTP and REST](../Computer_Networks/08_HTTP_and_REST.md)

## Sources

Sam Newman, *Building Microservices* (2nd ed., 2021): service boundaries, monolith migration, the strangler fig pattern.
Chris Richardson, *Microservices Patterns* (2018): API gateway, service discovery, database per service. Martin Fowler,
"MonolithFirst" and "Microservices". gRPC documentation; GraphQL specification.
