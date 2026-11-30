# Blob Storage, CDNs and Search

**Subject:** System Design · **Status:** Stub · **Asked by:** product

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Building Blocks and Their Trade-offs

* **Object storage + CDN** for blobs (images, video): store metadata in the DB, bytes in S3-like storage, serve through the CDN.

## Interview Questions

### Q: Where do images and videos go, and where does their metadata go?

Not answered yet.

### Q: How does a CDN decide what to cache, and how do you invalidate it?

Not answered yet.

### Q: How does an inverted index power full-text search?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [System Design index](README.md)
* Previous: [Reliability: Timeouts, Retries, Circuit Breakers, Rate Limits](08_Reliability_and_Rate_Limiting.md)
* Next: [Observability](10_Observability.md)

## Sources

Martin Kleppmann, *Designing Data-Intensive Applications*, ch. 3; Alex Xu, *System Design Interview* (vols. 1 and 2).
