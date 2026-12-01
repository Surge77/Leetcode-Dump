# Case Study: In-Memory Key-Value Store with TTL

**Subject:** Low-Level Design and Machine Coding · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Build `set(key, value, ttl)`, `get`, `delete` with expiry, and optionally **transactions** (`begin`, `commit`,
`rollback`, nestable). Store entries as value plus an absolute expiry time, and **inject the clock** so expiry is
testable. Expire **lazily** (a `get` of an expired key deletes it and returns nothing) and, for memory, **actively** (a
periodic sweep of a sample of keys, as Redis does). Transactions keep an **undo log** per open transaction: before
changing a key, record its previous state; rollback replays the log backwards, commit merges it into the parent
transaction (or discards it at the top level). Thread safety: one lock, or striped locks by key hash. Extensions: an
LRU size limit and persistence through an append-only log.

## Core Idea

```text
data:  key -> (value, expires_at or none)

begin          -> push an empty undo log
set/delete k   -> if a transaction is open and k not yet logged in it: log (k, old value or ABSENT)
rollback       -> pop the log, restore every logged key, newest first
commit         -> pop the log; merge entries into the parent log if nested
get k          -> if expired: delete and return none (lazy expiry)
```

## Details

### Java solution

```java
import java.util.*;
import java.util.function.LongSupplier;

final class KvStore {
    private record Entry(String value, long expiresAt) {}               // expiresAt = Long.MAX_VALUE: no TTL
    private static final Entry ABSENT = new Entry(null, 0);
    private final Map<String, Entry> data = new HashMap<>();
    private final Deque<Map<String, Entry>> txLogs = new ArrayDeque<>();
    private final LongSupplier clock;

    KvStore(LongSupplier clock) { this.clock = clock; }

    synchronized void set(String key, String value, Long ttlSeconds) {
        remember(key);
        long expires = ttlSeconds == null ? Long.MAX_VALUE : clock.getAsLong() + ttlSeconds;
        data.put(key, new Entry(value, expires));
    }

    synchronized String get(String key) {
        Entry e = data.get(key);
        if (e == null) return null;
        if (e.expiresAt() <= clock.getAsLong()) { data.remove(key); return null; }   // lazy expiry
        return e.value();
    }

    synchronized void delete(String key) { remember(key); data.remove(key); }

    synchronized void begin() { txLogs.push(new HashMap<>()); }

    synchronized void rollback() {
        if (txLogs.isEmpty()) throw new IllegalStateException("no transaction");
        txLogs.pop().forEach((k, old) -> { if (old == ABSENT) data.remove(k); else data.put(k, old); });
    }

    synchronized void commit() {
        if (txLogs.isEmpty()) throw new IllegalStateException("no transaction");
        Map<String, Entry> log = txLogs.pop();
        if (!txLogs.isEmpty()) log.forEach(txLogs.peek()::putIfAbsent);  // nested: the parent keeps the oldest value
    }

    synchronized int sweepExpired() {                                      // active expiry
        long now = clock.getAsLong();
        int before = data.size();
        data.values().removeIf(e -> e.expiresAt() <= now);
        return before - data.size();
    }

    private void remember(String key) {
        if (!txLogs.isEmpty()) txLogs.peek().putIfAbsent(key, data.getOrDefault(key, ABSENT));
    }
}

class Main {
    public static void main(String[] args) {
        long[] now = {0};
        KvStore kv = new KvStore(() -> now[0]);

        kv.set("session", "abc", 10L);
        kv.set("config", "v1", null);
        now[0] = 9;
        assert kv.get("session").equals("abc");
        now[0] = 10;
        assert kv.get("session") == null && kv.get("config").equals("v1");   // expired exactly at its deadline

        kv.begin();
        kv.set("config", "v2", null);
        kv.set("new", "x", null);
        kv.begin();                                                    // nested transaction
        kv.delete("config");
        kv.rollback();                                                 // undo only the inner change
        assert kv.get("config").equals("v2");
        kv.rollback();                                                 // undo the outer changes
        assert kv.get("config").equals("v1") && kv.get("new") == null;

        kv.begin();
        kv.set("a", "1", null);
        kv.begin();
        kv.set("a", "2", null);
        kv.commit();                                                   // inner commit folds into the outer transaction
        kv.rollback();
        assert kv.get("a") == null;                                    // the outer rollback still undoes everything

        kv.set("t1", "x", 5L);
        kv.set("t2", "y", 5L);
        now[0] = 20;
        assert kv.sweepExpired() == 2;
        try { kv.commit(); assert false; } catch (IllegalStateException expected) { }
    }
}
```

### Python solution (original)

Requirements: `set(key, value, ttl=None)`, `get`, `delete`, keys expire; bonus `transactions` (begin / rollback / commit).

```python
import heapq


class KVStore:
    def __init__(self, clock):
        self.clock = clock  # injected, so tests control time
        self.data = {}  # key -> (value, expires_at or None)
        self.expiry = []  # min-heap of (expires_at, key) for active cleanup
        self.txns = []  # stack of {key: previous (value, expiry) or None} undo logs

    def set(self, key, value, ttl=None):
        self._remember(key)
        expires = self.clock() + ttl if ttl else None
        self.data[key] = (value, expires)
        if expires:
            heapq.heappush(self.expiry, (expires, key))

    def get(self, key):
        item = self.data.get(key)
        if item is None or (item[1] is not None and item[1] <= self.clock()):
            self.data.pop(key, None)  # lazy expiry on read
            return None
        return item[0]

    def delete(self, key):
        self._remember(key)
        self.data.pop(key, None)

    def purge(self):  # active expiry: call periodically
        while self.expiry and self.expiry[0][0] <= self.clock():
            expires, key = heapq.heappop(self.expiry)
            if key in self.data and self.data[key][1] == expires:
                del self.data[key]

    def begin(self):
        self.txns.append({})

    def rollback(self):
        for key, old in self.txns.pop().items():
            if old is None:
                self.data.pop(key, None)
            else:
                self.data[key] = old

    def commit(self):
        undo = self.txns.pop()
        if self.txns:  # nested: the outer transaction must still be able to undo these keys
            for key, old in undo.items():
                self.txns[-1].setdefault(key, old)

    def _remember(self, key):
        if self.txns and key not in self.txns[-1]:
            self.txns[-1][key] = self.data.get(key)


now = [0]
kv = KVStore(clock=lambda: now[0])
kv.set("a", 1, ttl=10)
kv.begin(); kv.set("a", 2); kv.rollback()
assert kv.get("a") == 1
now[0] = 11
assert kv.get("a") is None
```

Talking points: lazy vs active expiry (Redis does both), why the clock is injected, the undo-log approach to transactions, thread safety (one lock, or sharded locks by key hash), and an LRU size limit ([146. LRU Cache](../../../Design/146.LRU_Cache.md)).

## Interview Questions

### Q: What are the requirements and core entities?

`set` with an optional TTL, `get`, `delete`, expiry, and transactions with begin, commit and rollback that may nest.
Entities: the store (a map of key to value plus expiry), a clock abstraction, a stack of transaction undo logs, and
optionally an eviction policy and a persistence log. Clarify: value types, whether expired keys must free memory
immediately, and whether transactions must be isolated from other clients.

*Follow-ups:* what if `get` should also refresh the TTL (sliding expiration; a flag on `set` or a separate `touch`).

### Q: Walk through how transactions work.

`begin` pushes a new undo log. Before any write in a transaction, if the key is not yet in the current log, its previous
value (or "absent") is recorded. `rollback` pops the log and restores each recorded key. `commit` pops the log; if
another transaction is still open, entries not already in the parent's log are merged into it, so an outer rollback still
undoes inner committed work. Memory cost is proportional to keys touched, not the store's size.

*Follow-ups:* undo log vs snapshot copy (a snapshot copies the whole map per `begin`; an undo log records only changes).

### Q: Lazy vs active expiry?

Lazy expiry checks the deadline on access and deletes expired keys then: cheap, but keys never read again keep using
memory. Active expiry periodically scans for expired keys: it reclaims memory but costs CPU. Redis combines them: lazy on
every access plus a periodic sampling sweep that repeats while many sampled keys are expired.

*Follow-ups:* why inject the clock (tests can move time deterministically instead of sleeping).

### Q: How would you make it thread-safe and bounded in size?

The simplest is one lock around every operation (as in the Java code). For more throughput, stripe locks by key hash or
use a concurrent map plus per-key atomic operations, but transactions spanning keys then need care. For size bounds, add
an LRU eviction policy (a hash map plus a doubly linked list, as in LeetCode 146) and evict when a capacity is reached.

*Follow-ups:* persistence (append every write to a log file and replay on start; compact periodically into a snapshot).

## Gotchas

* `expiresAt <= now` vs `<`: decide and test the exact boundary.
* Rolling back a key that did not exist before must delete it, not set it to null.
* Nested commit must not drop the outer transaction's ability to roll back.
* `System.currentTimeMillis()` inside the class makes TTL tests sleep and flake.

## Where I Used It

strata, my LSM-tree storage engine, is a durable key-value store. A write-ahead log with group commit makes writes
durable, snapshots give consistent reads, and recovery replays the log, which goes well beyond this exercise. Redis
appears in [AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) as a cache.

## Related

* [LLD index](../README.md)
* [DBMS: Recovery and the Write-Ahead Log](../../DBMS/09_Recovery.md)
* [System Design: Caching](../../System_Design/03_Caching.md)

## Sources

Redis documentation, "EXPIRE" (how Redis expires keys: passive and active) and "Transactions". Gamma et al., *Design
Patterns* (Command and Memento, for undo). The Python version is this repository's original solution, kept unchanged.
