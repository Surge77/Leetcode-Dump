# NoSQL and the CAP Theorem

**Subject:** DBMS · **Status:** Draft · **Asked by:** both

## One-Minute Answer

"NoSQL" covers databases that drop the relational model to gain scale or flexibility: **key-value** (Redis,
DynamoDB), **document** (MongoDB), **wide-column** (Cassandra, HBase) and **graph** (Neo4j). They usually scale
horizontally by partitioning data across machines and design tables around known queries instead of joins. The
**CAP theorem** says that when a network **partition** splits a replicated system, it must choose between
**consistency** (every read sees the latest write, so some requests are refused) and **availability** (every
request is answered, possibly with stale data). Choose SQL when you need transactions, joins and ad hoc queries;
choose a NoSQL store when one access pattern at huge scale, or a flexible schema, matters more.

## Core Idea

| Model | Data shape | Strength | Example use |
|---|---|---|---|
| Key-value | `key → opaque value` | Fastest lookups by key, simple to shard | Sessions, caches, rate-limit counters |
| Document | `key → JSON document` | Flexible schema, a whole aggregate in one read | Product catalogs, user profiles, CMS content |
| Wide-column | Partition key → sorted rows of many columns | Massive write throughput, time-ordered data | Messages, IoT readings, activity feeds |
| Graph | Nodes and edges with properties | Multi-hop relationship queries | Social graphs, fraud rings, recommendations |
| Relational | Tables, keys, joins | Transactions, constraints, ad hoc queries | Money, orders, anything with invariants |

## Details

### SQL vs NoSQL

* **SQL vs NoSQL:** fixed schema + joins + strong consistency vs flexible schema + horizontal scaling (document,
  key-value, column, graph stores).
* The real trade-off is access patterns: a relational schema is designed around the data and answers questions you
  did not plan for; a DynamoDB or Cassandra table is designed around the queries, and a new query often needs a
  new table or index.
* The line has blurred: PostgreSQL stores and indexes JSON (`jsonb` with GIN indexes); MongoDB has multi-document
  transactions; "NewSQL" systems (Spanner, CockroachDB, YugabyteDB) offer SQL and transactions with horizontal
  scaling.

### CAP precisely

* **C** here means **linearizability**: the system behaves as if there were one copy of the data and each operation
  took effect at one instant. This is not the C in ACID.
* **A** means every request to a non-failed node gets a non-error response.
* **P** (partition tolerance) is not optional in a distributed system: networks do drop messages. So the real
  choice is **CP or AP during a partition**.
* **CP** example: a ZooKeeper or etcd ensemble, or a single-leader database that refuses writes on the minority
  side. **AP** example: Cassandra or DynamoDB configured for low consistency, which accept writes on both sides
  and reconcile later.
* **PACELC** completes it: *if* Partition, choose A or C; *Else* (normal operation), choose Latency or
  Consistency. Even with no failure, waiting for replicas to acknowledge costs latency.

### BASE

The NoSQL counterpart to ACID: **B**asically **A**vailable, **S**oft state, **E**ventually consistent. Replicas may
disagree briefly but converge if writes stop. Users see it as: you post a comment, refresh, and it is missing for a
second; a "like" count differs between two devices. Conflicts from concurrent writes are resolved with
last-write-wins timestamps (simple, can lose writes), version vectors plus application merge, or CRDTs (data
types that merge automatically).

### Tunable consistency (Dynamo-style quorums)

With `N` replicas, a write waits for `W` acknowledgements and a read queries `R` replicas. If `R + W > N`, every
read set overlaps every write set, so a read sees the latest acknowledged write. `N = 3, W = 2, R = 2` is the common
choice; `W = 1, R = 1` is fast and eventually consistent. Cassandra exposes this per query (`ONE`, `QUORUM`, `ALL`).

## Interview Questions

### Q: SQL vs NoSQL: how do you choose?

Start from the data and the queries. If there are relationships, invariants that must never break (money,
inventory) and questions you cannot predict, choose a relational database; it scales further than most products
ever need with indexes, replicas and partitioning. Choose a NoSQL store when you have a few known access patterns at
very high volume (writes per second, data size beyond one machine), when records are self-contained aggregates
with varying shape, or when the data is naturally a graph.

*Follow-ups:* can you use both (yes: PostgreSQL as the system of record, Redis for caching and counters,
Elasticsearch for search, kept in sync by events).

### Q: Key-value, document, wide-column and graph stores: one use case each.

Key-value: session storage or a rate limiter's counters in Redis. Document: a product catalog where each product
type has different attributes, in MongoDB. Wide-column: chat messages partitioned by conversation and sorted by
time, in Cassandra. Graph: "friends of friends who bought this" or detecting rings of accounts sharing devices, in
Neo4j.

*Follow-ups:* why is a join across partitions hard in a wide-column store (the data for one query must live in
one partition to stay fast; designs duplicate data per query instead).

### Q: What does the CAP theorem say, and what does it not say?

It says that during a network partition, a replicated store cannot be both linearizable and available on both
sides; it must refuse some requests or serve possibly stale data. It does not say you pick two of three forever:
without a partition you can have both, partition tolerance is not optional, and it says nothing about latency
(PACELC adds that) or about weaker but useful consistency models.

*Follow-ups:* is a single-node PostgreSQL CA (the question does not apply; there is no partition between replicas,
but it is unavailable when that node is down).

### Q: What is BASE, and how does eventual consistency show up to a user?

Basically available, soft state, eventually consistent: the system keeps answering, replicas may temporarily
disagree, and they converge once updates stop. A user sees it as a just-posted comment missing on refresh, an old
profile picture on another device, or counts that differ between pages for a few seconds.

*Follow-ups:* how do you hide it (read-your-writes: route a user's reads to the leader, or to a replica that has
caught up to their last write, for a short time after they write).

## Gotchas

* The C in CAP (linearizability) is not the C in ACID (constraints).
* "NoSQL is faster" is not a property of the model; a relational database with the right index serves a key lookup
  in well under a millisecond.
* "Schemaless" means the schema lives in application code instead; you still have to migrate old documents.
* `R + W > N` gives overlapping quorums, not full linearizability (sloppy quorums and concurrent writes can still
  surprise you).

## Where I Used It

Not used in a project yet as the main store. Redis appears in [AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot)
as a diff cache, a key-value use next to PostgreSQL as the system of record.

## Related

* [DBMS index](README.md)
* Previous: [Views, Stored Procedures and Triggers](10_Views_Procedures_Triggers.md)
* [System Design: CAP, Consistency Models and Consensus](../System_Design/06_CAP_Consistency_Consensus.md)
* [System Design: Replication, Sharding and IDs](../System_Design/04_Replication_and_Sharding.md)

## Sources

Silberschatz, Korth and Sudarshan, *Database System Concepts* (7th ed.), ch. 10 (big data: key-value stores,
replication and consistency) and ch. 23 (parallel and distributed transaction processing, CAP). Kleppmann,
*Designing Data-Intensive Applications*, ch. 2 (data models) and ch. 9 (consistency and consensus). Gilbert and
Lynch, "Brewer's Conjecture and the Feasibility of Consistent, Available, Partition-Tolerant Web Services" (2002).
