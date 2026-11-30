# Caching

**Subject:** System Design · **Status:** Stub · **Asked by:** both

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Building Blocks and Their Trade-offs

* **Cache** (Redis, Memcached): cache-aside (app reads the cache, on a miss reads the DB and fills the cache) is the default. Choices: TTL, LRU eviction, write-through vs write-back, invalidation on write. Failure modes: **stampede** (many misses at once → request coalescing, jittered TTLs) and **hot keys** (→ local cache, replicate the key).

## Interview Questions

### Q: Cache-aside vs read-through vs write-through vs write-back?

Not answered yet.

### Q: How do you invalidate a cache on write?

Not answered yet.

### Q: What are a cache stampede and a hot key, and how do you handle each?

Not answered yet.

### Q: LRU vs LFU eviction?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Candidate: [AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) (Redis diff caching).

## Related

* [System Design index](README.md)
* Previous: [Scaling and Load Balancing](02_Scaling_and_Load_Balancing.md)
* Next: [Replication, Sharding and IDs](04_Replication_and_Sharding.md)

## Sources

Martin Kleppmann, *Designing Data-Intensive Applications*, ch. 3; Alex Xu, *System Design Interview* (vols. 1 and 2).
