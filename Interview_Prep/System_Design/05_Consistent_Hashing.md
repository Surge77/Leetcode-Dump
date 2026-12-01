# Consistent Hashing

**Subject:** System Design · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Placing keys on servers with `hash(key) mod N` breaks when N changes: going from 3 to 4 servers moves about 75% of
keys, which empties caches and forces mass data movement. **Consistent hashing** maps both servers and keys onto the
same circular hash space (a ring); each key belongs to the first server clockwise from it. Adding or removing a server
only moves the keys in the arc next to it, about `1/N` of them. With only one point per server the arcs are uneven,
so each server gets many **virtual nodes** (points on the ring), which evens out the load and lets bigger machines take
more points. It is used in distributed caches, Dynamo-style databases (Cassandra, DynamoDB), CDNs and load balancers.

## Core Idea

```text
                 0 / 2^128
            .-----------------.
         node A                 key k1 -> next node clockwise: B
       /                           \
  key k3                          node B
     |        hash ring             |
  node D (new)                    key k2 -> C
       \                           /
         node C ---------- key k4 -> D (was A before D joined)
```

When D joins between C and A, only keys in the arc from C to D move, all of them to D. Nothing else changes.

## Details

### Measured: mod N vs a ring, with and without virtual nodes

```python
import bisect
import hashlib
from collections import Counter


def h(s):
    return int(hashlib.md5(s.encode()).hexdigest(), 16)


class Ring:
    def __init__(self, nodes, vnodes):
        self.vnodes, self.points = vnodes, []
        for node in nodes:
            self.add(node)

    def add(self, node):
        for i in range(self.vnodes):
            bisect.insort(self.points, (h(f"{node}#{i}"), node))

    def remove(self, node):
        self.points = [p for p in self.points if p[1] != node]

    def lookup(self, key):
        i = bisect.bisect(self.points, (h(key), "")) % len(self.points)   # first point clockwise, wrapping
        return self.points[i][1]


keys = [f"user:{i}" for i in range(10_000)]

mod3 = {k: h(k) % 3 for k in keys}
mod4 = {k: h(k) % 4 for k in keys}
assert sum(mod3[k] != mod4[k] for k in keys) > 7_000        # mod N: ~75% of keys move when N goes 3 -> 4

ring = Ring(["a", "b", "c"], vnodes=100)
before = {k: ring.lookup(k) for k in keys}
ring.add("d")
after = {k: ring.lookup(k) for k in keys}
moved = [k for k in keys if before[k] != after[k]]
assert 1_800 < len(moved) < 3_000                           # about 1/4 move...
assert all(after[k] == "d" for k in moved)                  # ...and every one of them moves to the new node
load = Counter(after.values())
assert max(load.values()) / min(load.values()) < 1.5        # 100 virtual nodes each: fairly even

single = Ring(["a", "b", "c", "d"], vnodes=1)
skew = Counter(single.lookup(k) for k in keys)
assert max(skew.values()) / min(skew.values()) > 5          # one point per node: wildly uneven arcs

ring.remove("d")
assert all(ring.lookup(k) == before[k] for k in keys)       # removing d restores the old placement exactly
```

### Details that come up

* **Virtual nodes** (vnodes, tokens): 100-256 points per physical node smooth the distribution and spread a failed
  node's load across all the others instead of dumping it on one neighbour. Give a machine with twice the capacity
  twice the vnodes.
* **Replication on the ring:** store a key on the next R distinct physical nodes clockwise (Dynamo, Cassandra), so
  a node failure loses no data.
* **Lookup cost:** a binary search over the sorted points, `O(log(N x vnodes))`.
* **Hot keys** are not fixed by consistent hashing; one very popular key still lands on one node.
* **Alternatives:** **rendezvous (highest random weight) hashing** scores every node per key and picks the highest:
  same minimal movement, no ring, `O(N)` per lookup. **Jump consistent hash** is tiny and fast but only supports
  numbered buckets added or removed at the end. Many databases simply use a fixed number of partitions (say 4,096)
  mapped to nodes by a table, which gives the same benefit.

## Interview Questions

### Q: Why does hash mod N fail when N changes?

The server for a key depends on N, so changing N changes the result for almost every key: going from N to N+1
servers keeps a key in place only if its hash gives the same remainder for both, about `1/(N+1)` of keys, so most
move. In a cache cluster that means a near-total miss storm on the database; in a datastore, moving most of the data.

*Follow-ups:* what fraction moves from 3 to 4 servers (about 75%, measured above).

### Q: How does the hash ring work, and what do virtual nodes fix?

Hash each server's id onto a ring of hash values and hash each key onto the same ring; a key belongs to the first
server clockwise. A new server takes over only the keys between its predecessor and itself; a removed server's keys
go to its successor. With one point per server, arcs and so loads are very uneven, and a failed server's load lands on
a single neighbour. Virtual nodes give each server many points scattered around the ring, which averages out arc sizes
and spreads failover load over every server.

*Follow-ups:* how do you weight a stronger machine (give it proportionally more virtual nodes).

### Q: Where is consistent hashing used in real systems?

Partitioning in Amazon's Dynamo, DynamoDB, Cassandra and Riak; distributed caches such as Memcached client libraries
(ketama); load balancers that need stickiness with minimal reshuffling (Envoy's ring hash and Maglev); CDNs mapping
content to edge servers; and sharded message brokers.

*Follow-ups:* is it used for database sharding in PostgreSQL-based systems (Citus uses fixed hash ranges mapped to
nodes, which serves the same purpose).

## Gotchas

* Consistent hashing reduces data movement; it does not remove it.
* Without virtual nodes, load imbalance can easily be 5x or worse.
* Using a poor hash (or Python's randomized `hash()`, which differs per process) breaks placement across machines;
  use a stable hash such as MD5 or MurmurHash.

## Where I Used It

Not used in a project yet.

## Related

* [System Design index](README.md)
* Previous: [Replication, Sharding and IDs](04_Replication_and_Sharding.md)
* Next: [CAP, Consistency Models and Consensus](06_CAP_Consistency_Consensus.md)
* [Scaling and Load Balancing](02_Scaling_and_Load_Balancing.md) for hash-based stickiness.

## Sources

Karger et al., "Consistent Hashing and Random Trees" (STOC 1997). DeCandia et al., "Dynamo: Amazon's Highly Available
Key-value Store" (SOSP 2007), section 4.2. Kleppmann, *Designing Data-Intensive Applications*, ch. 6 (rebalancing
partitions). Alex Xu, *System Design Interview* (vol. 1), ch. 5 (design consistent hashing).
