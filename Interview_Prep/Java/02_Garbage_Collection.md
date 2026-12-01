# Garbage Collection

**Subject:** Core Java · **Status:** Draft · **Asked by:** both

## One-Minute Answer

Java frees memory automatically: an object becomes garbage when no chain of references from a **GC root** (local
variables on thread stacks, static fields, active threads, JNI references) reaches it, so unreachable cycles are
collected too. Collectors **mark** reachable objects, then **sweep** or **compact** the rest. Because most objects die
young (the **generational hypothesis**), the heap is split into a **young generation** (eden plus two survivor spaces,
collected often and cheaply by copying live objects) and an **old generation** (long-lived objects, collected rarely).
Collections pause application threads (**stop-the-world**) to some degree; **G1** (the default since Java 9) targets a
pause goal by collecting heap regions with the most garbage first, and **ZGC**/**Shenandoah** do most work concurrently
for sub-millisecond pauses. Java can still "leak" memory: objects that stay reachable but are never used again.

## Core Idea

```text
GC roots: thread stacks, static fields, JNI refs
   |
   v
 [A] ---> [B] ---> [C]          reachable: kept
              \
               -> [D]

 [E] <--> [F]                    a cycle nobody reaches: garbage (no reference counting needed)

Heap:  | eden | S0 | S1 |        old generation         |
         new objects -> survive minor GCs -> promoted after N survivals
```

## Details

### Reachability, simulated with mark and sweep

```java
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

class Main {
    static Set<String> mark(Map<String, List<String>> refs, List<String> roots) {
        Set<String> live = new HashSet<>(roots);
        Deque<String> work = new ArrayDeque<>(roots);
        while (!work.isEmpty()) {                          // trace the object graph from the roots
            for (String next : refs.getOrDefault(work.pop(), List.of())) {
                if (live.add(next)) work.push(next);
            }
        }
        return live;
    }

    public static void main(String[] args) {
        Map<String, List<String>> refs = new HashMap<>();
        refs.put("A", List.of("B"));
        refs.put("B", List.of("C", "D"));
        refs.put("E", List.of("F"));
        refs.put("F", List.of("E"));                       // E and F reference each other
        Set<String> heap = Set.of("A", "B", "C", "D", "E", "F");

        Set<String> live = mark(refs, List.of("A"));       // A is referenced from a local variable (a root)
        Set<String> garbage = new HashSet<>(heap);
        garbage.removeAll(live);                           // sweep: everything not marked
        assert live.equals(Set.of("A", "B", "C", "D"));
        assert garbage.equals(Set.of("E", "F"));           // the unreachable cycle is collected

        // A classic leak: a static cache keeps objects reachable forever.
        Map<Integer, byte[]> cache = new HashMap<>();      // imagine this is a static field
        for (int i = 0; i < 100; i++) cache.put(i, new byte[1024]);
        assert cache.size() == 100;                        // nothing here is garbage, however unused
    }
}
```

### Generational collection

* **Minor GC:** when eden fills, live objects in eden and one survivor space are copied to the other survivor space;
  everything left behind is free at once. Copying is cheap when few objects survive, which is the common case.
* Objects that survive enough minor GCs (an age threshold) are **promoted** to the old generation.
* **Major / full GC:** collects the old generation (and often everything); much more expensive.
* Old-to-young references are tracked with a **card table** (remembered set) so a minor GC need not scan the whole old
  generation.

### Collectors

| Collector | Approach | Pause profile | Use when |
|---|---|---|---|
| Serial | One thread, stop-the-world | Long for big heaps | Tiny heaps, single CPU, containers with 1 core |
| Parallel | Many threads, stop-the-world | Short-ish, focused on throughput | Batch jobs where total throughput matters more than pauses |
| G1 (default) | Heap split into regions; collects regions with the most garbage first; concurrent marking | Predictable, targets `-XX:MaxGCPauseMillis` (200 ms default) | General-purpose services |
| ZGC / Shenandoah | Concurrent marking and relocation using load barriers | Sub-millisecond, independent of heap size | Large heaps, latency-sensitive services |

### Memory leaks and reference types

* Leaks in Java are objects that stay reachable: ever-growing static collections or caches, listeners never
  unregistered, `ThreadLocal` values on pooled threads, inner classes holding a reference to their outer object,
  unclosed resources.
* **Strong** references keep objects alive. **Soft** references are cleared only under memory pressure (memory-sensitive
  caches). **Weak** references do not prevent collection (`WeakHashMap` keys, canonicalizing maps). **Phantom**
  references signal that an object was collected (cleanup, replacing `finalize`).
* Diagnose with heap dumps (`jmap`, `-XX:+HeapDumpOnOutOfMemoryError`), Eclipse MAT, and GC logs (`-Xlog:gc`).

## Interview Questions

### Q: How does the JVM decide an object is garbage?

By reachability, not by counting references: starting from GC roots (local variables in active stack frames, static
fields, live threads, JNI references), the collector marks every object it can reach through references; anything not
marked is garbage. That handles cycles naturally, which reference counting cannot.

*Follow-ups:* does `System.gc()` force a collection (it only requests one; the JVM may ignore it).

### Q: Explain the young and old generations.

Most objects die soon after allocation, so the heap is split by age. New objects go to eden in the young generation;
minor GCs copy the few survivors between two survivor spaces and promote objects that survive several rounds into the
old generation. Minor GCs are frequent and fast because they only touch live young objects; old-generation
collections are rarer and costlier.

*Follow-ups:* what causes premature promotion (survivor spaces too small, so medium-lived objects reach the old
generation and trigger expensive old-generation collections).

### Q: G1 vs ZGC, and what is a stop-the-world pause?

A stop-the-world pause halts all application threads so the collector can work on a consistent heap; long pauses show
up as latency spikes. G1 divides the heap into regions and collects those with the most garbage first, aiming to keep
pauses under a configurable target, with some work done concurrently. ZGC does marking and compaction concurrently with
the application, so pauses stay under a millisecond even with very large heaps, at some throughput and CPU cost.

*Follow-ups:* which is the default (G1, since Java 9).

### Q: Can Java have memory leaks? Give an example.

Yes: the garbage collector frees only unreachable objects, so anything kept reachable but no longer needed leaks.
Examples: a static `Map` used as a cache with no eviction, event listeners never removed, `ThreadLocal` values left on
threads in a pool, or a long-lived collection holding request objects. Fix with bounded caches (LRU, size or time
limits), weak references where appropriate, and removing registrations.

*Follow-ups:* how do you find one (heap dump on OutOfMemoryError, then a dominator tree in a memory analyzer).

## Gotchas

* Setting a reference to `null` only makes an object eligible for collection; it does not free it.
* `finalize()` is deprecated; never rely on it for cleanup.
* A bigger heap means fewer but potentially longer pauses with older collectors.
* Allocation is cheap in Java (a pointer bump in eden); avoiding allocations by hand is rarely worth it.

## Where I Used It

Not used in a project yet.

## Related

* [Core Java index](README.md)
* Previous: [JVM, JDK, JRE and Memory Areas](01_JVM_and_Memory.md)
* Next: [Strings and Immutable Classes](03_Strings_and_Immutability.md)
* [OS: Virtual Memory](../OS/09_Virtual_Memory.md)

## Sources

Oracle, *HotSpot Virtual Machine Garbage Collection Tuning Guide* (Java 17): generations, G1, ZGC. Scott Oaks, *Java
Performance* (2nd ed.), ch. 5-7 (garbage collection and heap memory). Jones, Hosking and Moss, *The Garbage Collection
Handbook* (2nd ed.), ch. 2-3 (mark-sweep, copying, generational collection).
