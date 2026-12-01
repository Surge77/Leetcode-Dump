# Case Study: URL Shortener

**Subject:** System Design · **Status:** Draft · **Asked by:** product

## One-Minute Answer

A URL shortener maps a short code to a long URL and redirects. It is extremely **read-heavy** (about 100 redirects
per creation), and the mapping never changes once created, which makes it ideal for caching. Generate codes by
**base62-encoding a unique 64-bit id** (from a distributed ID generator or pre-allocated id ranges), which gives 7
characters for trillions of codes with no collision checks. Store `code → long_url` in a key-value store sharded by
code, serve redirects through a cache (and a CDN for the hottest links), and send click analytics to a queue so the
redirect path stays fast. Return `301` for cacheable permanent redirects or `302` when every click must be counted.

## Core Idea

```mermaid
flowchart LR
    C["Client"] --> LB["Load balancer"] --> W["Write API: POST /urls"]
    W --> ID["ID generator (ranges / Snowflake)"]
    W --> KV[("KV store: code -> url, sharded by code")]
    C --> R["Redirect service: GET /{code}"]
    R --> Cache[("Redis cache")]
    Cache -. miss .-> KV
    R --> Q["Click events queue"] --> AN["Analytics workers"]
```

## Details

### Worked Sketch 1: URL Shortener

* **Scale**: 100 M new URLs/month (~40 writes/s), 100:1 reads (~4k reads/s, peak 10k). 5 years ≈ 6 B rows × ~500 B ≈ 3 TB.
* **API**: `POST /urls {long_url} → {code}`; `GET /{code}` → `301`/`302` redirect (302 if you want to count clicks).
* **Code**: base62 of a 64-bit ID from a distributed ID generator; 7 chars = 62⁷ ≈ 3.5 × 10¹² codes. Hashing the URL instead needs collision handling.
* **Storage**: key-value table `code → long_url, created, owner`, sharded by `code`.
* **Reads**: cache-aside on `code` (redirects are very hot and immutable, so cache hit rates are high), CDN for the most popular.
* **Deep dives**: custom aliases (uniqueness check), expiry (TTL plus lazy delete), analytics (write a click event to a queue, aggregate asynchronously, never on the redirect path).

### Code generation, checked

```python
import string

ALPHABET = string.digits + string.ascii_lowercase + string.ascii_uppercase      # 62 symbols


def encode(n):
    if n == 0:
        return ALPHABET[0]
    out = []
    while n:
        n, r = divmod(n, 62)
        out.append(ALPHABET[r])
    return "".join(reversed(out))


def decode(code):
    n = 0
    for ch in code:
        n = n * 62 + ALPHABET.index(ch)
    return n


assert encode(125) == "21" and decode("21") == 125
assert all(decode(encode(n)) == n for n in (0, 61, 62, 3_843, 56_800_235_583))
assert 62 ** 7 == 3_521_614_606_208                    # 7 characters: ~3.5 trillion codes
assert len(encode(62 ** 7 - 1)) == 7

writes_per_month = 100_000_000
years = 62 ** 7 / (writes_per_month * 12)
assert years > 2_900                                    # 7 characters last ~2,900 years at this rate
```

Sequential ids make codes guessable (code `abc` is followed by `abd`). If that matters, scramble the id with a
reversible permutation before encoding, or add random characters.

### Alternatives for codes

| Approach | Collisions | Coordination | Notes |
|---|---|---|---|
| Base62 of a counter or Snowflake id | None | An id service or pre-allocated ranges per server | Predictable unless scrambled |
| Hash the long URL (MD5, take 7 chars) | Possible; check and retry | None | Same URL gives the same code (dedup for free) |
| Random 7 characters | Possible; insert with a unique constraint and retry | None | Simple; collision odds stay low while the space is mostly empty |

**Pre-allocated ranges:** each write server asks a coordinator (ZooKeeper or a database row) for a block of 1 million
ids and hands them out locally; a crash just wastes the rest of its block.

## Interview Questions

### Q: What are the functional and non-functional requirements, and what is out of scope?

Functional: create a short code for a long URL (optionally a custom alias and an expiry); redirect a code to its URL;
basic click counts. Non-functional: redirects must be fast (under about 10 ms server time) and highly available; codes
must be unique; created links must never be lost. Out of scope unless asked: user accounts and billing, detailed
analytics dashboards, malicious-link detection.

*Follow-ups:* who should delete expired links (a lazy check on read plus a background sweeper).

### Q: What do the estimates say dominates: reads, writes, storage or bandwidth?

With 100 M new URLs a month, writes are about 40 per second; at 100:1, redirects are about 4,000 per second, peaking
near 10,000. Storage over five years: about 6 billion rows of about 500 bytes, roughly 3 TB, which fits a sharded
key-value store easily. Reads dominate, so the design centres on caching the redirect path.

*Follow-ups:* how much cache (the hottest 20% of URLs serve most traffic; caching a day's hot set is tens of GB).

### Q: What are the API and the data model?

`POST /urls {long_url, custom_alias?, expires_at?} → 201 {code, short_url}` and `GET /{code} → 301 or 302 Location:
long_url`, `404` if unknown or expired. Data: a key-value table `code (key) → long_url, created_at, expires_at,
owner_id`; optionally a reverse index `hash(long_url) → code` to return the same code for repeated URLs.

*Follow-ups:* 301 vs 302 (301 lets browsers and CDNs cache the redirect, cutting load but hiding clicks; 302 sends
every click to you).

### Q: Walk one request end to end through the high-level design.

Redirect: the client requests `/aZ3x9Qk`; the load balancer routes to a stateless redirect server, which checks Redis;
on a hit it returns the redirect immediately; on a miss it reads the key-value store (one shard, chosen by the code),
fills the cache and redirects. It publishes a click event to a queue asynchronously, so analytics never slow the
redirect. Creation: the write server takes the next id from its pre-allocated range, base62-encodes it, writes the row
and returns the short URL.

*Follow-ups:* what if the cache cluster fails (redirects fall back to the store, which must be provisioned to survive
the miss storm, or rate-limited).

### Q: What are the two hardest parts, and how do you handle them?

Unique code generation without a bottleneck: pre-allocated id ranges or Snowflake ids, base62-encoded, so servers
generate codes locally with no collision checks. Hot links: a viral URL gets millions of hits; cache-aside with long
TTLs (mappings are immutable), a CDN in front for the hottest codes, and request coalescing so cache misses do not
stampede the store.

*Follow-ups:* custom aliases (insert with a unique constraint; if taken, return 409).

## Gotchas

* Do not hash-and-truncate without handling collisions.
* Counting clicks synchronously on the redirect path turns the cheapest request into the most expensive one.
* 301 redirects are cached by browsers forever; you cannot change or count them later.
* Validate and scan long URLs; shorteners are popular with phishers.

## Where I Used It

Not used in a project of mine as a production service, though my GitHub has early `url-shortner` experiments. The
patterns here (cache-aside, async event processing) appear in [AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot).

## Related

* [System Design index](../README.md)
* [Replication, Sharding and IDs](../04_Replication_and_Sharding.md)
* [Caching](../03_Caching.md)

## Sources

Alex Xu, *System Design Interview* (vol. 1), ch. 8 (design a URL shortener). Kleppmann, *Designing Data-Intensive
Applications*, ch. 6 (partitioning). RFC 9110 sections 15.4.2 and 15.4.3 (301 and 302).
