# Replication, Sharding and IDs

**Subject:** System Design · **Status:** Stub · **Asked by:** product

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Building Blocks and Their Trade-offs

* **Database**:
  * *Relational* (PostgreSQL, MySQL): transactions, joins, strong consistency; scale reads with replicas, writes with sharding.
  * *Key-value / wide-column* (DynamoDB, Cassandra): huge write throughput, predictable lookups by key; design tables around queries.
  * *Document* (MongoDB): flexible schema per record. *Search* (Elasticsearch): full-text and faceted search.
* **Replication**: leader–follower (reads scale, followers lag → read-your-writes issues), multi-leader, leaderless with quorums (`R + W > N`).
* **Sharding**: by hash (even spread, no range scans) or by range (range scans, hotspot risk). **Consistent hashing** moves only ~1/N of the keys when a node joins or leaves. Re-sharding and cross-shard queries are the costs.
* **Indexes**: B-tree for range and equality; each index speeds reads and slows writes.
* **IDs**: UUIDs (no coordination, not sortable), Snowflake-style 64-bit (timestamp + machine + sequence, roughly time-sortable), or a DB sequence (simple, but a bottleneck).

## Interview Questions

### Q: Leader-follower vs multi-leader vs leaderless replication?

Not answered yet.

### Q: Synchronous vs asynchronous replication, and what replication lag breaks.

Not answered yet.

### Q: Hash vs range sharding, and how to pick a shard key.

Not answered yet.

### Q: How do you generate unique IDs across shards?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [System Design index](README.md)
* Previous: [Caching](03_Caching.md)
* Next: [Consistent Hashing](05_Consistent_Hashing.md)

## Sources

Martin Kleppmann, *Designing Data-Intensive Applications*, ch. 5 and 6; Alex Xu, *System Design Interview* (vols. 1 and 2).
