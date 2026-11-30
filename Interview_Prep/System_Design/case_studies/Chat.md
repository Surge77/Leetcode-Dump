# Case Study: Chat (1:1 and Groups)

**Subject:** System Design · **Status:** Stub · **Asked by:** product

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Worked Sketch 2: Chat (1:1 and groups)

* **Connections**: clients hold WebSockets to chat servers; a connection registry (Redis: `user → server`) tells you where to deliver.
* **Send path**: client → chat server → assign a per-conversation sequence number → persist (assignment and write happen in one transaction per conversation, so seq N is never visible before N-1 commits) (wide-column store keyed by `(conversation_id, seq)`) → look up recipients' servers → push. Offline recipients get a push notification; on reconnect the client fetches messages after its last seen `seq`.
* **Ordering and duplicates**: a per-conversation sequence gives ordering; client-generated message IDs make retries idempotent: a unique key on `(conversation_id, client_msg_id)` makes a retried send return the stored row and its original `seq` instead of inserting a duplicate.
* **Groups**: fan out to members on write for small groups; large channels are read on demand.
* **Presence**: heartbeats with TTL keys; broadcast changes only to contacts who are online.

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
