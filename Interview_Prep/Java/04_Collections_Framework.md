# The Collections Framework

**Subject:** Core Java · **Status:** Draft · **Asked by:** service

## One-Minute Answer

The collections framework is a set of interfaces with interchangeable implementations. **List** (ordered, duplicates
allowed): `ArrayList` (dynamic array: O(1) index access, O(n) insert in the middle) and `LinkedList` (doubly linked:
O(1) insert at a known node, O(n) index access, poor cache locality). **Set** (no duplicates): `HashSet` (O(1), no
order), `LinkedHashSet` (insertion order), `TreeSet` (sorted, O(log n), a red-black tree). **Map**: `HashMap`,
`LinkedHashMap`, `TreeMap`. **Queue/Deque**: `ArrayDeque` (stack and queue), `PriorityQueue` (binary heap). Sorting
uses **`Comparable`** (the natural order, `compareTo` inside the class) or a **`Comparator`** (any external order).
Ordinary iterators are **fail-fast**: modifying the collection during iteration throws
`ConcurrentModificationException`; concurrent collections are fail-safe or weakly consistent.

## Core Idea

```text
Iterable
 └── Collection
      ├── List   : ArrayList, LinkedList, (Vector, Stack: legacy, synchronized)
      ├── Set    : HashSet, LinkedHashSet, SortedSet/NavigableSet -> TreeSet
      └── Queue  : PriorityQueue, Deque -> ArrayDeque, LinkedList
Map (not a Collection): HashMap, LinkedHashMap, SortedMap/NavigableMap -> TreeMap, (Hashtable: legacy)
```

| Implementation | get / contains | add | Ordered? | Nulls |
|---|---|---|---|---|
| `ArrayList` | O(1) by index, O(n) contains | Amortized O(1) at end | Insertion | Yes |
| `LinkedList` | O(n) | O(1) at ends | Insertion | Yes |
| `HashSet` / `HashMap` | O(1) average | O(1) average | No | One null key |
| `LinkedHashMap` | O(1) | O(1) | Insertion (or access) | One null key |
| `TreeSet` / `TreeMap` | O(log n) | O(log n) | Sorted | No null keys |
| `ArrayDeque` | — | O(1) at both ends | Insertion | No |
| `PriorityQueue` | O(1) peek | O(log n) | Heap order | No |

## Details

### The collections in action

```java
import java.util.*;

record Employee(String name, int salary) implements Comparable<Employee> {
    public int compareTo(Employee o) { return name.compareTo(o.name); }   // natural order: by name
}

class Main {
    public static void main(String[] args) {
        List<Employee> staff = new ArrayList<>(List.of(
            new Employee("Ravi", 90), new Employee("Asha", 150), new Employee("Meera", 160), new Employee("Neha", 90)));

        Collections.sort(staff);                                       // Comparable
        assert staff.get(0).name().equals("Asha");
        staff.sort(Comparator.comparingInt(Employee::salary).reversed()
                             .thenComparing(Employee::name));          // Comparator: salary desc, then name
        assert staff.stream().map(Employee::name).toList().equals(List.of("Meera", "Asha", "Neha", "Ravi"));

        Set<String> seen = new LinkedHashSet<>(List.of("b", "a", "b", "c"));
        assert seen.toString().equals("[b, a, c]");                    // no duplicates, insertion order kept
        TreeMap<Integer, String> bySalary = new TreeMap<>(Map.of(90, "band C", 150, "band B", 200, "band A"));
        assert bySalary.floorEntry(160).getValue().equals("band B");  // navigable: nearest key at or below
        assert bySalary.firstKey() == 90;

        Deque<Integer> stack = new ArrayDeque<>();
        stack.push(1);
        stack.push(2);
        assert stack.pop() == 2;                                       // ArrayDeque as a stack (prefer over Stack)
        PriorityQueue<Integer> minHeap = new PriorityQueue<>(List.of(5, 1, 4));
        assert minHeap.poll() == 1;
        PriorityQueue<Integer> maxHeap = new PriorityQueue<>(Comparator.reverseOrder());
        maxHeap.addAll(List.of(5, 1, 4));
        assert maxHeap.poll() == 5;

        Map<String, Integer> lru = new LinkedHashMap<>(16, 0.75f, true) {            // access order
            protected boolean removeEldestEntry(Map.Entry<String, Integer> e) { return size() > 2; }
        };
        lru.put("a", 1);
        lru.put("b", 2);
        lru.get("a");                                                  // a becomes most recently used
        lru.put("c", 3);                                               // evicts b, the least recently used
        assert lru.keySet().equals(Set.of("a", "c"));

        List<Integer> nums = new ArrayList<>(List.of(1, 2, 3, 4));
        try {
            for (Integer n : nums) if (n == 2) nums.remove(n);        // structural change during iteration
            assert false;
        } catch (ConcurrentModificationException expected) { }         // fail-fast iterator
        nums.removeIf(n -> n % 2 == 0);                                // the safe way
        assert nums.equals(List.of(1, 3));

        List<Integer> fixed = List.of(1, 2);
        try { fixed.add(3); assert false; } catch (UnsupportedOperationException expected) { }   // List.of is immutable
        assert Arrays.asList(1, 2).size() == 2;                        // fixed-size view: set() works, add() does not
    }
}
```

### Choosing quickly

* Default list: `ArrayList`. `LinkedList` rarely wins in practice, even for queues (`ArrayDeque` is faster).
* Unique items, fast lookup: `HashSet`; also need order of insertion: `LinkedHashSet`; sorted or range queries:
  `TreeSet`.
* Key-value: `HashMap`; predictable iteration: `LinkedHashMap`; sorted keys, floor/ceiling: `TreeMap`.
* Stack or queue: `ArrayDeque`; top-k or scheduling by priority: `PriorityQueue`.
* Shared between threads: `ConcurrentHashMap`, `CopyOnWriteArrayList` (many reads, rare writes), `BlockingQueue`
  implementations; not `Collections.synchronizedList` unless you also lock around iteration.

### Comparable vs Comparator

`Comparable<T>` is implemented by the class itself (`compareTo`) and defines one natural order (`String`, `Integer`,
`LocalDate`). `Comparator<T>` is a separate object, so a class can be sorted many ways, including classes you cannot
modify. Build comparators with `Comparator.comparing(...).thenComparing(...).reversed()`. A comparator should be
consistent with `equals`, or sorted sets and maps will treat distinct objects as duplicates.

## Interview Questions

### Q: ArrayList vs LinkedList?

`ArrayList` is backed by an array: O(1) access by index, amortized O(1) append, O(n) insert or remove in the middle
because elements shift, and excellent cache locality. `LinkedList` is a doubly linked list: O(1) insert or remove at the
ends or at an iterator position, but O(n) to reach an index and extra memory per element. In practice `ArrayList` wins
almost always; use `ArrayDeque` for queues.

*Follow-ups:* how does `ArrayList` grow (to about 1.5x its capacity, copying the array).

### Q: HashMap vs TreeMap vs LinkedHashMap?

`HashMap`: average O(1) operations, no ordering. `LinkedHashMap`: a `HashMap` plus a linked list, iterating in
insertion order or, if constructed with access order, least recently used first (an LRU cache base). `TreeMap`: a
red-black tree with O(log n) operations, keys kept sorted, plus navigation methods such as `floorKey`, `ceilingKey` and
`subMap`.

*Follow-ups:* can `TreeMap` have a `null` key (no, with natural ordering, because it must compare keys).

### Q: Comparable vs Comparator?

`Comparable` gives a class its single natural ordering through `compareTo`; `Comparator` defines orderings outside the
class and can be combined. Use `Comparable` for an obvious default (dates, ids) and comparators for everything else,
such as sorting employees by salary descending, then by name.

*Follow-ups:* what must `compareTo` return (negative, zero or positive; never rely on `a - b`, which overflows for large
ints; use `Integer.compare`).

### Q: Fail-fast vs fail-safe iterators?

Fail-fast iterators (`ArrayList`, `HashMap`) track a modification count and throw `ConcurrentModificationException`
if the collection is structurally modified during iteration other than through the iterator itself. Fail-safe or
weakly consistent iterators (`CopyOnWriteArrayList` iterates a snapshot; `ConcurrentHashMap` tolerates concurrent
changes) never throw but may not reflect recent updates.

*Follow-ups:* how do you remove while iterating (`iterator.remove()` or `removeIf`).

## Gotchas

* `List.of` and `Map.of` are immutable and reject nulls; `Arrays.asList` is fixed-size but its elements can be set.
* `list.remove(1)` on a `List<Integer>` removes index 1, not the value 1; use `remove(Integer.valueOf(1))`.
* `Stack` and `Vector` are legacy synchronized classes; use `ArrayDeque` and `ArrayList`.
* Mutating an object's `hashCode` fields while it is in a `HashSet` makes it unfindable.

## Where I Used It

Not used in a project yet as a standalone exercise; the LeetCode notes in this repo use these collections throughout.

## Related

* [Core Java index](README.md)
* Previous: [Strings and Immutable Classes](03_Strings_and_Immutability.md)
* Next: [HashMap and ConcurrentHashMap Internals](05_HashMap_Internals.md)
* [Language Internals](../Language_Internals.md) for the Python equivalents and their costs.

## Sources

Oracle, *The Java Tutorials*, "Collections" trail (interfaces, implementations, algorithms). `java.util` API
documentation for `ArrayList`, `LinkedHashMap` (access order, `removeEldestEntry`), `TreeMap` and `ConcurrentModificationException`.
Bloch, *Effective Java* (3rd ed.), item 14 (consider implementing `Comparable`).
