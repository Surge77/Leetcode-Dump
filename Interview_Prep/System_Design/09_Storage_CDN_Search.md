# Blob Storage, CDNs and Search

**Subject:** System Design · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Large binary files (images, video, documents) go to **object storage** (S3, GCS, Azure Blob): cheap, durable (eleven
nines), effectively unlimited, accessed by key over HTTP. The database stores only **metadata** and the object's key.
Clients upload directly to storage with a short-lived **pre-signed URL**, so file bytes never pass through your app
servers. Downloads go through a **CDN**, which caches content at edge servers near users: on a hit the edge answers in
milliseconds, on a miss it fetches from the origin and caches it per `Cache-Control`. Content changes are handled with
**versioned file names** rather than purges. Full-text search needs an **inverted index** (term → documents), built
by a search engine such as Elasticsearch or OpenSearch and kept in sync with the database by events.

## Core Idea

```mermaid
sequenceDiagram
    participant C as Client
    participant API as App server
    participant S3 as Object storage
    participant CDN
    C->>API: POST /photos (metadata)
    API-->>C: pre-signed PUT URL (valid 10 min), photo id
    C->>S3: PUT bytes directly
    S3-->>API: event: object created (thumbnails, virus scan)
    C->>CDN: GET /photos/abc123.jpg
    CDN->>S3: on a miss only
```

## Details

### Building Blocks and Their Trade-offs

* **Object storage + CDN** for blobs (images, video): store metadata in the DB, bytes in S3-like storage, serve through the CDN.

### Pre-signed URLs and an inverted index, sketched

```python
import hashlib
import hmac
from collections import defaultdict

SECRET = b"storage-signing-key"


def presign(key, expires_at):
    sig = hmac.new(SECRET, f"PUT\n{key}\n{expires_at}".encode(), hashlib.sha256).hexdigest()
    return f"https://bucket.example.com/{key}?expires={expires_at}&sig={sig}"


def storage_accepts(url, now):
    path, query = url.split("https://bucket.example.com/")[1].split("?")
    params = dict(p.split("=") for p in query.split("&"))
    expected = hmac.new(SECRET, f"PUT\n{path}\n{params['expires']}".encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, params["sig"]) and now < int(params["expires"])


url = presign("photos/abc123.jpg", expires_at=1_000)
assert storage_accepts(url, now=500)
assert not storage_accepts(url, now=1_500)                                   # expired
assert not storage_accepts(url.replace("abc123", "evil"), now=500)           # key tampered with

docs = {1: "cheap flights to goa", 2: "goa beach hotels", 3: "cheap hotels in pune"}
index = defaultdict(set)
for doc_id, text in docs.items():
    for term in text.split():
        index[term].add(doc_id)                                              # term -> posting list


def search(query):
    postings = [index[t] for t in query.split()]
    return sorted(set.intersection(*postings)) if postings else []


assert search("cheap hotels") == [3]
assert search("goa") == [1, 2]
```

A real search engine also tokenizes and stems ("hotels" → "hotel"), stores positions for phrase queries, ranks results
(BM25), and shards the index.

### CDN behaviour worth knowing

* **Pull CDN** (fetch from the origin on a miss) is the norm; **push** CDNs require uploading content ahead of time.
* Caching is controlled by `Cache-Control` from the origin; per-user responses must be `private` or never cached.
* **Invalidation:** purge APIs exist but are slow and global; prefer immutable, content-hashed names
  (`app.3f9a1c.js`) with a one-year `max-age`, and change the name when content changes.
* CDNs also terminate TLS near the user, absorb DDoS traffic, and can run code at the edge.

```python
hit_ratio, edge_ms, origin_ms = 0.95, 20, 300
assert round(hit_ratio * edge_ms + (1 - hit_ratio) * (edge_ms + origin_ms), 6) == 35   # vs 300 ms without a CDN
```

### Storage options at a glance

| Store | Access | Use for |
|---|---|---|
| Object storage (S3) | HTTP by key, whole objects | Media, backups, logs, data lake files |
| Block storage (EBS) | A disk attached to one VM | Database volumes |
| File storage (EFS, NFS) | A shared POSIX file system | Legacy apps that need shared files |
| Database BLOB column | Inside rows | Small files only; large ones bloat backups and caches |

## Interview Questions

### Q: Where do images and videos go, and where does their metadata go?

The bytes go to object storage, which is cheap, durable and scales without limit; the database stores metadata such as
owner, size, content type, dimensions and the storage key. Uploads use pre-signed URLs so clients write straight to
storage; downloads are served through a CDN. A storage event triggers asynchronous work: thumbnails, transcoding into
several resolutions, virus scanning.

*Follow-ups:* how do you handle a 2 GB video upload (multipart upload in chunks, resumable, each part retried
independently).

### Q: How does a CDN decide what to cache, and how do you invalidate it?

The origin's `Cache-Control` and related headers decide whether and for how long a response may be cached, and the
cache key is usually the URL (plus selected headers). To change content, prefer new versioned URLs so caches never
need purging; when you must, call the CDN's purge API for the paths, accepting that it takes time to propagate.

*Follow-ups:* what is cache-busting (adding a version or hash to the asset URL so a new deploy is fetched fresh).

### Q: How does an inverted index power full-text search?

During indexing each document is split into terms (tokenized, lowercased, stemmed) and the index maps every term to
the list of documents containing it, often with positions and frequencies. A query looks up each term's posting list
and intersects or unions them, then ranks matches by relevance (BM25). Lookups cost time proportional to the posting
lists, not to the corpus, so millions of documents are searched in milliseconds.

*Follow-ups:* how do you keep the index in sync with the database (publish change events or use change data capture;
the index is eventually consistent).

## Gotchas

* Storing large files in the database bloats backups, replication and buffer caches.
* Public buckets leak data; keep buckets private and hand out pre-signed URLs.
* `LIKE '%term%'` is not search; it scans every row and cannot rank.
* CDN purges are slow; rely on versioned names.

## Where I Used It

Not used in a project yet for object storage at scale. Citewise, my document Q&A project, uses a related retrieval
idea: hybrid search that merges embedding similarity with BM25 keyword scores, then re-ranks the results.

## Related

* [System Design index](README.md)
* Previous: [Reliability: Timeouts, Retries, Circuit Breakers, Rate Limits](08_Reliability_and_Rate_Limiting.md)
* Next: [Observability](10_Observability.md)
* [Case Study: Typeahead Search](case_studies/Typeahead.md)

## Sources

Alex Xu, *System Design Interview* (vol. 1), ch. 1 (CDN) and vol. 2 ch. 9 (S3-like object storage). Kleppmann,
*Designing Data-Intensive Applications*, ch. 3 (full-text search and fuzzy indexes). AWS documentation, "Sharing
objects with presigned URLs". Manning, Raghavan and Schütze, *Introduction to Information Retrieval*, ch. 1-2
(inverted indexes).
