# Case Study: Typeahead Search

**Subject:** System Design · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Typeahead (autocomplete) returns the top few completions for a prefix on every keystroke, so it must answer in tens of
milliseconds at very high request rates. Store queries in a **trie** where each node caches its **top-k completions**
by popularity, so a lookup is just walking the prefix (`O(prefix length)`) and reading the cached list. Build the trie
**offline** from aggregated query logs (popularity with time decay) on a schedule, and ship immutable snapshots to read
servers that hold them in memory; shard by prefix if it does not fit. The client **debounces** keystrokes, caches
responses, and the CDN or browser can cache popular prefixes. Trending topics can be blended in from a short-window
counter.

## Core Idea

```mermaid
flowchart LR
    L["Query logs"] --> AGG["Aggregation job (hourly/daily, decayed counts)"] --> B["Trie builder: top-k per node"]
    B --> SNAP["Snapshot store"] --> RS["Read servers (trie in memory)"]
    C["Client: debounce 100 ms, local cache"] --> CDN["CDN / cache for hot prefixes"] --> RS
```

Writes (new queries) never touch the read path; they flow through logs and the next build.

## Details

### A trie with cached top-k, checked

```python
import heapq


class Node:
    __slots__ = ("children", "top")

    def __init__(self):
        self.children, self.top = {}, []


def build(counts, k=3):
    root = Node()
    for query, freq in counts.items():
        node = root
        for ch in query:
            node = node.children.setdefault(ch, Node())
            node.top.append((freq, query))           # every prefix node sees the queries below it
    stack = [root]
    while stack:                                     # keep only the k best per node
        node = stack.pop()
        node.top = [q for _, q in heapq.nlargest(k, node.top, key=lambda t: (t[0], [-ord(c) for c in t[1]]))]
        stack.extend(node.children.values())
    return root


def suggest(root, prefix):
    node = root
    for ch in prefix:
        node = node.children.get(ch)
        if node is None:
            return []
    return node.top                                  # O(len(prefix)): no subtree walk at query time


counts = {"java": 900, "javascript": 1500, "java interview": 400, "jav": 5, "python": 2000, "pune": 300}
root = build(counts)
assert suggest(root, "jav") == ["javascript", "java", "java interview"]
assert suggest(root, "p") == ["python", "pune"]
assert suggest(root, "x") == []
```

Caching the top-k at every node trades memory (k entries per node) for constant-time answers; without it, each
lookup would have to scan every completion under the prefix.

### Design details

* **Popularity:** counts from query logs with time decay (recent searches weigh more), filtered for offensive or
  private terms before building.
* **Freshness:** rebuild hourly or daily; for breaking trends, blend in a small real-time layer (counts from the last
  few minutes in a streaming job).
* **Scale:** a trie of the top few million queries fits in a few GB; replicate it on every read server. If it does not
  fit, shard by first characters, using measured traffic to balance shards ("s" is far busier than "x").
* **Client side:** debounce (send after about 100 ms without typing), cancel in-flight requests, cache prefix
  results, and pre-fetch longer prefixes from the shorter prefix's response.
* **Personalization:** merge a user's own recent searches on the client or in a separate per-user store.

## Interview Questions

### Q: What are the functional and non-functional requirements, and what is out of scope?

Functional: as the user types, return the top 5-10 completions for the prefix, ranked by popularity, in the user's
language. Non-functional: under about 100 ms end to end, so server time of a few milliseconds; very high read rates;
results may lag new trends by minutes to hours. Out of scope unless asked: the search results page, spelling
correction, full personalization.

*Follow-ups:* should every keystroke hit the server (no: debounce, and cache prefix results on the client).

### Q: What do the estimates say dominates: reads, writes, storage or bandwidth?

With 10 M daily users searching 10 times a day and about 20 characters per search, raw keystrokes would be 2 billion a
day, about 23,000 per second; debouncing and caching cut server requests several-fold, but reads still dominate. Writes
are offline batch jobs. The serving data is small (a few GB for the trie), so each server holds it in memory.

*Follow-ups:* bandwidth (a response is a few hundred bytes; easily cached at the edge).

### Q: What are the API and the data model?

`GET /suggest?q=jav&limit=5&lang=en → ["javascript", "java", ...]`, cacheable for minutes. Offline data: aggregated
`query → decayed frequency` tables. Serving data: an immutable trie snapshot with top-k lists per node, versioned, loaded
by read servers and swapped atomically when a new build arrives.

*Follow-ups:* why immutable snapshots (no locking on the hot read path, and an easy rollback to the previous build).

### Q: Walk one request end to end through the high-level design.

The user types "jav"; the client waits until typing pauses, checks its local cache, then calls `/suggest?q=jav`. A CDN
or edge cache may answer; otherwise a read server walks three trie nodes and returns the cached top-k list. Separately,
the query the user finally submits goes into the logs; the next aggregation and build fold it into the counts, and the
new snapshot is rolled out to read servers.

*Follow-ups:* how do new servers start (download the latest snapshot before joining the load balancer).

### Q: What are the two hardest parts, and how do you handle them?

Latency at scale: precomputed top-k per trie node, in-memory snapshots on every server, client debouncing and caching,
and edge caching for popular prefixes. Freshness versus stability: rebuild on a schedule from decayed counts, blend in
a small real-time trending layer, and filter unsafe or personal terms before they can ever be suggested.

*Follow-ups:* how do you remove a harmful suggestion immediately (a block list checked at serving time, applied before
the next rebuild).

## Gotchas

* Computing completions by scanning a subtree per request does not scale; cache top-k per node.
* Updating the trie in place on every search creates contention on the hot read path.
* Raw counts make yesterday's spikes dominate; use time decay.
* Suggestions can leak private searches if user queries are not aggregated and filtered.

## Where I Used It

Not used in a project yet. The trie itself is a LeetCode staple; see [the Trie notes](../../../Trie/README.md).

## Related

* [System Design index](../README.md)
* [Blob Storage, CDNs and Search](../09_Storage_CDN_Search.md)
* [Caching](../03_Caching.md)

## Sources

Alex Xu, *System Design Interview* (vol. 1), ch. 13 (design a search autocomplete system). Manning, Raghavan and
Schütze, *Introduction to Information Retrieval*, ch. 3 (dictionaries and tolerant retrieval).
