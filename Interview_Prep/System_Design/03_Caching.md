# Caching

**Subject:** System Design · **Status:** Draft · **Asked by:** both

## One-Minute Answer

A cache keeps copies of expensive-to-get data in fast storage (usually memory) so repeated reads skip the slow path.
The default pattern is **cache-aside**: the application reads the cache; on a miss it reads the database and fills
the cache with a TTL; on a write it updates the database and **deletes** the cache key. Alternatives: **read-through**
(the cache loads on miss itself), **write-through** (write to cache and database together: fresh but slower writes),
**write-back** (write to cache, flush later: fast but can lose data). When the cache is full, an **eviction policy**
(LRU, LFU) picks a victim. The classic failures are the **stampede** (a hot key expires and thousands of requests hit
the database at once) and **hot keys** (one key overloads one cache node); the hard problem is **invalidation**.

## Core Idea

```mermaid
sequenceDiagram
    participant App
    participant Cache as Redis
    participant DB
    App->>Cache: GET user:42
    Cache-->>App: miss
    App->>DB: SELECT ... WHERE id = 42
    DB-->>App: row
    App->>Cache: SET user:42 row EX 300
    Note over App,DB: on update: write DB, then DEL user:42
```

Caches exist at every layer: browser, CDN, reverse proxy, application memory, Redis/Memcached, and the database's own
buffer pool.

## Details

### Building Blocks and Their Trade-offs

* **Cache** (Redis, Memcached): cache-aside (app reads the cache, on a miss reads the DB and fills the cache) is the default. Choices: TTL, LRU eviction, write-through vs write-back, invalidation on write. Failure modes: **stampede** (many misses at once → request coalescing, jittered TTLs) and **hot keys** (→ local cache, replicate the key).

### Cache-aside with LRU eviction

```python
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity):
        self.capacity, self.data = capacity, OrderedDict()

    def get(self, key):
        if key not in self.data:
            return None
        self.data.move_to_end(key)                       # most recently used goes to the end
        return self.data[key]

    def set(self, key, value):
        self.data[key] = value
        self.data.move_to_end(key)
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)                # evict the least recently used

    def delete(self, key):
        self.data.pop(key, None)


db = {1: "asha", 2: "ravi", 3: "meera"}
cache, db_reads = LRUCache(capacity=2), []


def get_user(uid):
    value = cache.get(uid)
    if value is None:                                    # miss: read through to the database
        db_reads.append(uid)
        value = db[uid]
        cache.set(uid, value)
    return value


def rename_user(uid, name):
    db[uid] = name                                       # 1. write the source of truth
    cache.delete(uid)                                    # 2. invalidate; the next read refills


for uid in (1, 2, 1, 3, 2):
    get_user(uid)
assert db_reads == [1, 2, 3, 2]                          # 2 was evicted when 3 arrived (1 was used more recently)
rename_user(1, "Asha D")
assert get_user(1) == "Asha D" and db_reads[-1] == 1     # no stale read after the write
```

Delete rather than update the cache on writes: two concurrent writers updating the cache in the opposite order to
the database can leave a stale value forever, while a delete at worst causes one extra miss.

### Stampede protection: coalesce concurrent misses

```python
import threading
import time

cache, loads, results = {}, [], []
in_flight, lock = {}, threading.Lock()


def slow_load(key):
    loads.append(key)
    time.sleep(0.05)                                     # an expensive query
    return f"value-of-{key}"


def get_coalesced(key):
    with lock:
        if key in cache:                                 # hit: an earlier request already loaded it
            results.append(cache[key])
            return
        event = in_flight.get(key)
        leader = event is None
        if leader:
            event = in_flight[key] = threading.Event()
    if leader:                                           # one request loads; the rest wait for it
        value = slow_load(key)
        with lock:
            cache[key] = value                           # fill the cache before anyone is woken
            del in_flight[key]
        event.set()
    else:
        event.wait()
    with lock:
        results.append(cache[key])


threads = [threading.Thread(target=get_coalesced, args=("home-feed",)) for _ in range(20)]
for t in threads:
    t.start()
for t in threads:
    t.join()
assert loads == ["home-feed"]                            # 20 concurrent misses, one database query
assert results == ["value-of-home-feed"] * 20
```

Other defenses: **jittered TTLs** (300 s plus a random 0-60 s, so keys do not expire together), refreshing a hot key
in the background before it expires, and serving the stale value while one request refreshes it.

### Choosing what and how to cache

* Cache data that is read far more often than written and is expensive to compute; measure the **hit ratio**.
* **TTL** bounds staleness even if an invalidation is missed; pick it from how stale the feature can tolerate.
* **Hot keys:** replicate the key across nodes, add a small in-process cache in front of Redis, or split it
  (`counter:42:shard3`).
* **Eviction:** LRU (recency) suits most workloads; LFU (frequency) resists one-off scans pushing out popular keys;
  Redis offers both with `maxmemory-policy`.
* **Cache penetration:** repeated requests for keys that do not exist bypass the cache every time; cache the "not
  found" result briefly or use a [Bloom filter](13_Bloom_Filters.md).

## Interview Questions

### Q: Cache-aside vs read-through vs write-through vs write-back?

Cache-aside: the application manages the cache, loading on misses and invalidating on writes; simple and the most
common. Read-through: the cache library loads from the database on a miss, so application code only talks to the
cache. Write-through: every write goes to the cache and the database synchronously, keeping them consistent at the
cost of write latency. Write-back: writes go to the cache and are flushed to the database later, fast but data can be
lost if the cache fails before flushing.

*Follow-ups:* which suits a counter of page views (write-back or batched increments; losing a few counts is fine).

### Q: How do you invalidate a cache on write?

Write the database first, then delete the cache key, so the next read reloads the fresh value; set a TTL as a safety
net. For multiple services or caches, publish an invalidation event (or use change data capture from the database's
log) so every cache that holds the key drops it. Deleting is safer than updating because racing updates can leave the
cache holding an older value than the database.

*Follow-ups:* what race remains (a reader that missed, read the old row, and writes it to the cache after the writer's
delete; short TTLs or versioned values bound it).

### Q: What are a cache stampede and a hot key, and how do you handle each?

A stampede happens when a popular key expires and many requests miss at once and all hit the database. Handle it by
coalescing concurrent misses so only one loads, adding jitter to TTLs, and refreshing hot keys early. A hot key is one
key receiving so much traffic that its cache node saturates; handle it with a local in-process cache, replicating
the key across nodes, or splitting it into several keys.

*Follow-ups:* how do you find hot keys (Redis `--hotkeys`, sampling key access in the client, or cache-node metrics).

### Q: LRU vs LFU eviction?

LRU evicts the entry unused for the longest time; it is simple, adapts quickly and suits most workloads, but a single
large scan can push out everything useful. LFU evicts the least frequently used entry; it keeps long-term popular items
but adapts slowly when popularity shifts unless counts decay over time.

*Follow-ups:* implement LRU in O(1) (a hash map plus a doubly linked list, which is what `OrderedDict` provides; see
LeetCode 146).

## Gotchas

* Caching without a TTL turns any missed invalidation into permanent stale data.
* Caching per-user data in a shared CDN cache leaks it; mark it `private`.
* A cache that the system cannot run without (cold start after a restart) is a hidden dependency; plan warm-up.
* Hit ratio is the metric; a cache with a 20% hit ratio may cost more than it saves.

## Where I Used It

[AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) caches GitHub PR diffs in Redis, so retries and
repeated reviews do not refetch them from the GitHub API.

## Related

* [System Design index](README.md)
* Previous: [Scaling and Load Balancing](02_Scaling_and_Load_Balancing.md)
* Next: [Replication, Sharding and IDs](04_Replication_and_Sharding.md)
* [LRU Cache (LeetCode 146)](../../Design/146.LRU_Cache.md) and [OS: Virtual Memory](../OS/09_Virtual_Memory.md) for
  the same eviction policies.

## Sources

Kleppmann, *Designing Data-Intensive Applications*, ch. 3 and 11 (keeping derived data in sync, change data capture).
Alex Xu, *System Design Interview* (vol. 1), ch. 1 (cache tier) and ch. 6 (key-value store). Nishtala et al., "Scaling
Memcache at Facebook" (NSDI 2013), on leases against stale sets and thundering herds. Redis documentation, "Key
eviction".
