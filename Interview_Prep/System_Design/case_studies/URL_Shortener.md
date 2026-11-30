# Case Study: URL Shortener

**Subject:** System Design · **Status:** Stub · **Asked by:** product

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Worked Sketch 1: URL Shortener

* **Scale**: 100 M new URLs/month (~40 writes/s), 100:1 reads (~4k reads/s, peak 10k). 5 years ≈ 6 B rows × ~500 B ≈ 3 TB.
* **API**: `POST /urls {long_url} → {code}`; `GET /{code}` → `301`/`302` redirect (302 if you want to count clicks).
* **Code**: base62 of a 64-bit ID from a distributed ID generator; 7 chars = 62⁷ ≈ 3.5 × 10¹² codes. Hashing the URL instead needs collision handling.
* **Storage**: key-value table `code → long_url, created, owner`, sharded by `code`.
* **Reads**: cache-aside on `code` (redirects are very hot and immutable, so cache hit rates are high), CDN for the most popular.
* **Deep dives**: custom aliases (uniqueness check), expiry (TTL plus lazy delete), analytics (write a click event to a queue, aggregate asynchronously, never on the redirect path).

## Interview Questions

### Q: What are the functional and non-functional requirements, and what is out of scope?

Not answered yet.

### Q: What do the estimates say dominates: reads, writes, storage or bandwidth?

Not answered yet.

### Q: What are the API and the data model?

Not answered yet.

### Q: Walk one request end to end through the high-level design.

Not answered yet.

### Q: What are the two hardest parts, and how do you handle them?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [System Design index](../README.md)

## Sources

Martin Kleppmann, *Designing Data-Intensive Applications*, ch. 1-12; Alex Xu, *System Design Interview* (vols. 1 and 2).
