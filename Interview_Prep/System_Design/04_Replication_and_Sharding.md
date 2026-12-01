# Replication, Sharding and IDs

**Subject:** System Design · **Status:** Draft · **Asked by:** product

## One-Minute Answer

**Replication** keeps copies of the same data on several machines for availability and read scaling. In
**leader-follower** (primary-replica) replication all writes go to the leader, which streams its log to followers that
serve reads; followers lag, so a user can miss their own just-written data unless reads are routed carefully.
**Multi-leader** and **leaderless** (Dynamo-style quorums) replication accept writes in several places and must
resolve conflicts. **Sharding** (partitioning) splits data across machines so each holds a subset, scaling writes and
storage: by **hash** of a key (even spread, no efficient range queries) or by **range** (range scans, but hot spots).
The **shard key** decides everything: pick one that spreads load and keeps a request's data on one shard. Unique IDs
across shards come from UUIDs or Snowflake-style time-ordered 64-bit IDs.

## Core Idea

```mermaid
flowchart TB
    subgraph Shard_A["Shard A: users 0-49 (hash range)"]
        LA[("Leader")] --> FA1[("Follower")]
        LA --> FA2[("Follower")]
    end
    subgraph Shard_B["Shard B: users 50-99"]
        LB[("Leader")] --> FB1[("Follower")]
        LB --> FB2[("Follower")]
    end
    Router["Router / shard map"] --> LA
    Router --> LB
```

Sharding and replication are independent and usually combined: each shard is a small replicated cluster.

## Details

### Building Blocks and Their Trade-offs

* **Database**:
  * *Relational* (PostgreSQL, MySQL): transactions, joins, strong consistency; scale reads with replicas, writes with sharding.
  * *Key-value / wide-column* (DynamoDB, Cassandra): huge write throughput, predictable lookups by key; design tables around queries.
  * *Document* (MongoDB): flexible schema per record. *Search* (Elasticsearch): full-text and faceted search.
* **Replication**: leader–follower (reads scale, followers lag → read-your-writes issues), multi-leader, leaderless with quorums (`R + W > N`).
* **Sharding**: by hash (even spread, no range scans) or by range (range scans, hotspot risk). **Consistent hashing** moves only ~1/N of the keys when a node joins or leaves. Re-sharding and cross-shard queries are the costs.
* **Indexes**: B-tree for range and equality; each index speeds reads and slows writes.
* **IDs**: UUIDs (no coordination, not sortable), Snowflake-style 64-bit (timestamp + machine + sequence, roughly time-sortable), or a DB sequence (simple, but a bottleneck).

### Replication choices

| | Leader-follower | Multi-leader | Leaderless (quorum) |
|---|---|---|---|
| Writes go to | One leader | Any leader (one per region) | Any W of N replicas |
| Conflicts | None (one writer order) | Yes: concurrent writes in two regions | Yes: resolved by versions or last-write-wins |
| Typical | PostgreSQL, MySQL, MongoDB | Multi-region setups, offline clients | Cassandra, DynamoDB, Riak |

* **Synchronous** replication waits for a follower to confirm before acknowledging the write: no data loss on
  failover, but a slow follower blocks writes. **Asynchronous** acknowledges immediately: fast, but a leader crash can
  lose the last writes. Common compromise: one synchronous follower, the rest asynchronous (semi-synchronous).
* **Replication lag** breaks expectations: **read-your-writes** (route a user's reads to the leader for a short time
  after they write), **monotonic reads** (pin a user to one replica so time does not go backwards).
* **Failover:** detect the dead leader (timeouts), promote the most up-to-date follower, redirect writes. Risks: lost
  writes and **split brain** (two leaders), prevented with fencing tokens or consensus.

### Quorums and shard keys, checked

```python
import hashlib
from itertools import combinations


def always_overlap(n, w, r):
    """Does every write set of size w intersect every read set of size r?"""
    nodes = range(n)
    return all(set(ws) & set(rs) for ws in combinations(nodes, w) for rs in combinations(nodes, r))


assert always_overlap(3, 2, 2) and 2 + 2 > 3            # R + W > N: a read always sees the latest write
assert not always_overlap(3, 1, 1)                      # W = R = 1: fast but may read a stale replica
assert not always_overlap(5, 2, 3) and 2 + 3 == 5       # R + W = N is not enough

# Range sharding on signup date puts all new (busy) users on the last shard; hashing spreads them.
user_ids = range(1000, 2000)                            # the 1,000 newest users
by_range = [0, 0, 0, 0]
by_hash = [0, 0, 0, 0]
for uid in user_ids:
    by_range[min(uid // 500, 3)] += 1                   # shards hold ids 0-499, 500-999, 1000-1499, 1500+
    by_hash[int(hashlib.md5(str(uid).encode()).hexdigest(), 16) % 4] += 1
assert by_range == [0, 0, 500, 500]                     # two shards idle, two hot
assert max(by_hash) - min(by_hash) < 100                # roughly even
```

### Sharding strategies and costs

* **Hash sharding:** `shard = hash(key) mod N`: even load, but range queries hit every shard, and changing N moves
  almost every key, so real systems use [consistent hashing](05_Consistent_Hashing.md) or many fixed virtual
  partitions mapped to nodes.
* **Range sharding:** contiguous key ranges per shard: efficient scans, automatic splitting of big ranges (Bigtable,
  HBase, CockroachDB), but sequential keys such as timestamps create a hot shard.
* **Directory-based:** a lookup service maps each key or tenant to a shard; flexible, but the directory is another
  component to keep available.
* **Costs:** cross-shard joins and transactions (avoid by co-locating data that is queried together, for example all of
  one customer's rows), rebalancing, and global secondary indexes.

### Unique IDs at scale

```python
EPOCH_MS = 1_700_000_000_000                            # a custom epoch extends the 41-bit timestamp's lifetime


def snowflake(ms, machine, seq):
    return ((ms - EPOCH_MS) << 22) | (machine << 12) | seq   # 41 bits time | 10 bits machine | 12 bits sequence


a = snowflake(1_700_000_000_500, machine=7, seq=0)
b = snowflake(1_700_000_000_500, machine=7, seq=1)
c = snowflake(1_700_000_000_501, machine=3, seq=0)
assert a < b < c                                         # roughly time-ordered: good for B+ tree inserts
assert (c >> 22) + EPOCH_MS == 1_700_000_000_501         # the timestamp can be read back out
assert (b >> 12) & 0x3FF == 7 and b & 0xFFF == 1
assert 2 ** 12 * 1000 == 4_096_000                       # each machine can mint about 4 million ids per second
```

| Option | Coordination | Sortable | Size |
|---|---|---|---|
| Database auto-increment | Central (a bottleneck across shards) | Yes | 8 bytes |
| UUIDv4 | None | No (random, fragments indexes) | 16 bytes |
| UUIDv7 / ULID | None | Yes (time prefix) | 16 bytes |
| Snowflake | Machine id assignment only | Roughly, by time | 8 bytes |

## Interview Questions

### Q: Leader-follower vs multi-leader vs leaderless replication?

Leader-follower sends all writes to one leader that replicates its log to followers: simple and conflict-free, with
reads scaled by followers, but writes are limited by one node and failover is needed. Multi-leader accepts writes at
several leaders, usually one per region, for local write latency and region failure tolerance, at the cost of write
conflicts. Leaderless lets clients write to and read from several replicas with quorums: no failover needed, but
conflicts must be resolved and consistency is tunable rather than strict.

*Follow-ups:* how are multi-leader conflicts resolved (last-write-wins by timestamp, which drops data; merging; CRDTs;
or asking the user).

### Q: Synchronous vs asynchronous replication, and what replication lag breaks.

Synchronous replication confirms a write only after followers have it: durable across failover, but slower and
blocked by a slow follower. Asynchronous confirms immediately and copies later: fast, but followers lag and a failover
can lose recent writes. Lag breaks read-your-writes (you update your profile and see the old one), monotonic reads
(refreshing shows older data than before) and causality (an answer appears before its question).

*Follow-ups:* how do you guarantee read-your-writes (read from the leader for the user's own data or for a short window
after a write, or wait until the replica has applied the user's last write position).

### Q: Hash vs range sharding, and how to pick a shard key.

Hash sharding spreads keys evenly and avoids hot spots from sequential keys, but range queries must ask every shard.
Range sharding keeps nearby keys together, making range scans efficient, but monotonically increasing keys pile onto
the last shard. Pick a shard key with high cardinality and even access, that most queries include (so they hit one
shard), and that keeps data needed together on the same shard, such as `customer_id` for an orders system.

*Follow-ups:* what about a celebrity account that is hot regardless (split it with a suffix, cache it, or give it a
dedicated shard).

### Q: How do you generate unique IDs across shards?

Options: UUIDs, generated anywhere with no coordination but 16 bytes and random (bad for index locality unless
time-ordered like UUIDv7); Snowflake-style 64-bit IDs combining a millisecond timestamp, a machine id and a per-
millisecond sequence, roughly time-sortable with only machine-id coordination; a central ticket server or database
sequence handing out blocks of IDs. Pick by whether you need ordering, compactness and how much coordination you
can afford.

*Follow-ups:* what breaks Snowflake (clock going backwards; the generator must wait or refuse until the clock catches
up).

## Gotchas

* Read replicas do not help write throughput.
* `R + W > N` must be strictly greater; equal is not enough.
* Resharding is expensive; choose more logical partitions than machines from day one.
* Auto-increment keys across shards collide unless each shard uses a different offset or range.

## Where I Used It

Not used in a project yet; my projects run on a single PostgreSQL instance. Uptick, my uptime monitor, uses a
quorum-style rule, though not as a database. Probes in three regions vote, and an incident opens only when 2 of 3
agree.

## Related

* [System Design index](README.md)
* Previous: [Caching](03_Caching.md)
* Next: [Consistent Hashing](05_Consistent_Hashing.md)
* [DBMS: NoSQL and the CAP Theorem](../DBMS/11_NoSQL_and_CAP.md)

## Sources

Kleppmann, *Designing Data-Intensive Applications*, ch. 5 (replication: leaders and followers, replication lag,
multi-leader, leaderless, quorums) and ch. 6 (partitioning: by key range and hash, rebalancing, request routing). Alex
Xu, *System Design Interview* (vol. 1), ch. 7 (unique ID generator: Snowflake). RFC 9562 (UUIDv7).
