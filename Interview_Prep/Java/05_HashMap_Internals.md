# HashMap and ConcurrentHashMap Internals

**Subject:** Core Java · **Status:** Draft · **Asked by:** both

## One-Minute Answer

A `HashMap` is an array of **buckets**. To store a key it computes `key.hashCode()`, **spreads** the bits
(`h ^ (h >>> 16)`) and picks the bucket `hash & (capacity - 1)`, which is why the capacity is always a power of two
(default 16). Keys that land in the same bucket (a **collision**) are chained in a linked list, and lookup walks it
comparing hashes and then `equals`. When a bucket's chain reaches 8 entries (and the table has at least 64 buckets),
Java 8+ converts it to a **red-black tree**, so the worst case is O(log n) instead of O(n). When the number of entries
exceeds **capacity x load factor** (0.75), the table **doubles** and entries are redistributed. `HashMap` is not
thread-safe; **`ConcurrentHashMap`** allows concurrent reads without locking and locks only the affected bucket on
writes (CAS for empty buckets), with atomic compound operations such as `merge` and `computeIfAbsent`.

## Core Idea

```text
put("asha", 1):  hashCode -> spread -> index = hash & (16 - 1)

 index:  0     1      2       3     ...   15
        [ ]  [ ]  [asha]->[ravi]  [ ]       [meera]
                     (collision: chained; >= 8 nodes -> red-black tree)

size > 16 * 0.75 = 12  ->  resize to 32: each entry stays at index i or moves to i + 16
```

## Details

### The mechanics, checked

```java
import java.util.HashMap;
import java.util.Map;
import java.util.Objects;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

class BadKey {                                        // every instance collides: one bucket for all
    final int id;
    BadKey(int id) { this.id = id; }
    @Override public int hashCode() { return 42; }
    @Override public boolean equals(Object o) { return o instanceof BadKey && ((BadKey) o).id == id; }
}

class MutableKey {
    int id;
    MutableKey(int id) { this.id = id; }
    @Override public int hashCode() { return Objects.hash(id); }
    @Override public boolean equals(Object o) { return o instanceof MutableKey && ((MutableKey) o).id == id; }
}

class Main {
    static int spread(int h) { return h ^ (h >>> 16); }           // what HashMap.hash() does

    public static void main(String[] args) throws Exception {
        int capacity = 16;
        int h = "asha".hashCode();
        int index = spread(h) & (capacity - 1);
        assert index == Math.floorMod(spread(h), capacity);       // & (n - 1) equals mod n when n is a power of two
        assert (spread(h) & (32 - 1)) == index || (spread(h) & (32 - 1)) == index + 16;   // after a resize

        Map<BadKey, Integer> collisions = new HashMap<>();
        for (int i = 0; i < 1_000; i++) collisions.put(new BadKey(i), i);
        assert collisions.get(new BadKey(777)) == 777;           // still correct (treeified), just slower

        Map<MutableKey, String> map = new HashMap<>();
        MutableKey k = new MutableKey(1);
        map.put(k, "value");
        k.id = 2;                                                 // the key's hash changes after insertion
        assert map.get(k) == null && map.get(new MutableKey(1)) == null;   // lost in the wrong bucket
        assert map.size() == 1;

        Map<String, Integer> counts = new ConcurrentHashMap<>();
        ExecutorService pool = Executors.newFixedThreadPool(8);
        for (int t = 0; t < 8; t++) {
            pool.submit(() -> { for (int i = 0; i < 10_000; i++) counts.merge("hits", 1, Integer::sum); });
        }
        pool.shutdown();
        assert pool.awaitTermination(30, TimeUnit.SECONDS);
        assert counts.get("hits") == 80_000;                      // merge is atomic per key: no lost updates

        Map<String, Integer> plain = new HashMap<>();
        plain.put(null, 0);                                       // HashMap allows one null key
        try {
            counts.put(null, 0);                                  // ConcurrentHashMap does not
            assert false;
        } catch (NullPointerException expected) { }
    }
}
```

### Step by step

* **`put(k, v)`:** compute the spread hash; find the bucket; if empty, place a new node; otherwise walk the chain or
  tree: if a node has the same hash and `equals` the key, replace its value; else append. Then increment the size and
  resize if it exceeds the threshold.
* **`get(k)`:** same hash and bucket, then compare hash first (cheap) and `equals` second.
* **Why spread the hash:** `& (n - 1)` uses only the low bits, so XORing the high 16 bits into the low ones reduces
  collisions for hash codes that differ only in high bits.
* **Resize:** doubling means each entry either stays at index `i` or moves to `i + oldCapacity`, decided by one bit of
  its hash, so no full rehash is needed. Resizing is O(n), but amortized over inserts. Pre-size with
  `new HashMap<>(expected / 0.75 + 1)` when you know the count.
* **Treeification:** a bin becomes a red-black tree at 8 nodes (if capacity is at least 64; otherwise the table resizes
  instead) and turns back into a list at 6. This defends against hash-flooding attacks.

### Thread safety

* A `HashMap` shared between threads without synchronization can lose updates, return stale values, and (in Java 7 and
  earlier) even loop forever during a concurrent resize.
* `Hashtable` and `Collections.synchronizedMap` lock the whole map for every operation: correct but a bottleneck.
* `ConcurrentHashMap` (Java 8+): reads take no lock; an insert into an empty bin uses CAS; an update locks only that
  bin's first node; resizing is done cooperatively by several threads. `size()` is an estimate under concurrency.
  Compound actions must use its atomic methods (`putIfAbsent`, `computeIfAbsent`, `merge`); a `get` followed by a `put`
  is still a race.

## Interview Questions

### Q: How does HashMap work internally?

It is an array of buckets. `put` hashes the key, spreads the hash, and indexes the bucket with `hash & (n - 1)`. A
bucket holds a linked list of nodes (or a red-black tree when it grows to 8). Lookup goes to the bucket and compares
hash and then `equals`. When size exceeds capacity times the load factor (0.75), the array doubles and entries are
split between their old index and old index plus old capacity.

*Follow-ups:* average and worst-case complexity (O(1) average; O(log n) worst case since Java 8 trees, O(n) before).

### Q: What happens on a collision, and what changed in Java 8?

Both entries go in the same bucket, chained in a linked list; lookups compare each node's hash and key. Before Java 8,
many collisions degraded lookups to O(n), which attackers could exploit by sending keys with equal hashes. Java 8
converts long chains (8 or more, with capacity of at least 64) into balanced red-black trees, bounding lookups at
O(log n).

*Follow-ups:* why is the threshold 8 (with a good hash, a chain of 8 is statistically extremely rare, so trees only
appear for bad hash functions or attacks).

### Q: Why must keys be immutable, and why override equals and hashCode together?

The bucket is chosen from the hash code at insertion time; if a field used in `hashCode` changes afterwards, lookups
compute a different bucket and the entry is effectively lost while still occupying memory. And if `equals` is
overridden without `hashCode`, two equal keys get different identity-based hashes, land in different buckets, and the
map treats them as different keys.

*Follow-ups:* what makes `String` a great key (immutable, with a cached hash code).

### Q: HashMap vs Hashtable vs ConcurrentHashMap?

`HashMap` is unsynchronized and allows one `null` key and `null` values. `Hashtable` is the legacy synchronized version
that locks the whole table per call and forbids `null`. `ConcurrentHashMap` is built for concurrency: lock-free reads,
fine-grained per-bin locking and CAS for writes, atomic compound operations, no `null`s (because `null` would be
ambiguous between "absent" and "mapped to null" under concurrency).

*Follow-ups:* is `ConcurrentHashMap` iteration consistent (weakly consistent: it never throws, but may or may not show
concurrent updates).

## Gotchas

* Capacity is rounded up to a power of two; `new HashMap<>(10)` has 16 buckets.
* Iteration order of `HashMap` is not insertion order and can change after a resize.
* `containsKey` then `get` then `put` on a `ConcurrentHashMap` is not atomic; use `compute`/`merge`.
* A poor `hashCode` (returning a constant) keeps results correct but destroys performance.

## Where I Used It

Not used in a project yet as a standalone exercise.

## Related

* [Core Java index](README.md)
* Previous: [The Collections Framework](04_Collections_Framework.md)
* Next: [Generics](06_Generics.md)
* [OOP: Java Specifics](../OOP/08_Java_Specifics.md) for the `equals`/`hashCode` contract.
* [706. Design HashMap](../../Design/706.Design_HashMap.md): a small hash map written by hand.

## Sources

OpenJDK 17 source, `java.util.HashMap` (implementation notes: `hash()`, `TREEIFY_THRESHOLD = 8`,
`UNTREEIFY_THRESHOLD = 6`, `MIN_TREEIFY_CAPACITY = 64`, resize) and `java.util.concurrent.ConcurrentHashMap`
(implementation overview). JEP 180 (handle frequent HashMap collisions with balanced trees). Brian Goetz et al., *Java
Concurrency in Practice*, ch. 5.2 (concurrent collections).
