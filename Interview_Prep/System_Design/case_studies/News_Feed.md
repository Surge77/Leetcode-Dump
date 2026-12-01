# Case Study: News Feed

**Subject:** System Design · **Status:** Draft · **Asked by:** product

## One-Minute Answer

A news feed shows each user recent posts from accounts they follow. The core decision is **fan-out on write** (push:
when someone posts, insert the post id into every follower's precomputed feed in a cache, so reads are a single fast
lookup, but a celebrity with 50 M followers makes one post cost 50 M writes) versus **fan-out on read** (pull: build the
feed at read time by merging the followees' recent posts, cheap writes but slow reads). The standard answer is
**hybrid**: push for ordinary accounts, pull for celebrities, and merge the two at read time. Feeds store only post ids
(hydrated from a post cache), are capped in length, paginated with a cursor, and optionally re-ranked.

## Core Idea

```mermaid
flowchart LR
    P["POST /posts"] --> PS[("Post store")]
    P --> FQ["Fan-out queue"] --> FW["Fan-out workers"]
    FW -->|"normal author: push id"| FC[("Feed cache: user -> [post ids]")]
    R["GET /feed"] --> FC
    R -->|"celebrity followees: pull"| PS
    R --> H["Hydrate ids from post cache, rank, paginate"]
```

## Details

### Concepts Interviewers Probe

* **Fan-out on write vs on read** (feeds): precompute every follower's timeline (fast reads, expensive for celebrities) vs assemble at read time (cheap writes, slow reads). The usual answer is hybrid: push for normal users, pull for accounts with huge follower counts.

### Why hybrid, in numbers

```python
import heapq

followers = {"asha": 300, "ravi": 150, "meera": 500, "celebrity": 50_000_000}
posts_per_day = {"asha": 2, "ravi": 5, "meera": 1, "celebrity": 3}
CELEBRITY = 100_000                                     # above this, do not push


def push_writes(threshold=None):
    return sum(posts_per_day[u] * f for u, f in followers.items() if threshold is None or f < threshold)


assert push_writes() == 150_001_850                     # pure push: one celebrity dominates
assert push_writes(CELEBRITY) == 1_850                  # hybrid: pushed writes for everyone else only

# Read time: merge the precomputed (pushed) feed with the celebrity's recent posts, newest first.
pushed = [(1700000300, "ravi:9"), (1700000100, "asha:4")]          # (timestamp, post id), newest first
celebrity_recent = [(1700000250, "celebrity:77"), (1700000050, "celebrity:76")]
merged = heapq.merge(pushed, celebrity_recent, key=lambda p: -p[0])
assert [pid for _, pid in merged] == ["ravi:9", "celebrity:77", "asha:4", "celebrity:76"]
```

### Design details

* **Feed cache:** Redis list or sorted set per user holding the latest ~500-1,000 post ids; older pages fall back to the
  pull path.
* **Hydration:** fetch post bodies, authors and like counts in batches from their caches (multi-get), never one query
  per post.
* **Pagination:** cursor-based (`?before=<post id or timestamp>`), not offsets, because new posts shift offsets.
* **Ranking:** a simple model of recency, affinity (how often you interact with the author) and engagement, applied to
  candidates gathered by the steps above.
* **Inactive users:** skip pushing to followers who have not logged in for a month; build their feed on demand.
* **Deletes and privacy:** a deleted post is filtered at hydration time rather than removed from millions of feeds.

## Interview Questions

### Q: What are the functional and non-functional requirements, and what is out of scope?

Functional: publish a post; see a feed of posts from followed accounts, newest or ranked first, with pagination; new
posts appear within seconds. Non-functional: feed reads fast (p99 under about 200 ms), highly available, eventual
consistency acceptable (a post can take a few seconds to show up), scales to hundreds of millions of users. Out of
scope unless asked: the ranking model itself, ads, media processing, notifications.

*Follow-ups:* is it acceptable for two devices to show slightly different feeds (yes, eventual consistency is fine
here).

### Q: What do the estimates say dominates: reads, writes, storage or bandwidth?

With 300 M daily users each opening the feed 10 times and posting once every few days, feed reads are about 35,000 per
second against a few thousand posts per second, so reads dominate and must be precomputed or cached. But fan-out
multiplies writes: an average of 200 followers turns 1,000 posts a second into 200,000 feed inserts a second, and one
celebrity post into tens of millions, which is what forces the hybrid design.

*Follow-ups:* feed cache memory (300 M users x 500 ids x 8 bytes ≈ 1.2 TB, before overhead; cap active users only).

### Q: What are the API and the data model?

`POST /posts {text, media_ids}`, `GET /feed?before=<cursor>&limit=20`, `POST /follow/{user_id}`. Data: `posts(id, author_id,
body, created_at)` in a sharded store keyed by post id; `follows(follower_id, followee_id)` with indexes both ways; a
feed cache `feed:{user_id} → sorted set of (post_id, timestamp)`; post and user caches for hydration.

*Follow-ups:* why ids rather than full posts in the feed cache (edits and deletes stay in one place, and memory use is
far lower).

### Q: Walk one request end to end through the high-level design.

Posting: the post is stored, then an event goes to the fan-out queue; workers look up the author's followers in batches
and push the post id into each active follower's feed cache, unless the author is a celebrity. Reading: the feed service
reads the user's cached post ids, fetches recent posts of the celebrities the user follows, merges both by time (or
score), hydrates the top page from the post cache, applies filters such as blocked users and deleted posts, and returns
20 items with a cursor.

*Follow-ups:* what if the feed cache is empty (rebuild it on demand with the pull path, then cache it).

### Q: What are the two hardest parts, and how do you handle them?

The celebrity fan-out problem: push for normal accounts, pull for accounts above a follower threshold, merge at read
time. Keeping reads fast at scale: precomputed id lists in memory, batched hydration from caches, cursor pagination,
and limiting how many celebrity timelines a read must merge.

*Follow-ups:* how fast must a new post appear (seconds; the queue absorbs bursts, and the author sees their own post
immediately by inserting it into their own feed synchronously).

## Gotchas

* Pure push breaks on celebrities; pure pull breaks on read latency.
* Offset pagination on a changing feed shows duplicates and skips.
* Hydrating posts one at a time creates an N+1 query storm.
* Fanning out to inactive users wastes most of the write work.

## Where I Used It

Not used in a project yet.

## Related

* [System Design index](../README.md)
* [Caching](../03_Caching.md)
* [Queues, the Outbox Pattern and Dead-Letter Queues](../07_Queues_Outbox_DLQ.md)

## Sources

Alex Xu, *System Design Interview* (vol. 1), ch. 11 (design a news feed system). Kleppmann, *Designing Data-Intensive
Applications*, ch. 1 (the Twitter home timeline example: fan-out on write vs read, and the hybrid approach).
