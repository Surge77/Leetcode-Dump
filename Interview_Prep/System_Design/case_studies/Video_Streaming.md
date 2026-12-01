# Case Study: Video Streaming (YouTube-Style)

**Subject:** System Design · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Two very different paths. **Upload:** clients upload the raw file in resumable chunks straight to object storage
(pre-signed URLs); an event starts a **transcoding pipeline** (a DAG of jobs on a worker fleet) that splits the video
into segments of a few seconds and encodes each at several **resolutions and bitrates** (the "bitrate ladder"),
packages them for **HLS/DASH** with manifests, generates thumbnails, and marks the video ready. **Playback:** the player
downloads the manifest, then fetches segments from a **CDN**, using **adaptive bitrate (ABR)** to pick the quality that
fits the current bandwidth and buffer, switching between segments without stalling. Metadata (titles, owners, status)
lives in a database; views and likes go through queues into analytics. Bandwidth and storage dominate cost, so the CDN
and encoding efficiency are the design's centre.

## Core Idea

```mermaid
flowchart LR
    U["Uploader"] -->|"resumable chunks (pre-signed URL)"| RAW[("Object storage: raw")]
    RAW -->|"event"| Q["Job queue"] --> T["Transcoding workers: split, encode 240p..1080p, package HLS/DASH"]
    T --> OUT[("Object storage: segments + manifests")]
    T --> META[("Metadata DB: status = READY")]
    V["Viewer's player"] -->|"manifest, then segments"| CDN["CDN edge"] --> OUT
    V -->|"view events"| K["Event stream"] --> AN["Analytics, counts, recommendations"]
```

## Details

### Adaptive bitrate and storage estimates, checked

```python
LADDER = [(240, 400), (360, 800), (480, 1_400), (720, 2_800), (1080, 5_000)]   # (height, kbps)


def choose_rendition(measured_kbps, buffer_s, safety=0.8, low_buffer_s=5):
    """Throughput-based ABR with a buffer rule: be conservative when the buffer is nearly empty."""
    budget = measured_kbps * (0.5 if buffer_s < low_buffer_s else safety)
    fitting = [r for r in LADDER if r[1] <= budget]
    return fitting[-1][0] if fitting else LADDER[0][0]


assert choose_rendition(8_000, buffer_s=20) == 1080      # fast network, healthy buffer
assert choose_rendition(4_000, buffer_s=20) == 720       # 3,200 kbps budget fits 720p
assert choose_rendition(4_000, buffer_s=2) == 480        # same network, buffer almost empty: step down
assert choose_rendition(300, buffer_s=20) == 240         # never below the lowest rung

minutes_uploaded_per_day = 500_000
bytes_per_minute_all_renditions = sum(kbps for _, kbps in LADDER) * 1000 / 8 * 60
assert round(bytes_per_minute_all_renditions / 1e6) == 78                       # 78 MB stored per minute of video
assert round(minutes_uploaded_per_day * bytes_per_minute_all_renditions / 1e12, 1) == 39.0   # ~39 TB per day, before replication
```

### Design decisions

* **Upload:** chunked, resumable uploads (multipart upload) to object storage; never through API servers. Validate type
  and size; scan content asynchronously.
* **Transcoding:** split the source into segments and encode them in parallel across workers; a DAG handles encoding,
  packaging, thumbnails and captions; retry failed tasks idempotently; mark the video READY only when the minimum
  renditions exist. Popular videos can get more efficient codecs (AV1) later, since encoding cost pays back in bandwidth.
* **Formats:** HLS or DASH split video into 2-10 second segments with a manifest listing renditions, so players can
  switch quality at segment boundaries and CDNs cache segments like ordinary files.
* **Delivery:** CDNs serve almost all traffic; the origin is object storage. Popular content is cached at the edge;
  long-tail videos are served from regional caches or the origin. Pre-position new videos from big channels.
* **Metadata and search:** a relational or wide-column store for video records; a search index for titles and tags;
  view counts aggregated asynchronously (counting every view synchronously on a hot row does not scale).
* **Live streaming** differs: ingest (RTMP/SRT), real-time transcoding, low-latency HLS with short segments.

## Interview Questions

### Q: What are the functional and non-functional requirements, and what is out of scope?

Upload videos, process them into streamable formats, play them smoothly on any device and network, show metadata, and
count views. Non-functional: playback starts fast (under about 2 seconds) and rarely rebuffers, the system handles
huge read traffic and large files, uploads are reliable and resumable, and costs (storage, bandwidth, compute) stay
controlled. Out of scope unless asked: recommendations, comments, live streaming, monetization.

*Follow-ups:* read-to-write ratio (views vastly outnumber uploads; design the read path first).

### Q: What do the estimates say dominates: reads, writes, storage or bandwidth?

Bandwidth: a million concurrent viewers at 3 Mbit/s is 3 Tbit/s, which only CDNs can serve. Storage is next: every
minute of video is stored in five or more renditions (about 78 MB per minute with the ladder above), so 500,000 uploaded
minutes a day add roughly 39 TB a day before replication. Transcoding compute scales with uploads. Metadata is small.

*Follow-ups:* how to cut bandwidth cost (better codecs, per-title encoding ladders, CDN caching, not serving 4K to phones).

### Q: What are the API and the data model?

`POST /videos` returns an id and pre-signed upload URLs for chunks; `POST /videos/{id}/complete` finishes the upload;
`GET /videos/{id}` returns metadata and the manifest URL; `POST /videos/{id}/views` records a view event. Data:
`videos(id, owner, title, status, duration, created_at)`, `renditions(video_id, height, bitrate, manifest_key)`, objects for
raw files and segments, and aggregated `video_stats`.

*Follow-ups:* why is the status field important (players and listings must hide videos until processing finishes).

### Q: Walk one request end to end through the high-level design.

Playback: the client fetches video metadata and the master manifest URL; the player downloads the manifest from the CDN,
measures bandwidth on the first segments, and chooses a rendition; each segment request hits the nearest CDN edge, which
serves it from cache or fetches it from object storage; the player keeps a buffer of upcoming segments and switches
renditions as bandwidth changes. View events go asynchronously to a stream for counting and analytics.

*Follow-ups:* how do you start playback fast (a low first rendition, small initial segments, preconnecting to the CDN).

### Q: What are the two hardest parts, and how do you handle them?

Processing at scale: parallel, segment-level transcoding on a large worker fleet driven by a queue and a DAG, with
idempotent retries and a READY status only when renditions exist. Smooth delivery to millions: HLS/DASH segments cached on
CDNs, adaptive bitrate on the client using throughput and buffer level, and multiple renditions so every network gets a
playable stream.

*Follow-ups:* how would you count views accurately without hot rows (aggregate events in a stream processor and update
counters in batches).

## Gotchas

* Uploading through API servers ties them up for minutes per file.
* Serving video from origin storage without a CDN is a bandwidth and latency failure.
* A single bitrate means stalls on slow networks and wasted bandwidth on fast ones.
* Synchronous view counting on one row per video melts under viral traffic.

## Where I Used It

Not used in a project yet.

## Related

* [System Design index](../README.md)
* [Blob Storage, CDNs and Search](../09_Storage_CDN_Search.md)
* [Queues, the Outbox Pattern and Dead-Letter Queues](../07_Queues_Outbox_DLQ.md)

## Sources

Alex Xu, *System Design Interview* (vol. 1), ch. 14 (design YouTube). Apple, "HTTP Live Streaming" (RFC 8216). MPEG-DASH
(ISO/IEC 23009-1). Netflix Technology Blog, "Per-Title Encode Optimization" (2015).
