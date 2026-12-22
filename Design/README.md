# Design

Build a class whose operations meet stated complexity targets by combining structures (hash map + linked list for LRU, two stacks for a queue). Cue: "design / implement" with O(1) operations.

## Recognise it

* "Design / implement a class" with operations and a complexity target: LRU cache (O(1) get and put), min stack, hit counter, circular queue, file system, frequency stack.

## Core idea

Combine structures so each operation is cheap: a hash map for O(1) lookup plus an ordered structure (doubly linked list, deque, heap, stacks per frequency) for the ordering the operations need. State the invariant each structure maintains.

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way. Each block is one data-structure pair: a lookup or an order, plus the invariant that keeps every operation cheap.

### A. Hash map plus doubly linked list: O(1) lookup and O(1) reordering (LRU Cache)

```python
class Node:
    def __init__(self, key=0, val=0):
        self.key, self.val = key, val
        self.prev = self.next = None


class LRUCache:
    def __init__(self, capacity):
        self.capacity, self.cache = capacity, {}  # (1)
        self.left, self.right = Node(), Node()  # (2)
        self.left.next, self.right.prev = self.right, self.left  # (3)

    def _remove(self, node):  # (4)
        node.prev.next, node.next.prev = node.next, node.prev

    def _push_right(self, node):  # (5)
        last = self.right.prev
        last.next = node
        self.right.prev = node
        node.prev, node.next = last, self.right

    def get(self, key):
        if key not in self.cache:
            return -1
        node = self.cache[key]
        self._remove(node)  # (6)
        self._push_right(node)
        return node.val

    def put(self, key, value):
        if key in self.cache:  # (7)
            self._remove(self.cache[key])
        self.cache[key] = node = Node(key, value)  # (8)
        self._push_right(node)
        if len(self.cache) > self.capacity:  # (9)
            lru = self.left.next  # (10)
            self._remove(lru)
            del self.cache[lru.key]  # (11)


cache = LRUCache(2)
cache.put(1, 1)
cache.put(2, 2)
assert cache.get(1) == 1
cache.put(3, 3)  # evicts key 2
assert cache.get(2) == -1
cache.put(4, 4)  # evicts key 1
assert cache.get(1) == -1 and cache.get(3) == 3 and cache.get(4) == 4
one = LRUCache(1)
one.put(1, 1)
one.put(1, 5)  # an update does not evict
assert one.get(1) == 5
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `cache` maps a key to its **node** | The map finds a key in O(1). It stores the node, not the value, so the node can be moved in the list without searching for it. |
| 2 | Two dummy nodes, `left` and `right`, at the ends of the list | Real nodes always sit between them, so inserting or removing never has to ask "is this the first or the last node?". `left.next` is the least recently used, `right.prev` the most recently used. |
| 3 | Link the two dummies to each other | An empty cache is `left <-> right`. Every real node then has a `prev` and a `next` from the start. |
| 4 | Unlink a node by joining its two neighbours | O(1) because the node knows both neighbours. A singly linked list would need the node before it, which is an O(n) walk. |
| 5 | Insert a node just before the `right` dummy | New and freshly used nodes go to the most-recent end. Four pointers change, and the dummies mean no branch is needed. |
| 6 | `get` takes the node out and puts it back at the most-recent end | A read counts as a use. Without this, the key just read can be the next one evicted. A miss returns `-1` and does not touch the order. |
| 7 | `put` on an existing key: take the old node out first | Otherwise two nodes stay in the list for one key. Later the stale one gets evicted, and `del self.cache[key]` removes the entry of the live node too. |
| 8 | Store a fresh node in the map and put it at the most-recent end | This covers a new key and an update with one piece of code. |
| 9 | Over capacity? | This is checked after the insert, and only a new key can make it true, so a single eviction restores the limit. Testing `len == capacity` before inserting would evict on an update too. |
| 10 | The victim is the node next to the `left` dummy | It is the least recently used, because every use moves a node to the other end. |
| 11 | Delete its entry from the map as well | The node keeps its `key` for exactly this line. Without the key, finding the map entry would mean scanning the map. |

### Trace: capacity 2

| call | list, least to most recently used | returns |
|---|---|---|
| `put(1, 1)` | 1 | |
| `put(2, 2)` | 1, 2 | |
| `get(1)` | 2, 1 | 1 |
| `put(3, 3)` | 2, 1, 3, so 2 is evicted: 1, 3 | |
| `get(2)` | 1, 3 | -1 |
| `put(4, 4)` | 1, 3, 4, so 1 is evicted: 3, 4 | |
| `get(1)` | 3, 4 | -1 |
| `get(3)` | 4, 3 | 3 |

### B. Two stacks make a queue: lazy transfer (Implement Queue using Stacks)

```python
class MyQueue:
    def __init__(self):
        self.inbox, self.outbox = [], []  # (1)

    def push(self, x):
        self.inbox.append(x)  # (2)

    def _refill(self):
        if not self.outbox:  # (3)
            while self.inbox:  # (4)
                self.outbox.append(self.inbox.pop())  # (5)

    def peek(self):
        self._refill()  # (6)
        return self.outbox[-1]

    def pop(self):
        self._refill()
        return self.outbox.pop()

    def empty(self):
        return not self.inbox and not self.outbox  # (7)


q = MyQueue()
q.push(1)
q.push(2)
q.push(3)
assert q.pop() == 1
q.push(4)
assert q.pop() == 2 and q.peek() == 3 and q.pop() == 3 and q.pop() == 4 and q.empty()
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | `inbox` takes new items, `outbox` serves the front | A stack reverses order. Pouring one stack into another reverses it once more, so the oldest item ends up on top of `outbox`. |
| 2 | `push` appends to `inbox` | O(1), with no shuffling at push time. |
| 3 | Refill only when `outbox` is empty | While `outbox` has items its top is already the oldest of all. Pouring `inbox` on top of it would put the newest item on top, and it would come out first. |
| 4 | Pour **all** of `inbox` | Moving only some would leave a newer item above older ones in `inbox`. Everything moves, so the order is reversed as a whole. |
| 5 | Pop from `inbox`, append to `outbox` | The newest item goes in first and ends at the bottom. Each item moves from `inbox` to `outbox` at most once, so the cost is amortised O(1) per operation, although a single `pop` can take O(n). |
| 6 | `peek` and `pop` both refill first | One path for both, so the rule is written once. `peek` only reads; `pop` also removes. |
| 7 | Empty only when both stacks are empty | Testing `outbox` alone reports "empty" while items still wait in `inbox`. |

### Trace

| call | `inbox` | `outbox` (top at the right) | returns |
|---|---|---|---|
| `push` 1, 2, 3 | [1, 2, 3] | [] | |
| `pop` | [] | [3, 2, 1] before the pop, [3, 2] after | 1 |
| `push(4)` | [4] | [3, 2] | |
| `pop` | [4] | [3] | 2 (no refill: `outbox` was not empty) |
| `pop` | [4] | [] | 3 |
| `pop` | [] | [4] before the pop, [] after | 4 |

### C. A time window on a deque: expire from the front (Design Hit Counter, Number of Recent Calls)

```python
from collections import deque


class HitCounter:  # hits in the last 300 seconds: the window is (t - 300, t]
    def __init__(self):
        self.buckets = deque()  # (1)
        self.total = 0  # (2)

    def hit(self, t):
        if self.buckets and self.buckets[-1][0] == t:  # (3)
            self.buckets[-1][1] += 1
        else:
            self.buckets.append([t, 1])
        self.total += 1  # (4)

    def get_hits(self, t):
        while self.buckets and self.buckets[0][0] <= t - 300:  # (5)
            self.total -= self.buckets.popleft()[1]  # (6)
        return self.total  # (7)


counter = HitCounter()
for t in (1, 1, 2, 301):
    counter.hit(t)
assert counter.get_hits(301) == 2  # the two hits at second 1 are out
assert counter.get_hits(302) == 1 and HitCounter().get_hits(5) == 0
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | A deque of `[second, hits in that second]`, oldest on the left | One entry per distinct second, not per hit, so a burst of a million hits in one second is still one entry. Time only moves forward, so the oldest entry is always at the front, and expiry only ever happens there. |
| 2 | `total` is the number of hits inside the window | Kept up to date by adding and subtracting, so `get_hits` never has to sum the buckets. |
| 3 | Same second as the newest bucket: add to it | The comparison with `buckets[-1]` is enough because timestamps never go back. Otherwise a new bucket is appended. |
| 4 | Count the hit in `total` | Both branches add one hit, so the line is written once after them. Inside only one branch it would lose hits. |
| 5 | Expire buckets from the front while they are out of the window | The window is `(t - 300, t]`, so a bucket at exactly `t - 300` is already out: `<=`, not `<`. It is a `while`, not an `if`, because a long gap can expire many buckets at once. |
| 6 | Subtract the whole bucket's count | One subtraction per bucket, however many hits it held. |
| 7 | The answer is `total` | Expiry is done when somebody asks, so `get_hits` is right even for a time at which no hit happened. |

### Trace

| call | `buckets` after | `total` |
|---|---|---|
| `hit(1)` | [[1, 1]] | 1 |
| `hit(1)` | [[1, 2]] | 2 |
| `hit(2)` | [[1, 2], [2, 1]] | 3 |
| `hit(301)` | [[1, 2], [2, 1], [301, 1]] | 4 |
| `get_hits(301)` | bucket 1 is out (`1 <= 301 - 300`), bucket 2 is not: [[2, 1], [301, 1]] | **2** |
| `get_hits(302)` | bucket 2 is out (`2 <= 302 - 300`): [[301, 1]] | **1** |

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| The lookup | A: line 1 | key to node (LRU Cache); value to a set of array positions, with a swap-with-last on delete (Insert Delete GetRandom O(1) - Duplicates allowed) |
| The order structure | A: lines 2-5; B: line 1; C: line 1 | doubly linked list with two dummies (LRU Cache); two stacks (Implement Queue using Stacks); a deque of buckets (Design Hit Counter, Number of Recent Calls); a ring buffer with a head index and a count (Design Circular Queue); frequency mapped to a stack of values (Maximum Frequency Stack) |
| What an operation does to the order | A: lines 6-8; B: lines 3-5 | a read moves the node to the most-recent end; a pop pours one stack into the other, only when needed (Implement Stack using Queues does the pouring in `pop` instead of `push`) |
| What leaves, and when | A: lines 9-11; C: lines 5-6 | the least recently used node when over capacity; every bucket older than the window |
| Extra data stored with each entry | C: line 2 | the running total of a window; `(value, minimum so far)` pairs (Min Stack, where the note stores differences to use O(1) extra space) |
| A tree instead of a list | | Design In-Memory File System: a trie of path parts, each node a directory or a file |

## Pitfalls

* Interviewers often want the LRU built by hand (hash map + doubly linked list with sentinels); know both versions.
* Say the complexity of every operation and what the invariant is.
* Clarify the API edge cases first: capacity 0, updating an existing key, popping from an empty structure.

<!-- generated:ladder -->

### Problems, easiest first (10: 3 easy, 4 medium, 3 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 225 | [Implement Stack using Queues](225.Implement_Stack_using_Queues.md) | Easy | design, queue, stack | A2Z | Re-check |
| 232 | [Implement Queue using Stacks](232.Implement_Queue_using_Stacks.md) | Easy | design, stack, queue | A2Z G169 | Review |
| 933 | [Number of Recent Calls](933.Number_of_Recent_Calls.md) | Easy | design, queue | LC75 | Review |
| 146 | [LRU Cache](146.LRU_Cache.md) | Medium | design, linked-list, hashing | N150 TI150 A2Z G169 | Re-check |
| 155 | [Min Stack](155.Min_Stack.md) | Medium | design, stack | N150 TI150 A2Z G169 | Re-check |
| 362 | [Design Hit Counter](362.Design_Hit_Counter.md) | Medium | design, queue | G169 | Review |
| 622 | [Design Circular Queue](622.Design_Circular_Queue.md) | Medium | design, queue |  | Review |
| 381 | [Insert Delete GetRandom O(1) - Duplicates allowed](381.Insert_Delete_GetRandom_O%281%29_-_Duplicates_allowed.md) | Hard | design, hashing, randomized |  | Review |
| 588 | [Design In-Memory File System](588.Design_In-Memory_File_System.md) | Hard | design, trie | G169 | Review |
| 895 | [Maximum Frequency Stack](895.Maximum_Frequency_Stack.md) | Hard | design, stack, hashing | G169 | Review |

### Same pattern, filed elsewhere (16)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 703 | [Kth Largest Element in a Stream](../Top_K_Elements/703.Kth_Largest_Element_in_a_Stream.md) | Easy | Top K Elements | Review |
| 173 | [Binary Search Tree Iterator](../Trees/173.Binary_Search_Tree_Iterator.md) | Medium | Trees | Review |
| 208 | [Implement Trie (Prefix Tree)](../Trie/208.Implement_Trie_Prefix_Tree.md) | Medium | Trie | Review |
| 211 | [Design Add and Search Words Data Structure](../Trie/211.Design_Add_and_Search_Words_Data_Structure.md) | Medium | Trie | Review |
| 304 | [Range Sum Query 2D - Immutable](../Prefix_Sum/304.Range_Sum_Query_2D_Immutable.md) | Medium | Prefix Sum | Review |
| 307 | [Range Sum Query - Mutable](../Range_Queries/307.Range_Sum_Query_Mutable.md) | Medium | Range Queries | Review |
| 355 | [Design Twitter](../Top_K_Elements/355.Design_Twitter.md) | Medium | Top K Elements | Review |
| 380 | [Insert Delete GetRandom O(1)](../Arrays_and_Hashing/380.Insert_Delete_GetRandom_O%281%29.md) | Medium | Arrays and Hashing | Re-check |
| 528 | [Random Pick with Weight](../Prefix_Sum/528.Random_Pick_with_Weight.md) | Medium | Prefix Sum | Review |
| 901 | [Online Stock Span](../Stack/901.Online_Stock_Span.md) | Medium | Stack | Review |
| 981 | [Time Based Key-Value Store](../Binary_Search/981.Time_Based_Key-Value_Store.md) | Medium | Binary Search | Review |
| 2013 | [Detect Squares](../Math/2013.Detect_Squares.md) | Medium | Math | Review |
| 2336 | [Smallest Number in Infinite Set](../Top_K_Elements/2336.Smallest_Number_in_Infinite_Set.md) | Medium | Top K Elements | Review |
| 295 | [Find Median from Data Stream](../Top_K_Elements/295.Find_Median_from_Data_Stream.md) | Hard | Top K Elements | Review |
| 297 | [Serialize and Deserialize Binary Tree](../Trees/297.Serialize_and_Deserialize_Binary_Tree.md) | Hard | Trees | Review |
| 460 | [LFU Cache](../Stack/460.LFU_Cache.md) | Hard | Stack | Review |

<!-- /generated:ladder -->
