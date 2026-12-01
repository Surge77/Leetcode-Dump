# Scaling and Load Balancing

**Subject:** System Design · **Status:** Draft · **Asked by:** both

## One-Minute Answer

**Vertical scaling** buys a bigger machine: simple, but capped and a single point of failure. **Horizontal scaling**
adds more machines behind a **load balancer**, which needs the application servers to be **stateless**: session
data lives in a shared store (Redis, a database) or in a signed token, so any server can handle any request. A load
balancer spreads requests with an algorithm (**round robin**, **weighted**, **least connections**, **hashing** for
stickiness), removes unhealthy servers via **health checks**, and can terminate TLS. **L4** balancers route by IP and
port, fast and protocol-agnostic; **L7** balancers read HTTP and route by path, header or cookie. The load balancer
itself is made redundant (an active-passive pair, DNS across several, or a managed cloud service).

## Core Idea

```mermaid
flowchart LR
    C["Clients"] --> DNS["DNS / GeoDNS"] --> LB["Load balancer (L7, TLS termination)"]
    LB --> A1["App server 1 (stateless)"]
    LB --> A2["App server 2"]
    LB --> A3["App server 3"]
    A1 & A2 & A3 --> R[("Redis: sessions, cache")]
    A1 & A2 & A3 --> DB[("Database")]
```

Stateless servers are interchangeable, so you can add or replace them freely; all state moves to systems designed to
hold it.

## Details

### Building Blocks and Their Trade-offs

* **Load balancer**: spreads traffic across stateless servers; health checks remove dead ones. L4 (fast) vs L7 (routes by path or header).

### Balancing algorithms

```python
import hashlib
import itertools

servers = ["app1", "app2", "app3"]

round_robin = itertools.cycle(servers)
assert [next(round_robin) for _ in range(5)] == ["app1", "app2", "app3", "app1", "app2"]

weights = {"app1": 3, "app2": 1}                        # app1 is a bigger machine
weighted = itertools.cycle([s for s, w in weights.items() for _ in range(w)])
assert [next(weighted) for _ in range(4)] == ["app1", "app1", "app1", "app2"]

active = {"app1": 12, "app2": 3, "app3": 7}             # open connections right now
assert min(active, key=active.get) == "app2"            # least connections: best when requests vary in cost


def sticky(user_id):                                    # hash-based: the same user always lands on one server
    return servers[int(hashlib.sha256(user_id.encode()).hexdigest(), 16) % len(servers)]


assert sticky("asha") == sticky("asha")
```

* **Round robin:** equal turns; fine when servers and requests are similar.
* **Weighted round robin:** more turns for bigger machines.
* **Least connections / least response time:** adapts to slow requests and uneven servers.
* **IP or key hashing:** stickiness without a session store, but plain `hash mod N` remaps most users when N changes;
  [consistent hashing](05_Consistent_Hashing.md) fixes that.
* **Random of two choices:** pick two servers at random and send to the less loaded; nearly as good as least
  connections, without global state.

### Health checks and graceful operations

* **Active checks:** the balancer calls `/healthz` every few seconds; N failures remove a server, M successes add it
  back. **Passive checks:** remove servers that return errors to real traffic.
* **Liveness vs readiness:** "the process is alive" vs "it can serve traffic now" (warmed up, dependencies reachable).
  Kubernetes uses both.
* **Connection draining:** during a deploy, stop sending new requests to a server and let in-flight ones finish
  before stopping it, which enables rolling and blue-green deployments with no errors.

### L4 vs L7

| | L4 (transport) | L7 (application) |
|---|---|---|
| Sees | IPs, ports, TCP/UDP | HTTP method, path, headers, cookies |
| Can do | Fast forwarding, any protocol | Path-based routing (`/api` vs `/static`), sticky cookies, canary releases, rate limiting, TLS termination, retries |
| Cost | Very cheap | Parses every request |
| Examples | AWS NLB, LVS | AWS ALB, nginx, HAProxy, Envoy |

### Autoscaling

Add instances when a metric (CPU, request rate, queue depth) crosses a threshold, remove them when it drops, with a
cooldown to avoid flapping. It only works if servers are stateless and start quickly, and if the database behind them
can take the extra connections (use a connection pooler such as PgBouncer).

## Interview Questions

### Q: Vertical vs horizontal scaling?

Vertical scaling upgrades one machine with more CPU, RAM or faster disks: no code changes, but there is a hardware
ceiling, cost grows steeply, and the machine remains a single point of failure. Horizontal scaling adds more machines
and spreads load: nearly unlimited and fault-tolerant, but the application must be stateless or partitioned, and you
need load balancing and distributed data. Start vertical for simplicity, scale out the stateless tier first, and the
data tier last.

*Follow-ups:* why is the database the hardest to scale horizontally (state and consistency; see
[Replication and Sharding](04_Replication_and_Sharding.md)).

### Q: Why should application servers be stateless?

If a server keeps user sessions or uploaded files in memory or on local disk, the next request must hit the same
server, so you cannot freely add, remove or replace servers, and a crash loses that state. Keeping state in shared
stores (Redis for sessions, object storage for files, a database for data) makes servers interchangeable, so load
balancing, autoscaling and rolling deploys just work.

*Follow-ups:* what about WebSocket servers (connections are stateful by nature; keep a registry of which server holds
which user, and pass messages between servers through pub/sub).

### Q: L4 vs L7 load balancing, and the common algorithms.

L4 balancers forward TCP or UDP connections by address and port without reading the payload: fast and generic. L7
balancers understand HTTP, so they can route by path or header, terminate TLS, set sticky cookies and do canary
releases, at more CPU cost. Algorithms: round robin, weighted round robin, least connections, least response time,
hashing on IP or a key for stickiness, and random of two choices.

*Follow-ups:* where does TLS terminate (usually at the L7 balancer; traffic behind it is re-encrypted if the internal
network is not trusted).

### Q: How do health checks and sticky sessions work?

The balancer probes each server's health endpoint and stops routing to one that fails several checks, adding it back
after it passes again; passive checks also watch real responses. Sticky sessions pin a client to a server with a
cookie or a hash of the client's address, which helps when a server holds per-user state, but it unbalances load and
loses that state when the server dies, so prefer stateless servers.

*Follow-ups:* what should a health check verify (that the server can do useful work; a check that calls every
dependency can take the whole fleet out when one dependency blips).

## Gotchas

* A single load balancer is itself a single point of failure.
* Health checks that are too strict cause cascading removal under load; too lax keep sending traffic to dead servers.
* Scaling app servers without scaling the database just moves the bottleneck.
* Sticky sessions hide state problems until a server restarts.

## Where I Used It

[DevTrends](https://github.com/Surge77/DevTrends) and [CollabBoard](https://github.com/Surge77/collabboard) run on
Vercel. The platform does the load balancing and scaling, which works because both apps are stateless: state lives in
Supabase/PostgreSQL and in Liveblocks rooms.

## Related

* [System Design index](README.md)
* Previous: [Approach and Back-of-the-Envelope Estimation](01_Approach_and_Estimation.md)
* Next: [Caching](03_Caching.md)
* [Computer Networks: HTTP and REST](../Computer_Networks/08_HTTP_and_REST.md) for proxies and CDNs.

## Sources

Kleppmann, *Designing Data-Intensive Applications*, ch. 1 (approaches for coping with load). Alex Xu, *System Design
Interview* (vol. 1), ch. 1 (scale from zero to millions of users). Mitzenmacher, "The Power of Two Choices in
Randomized Load Balancing" (2001). Kubernetes documentation, "Configure Liveness, Readiness and Startup Probes".
