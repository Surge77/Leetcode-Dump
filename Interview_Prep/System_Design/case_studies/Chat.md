# Case Study: Chat (1:1 and Groups)

**Subject:** System Design · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Clients keep a **WebSocket** open to a chat server; a **connection registry** (Redis: `user → server`) says where each
online user is connected. Sending a message: the server assigns a **per-conversation sequence number**, persists the
message in a store partitioned by conversation (a wide-column database keyed by `(conversation_id, seq)`), then
pushes it to recipients' servers through pub/sub; offline users get a push notification and **sync** on reconnect by
fetching messages after their last seen sequence number. **Client-generated message ids** make retries idempotent.
Small groups fan out on write; very large channels are read on demand. **Presence** uses heartbeats with expiring
keys.

## Core Idea

```mermaid
sequenceDiagram
    participant A as Alice (WS to server 1)
    participant S1 as Chat server 1
    participant DB as Message store
    participant PS as Pub/sub + registry
    participant S2 as Chat server 2
    participant B as Bob (WS to server 2)
    A->>S1: send {client_msg_id, conv 7, "hi"}
    S1->>DB: next seq for conv 7 = 41; insert (7, 41)
    S1-->>A: ack {client_msg_id, seq 41}
    S1->>PS: where is Bob? -> server 2; publish
    PS->>S2: message (7, 41)
    S2->>B: push over WebSocket
```

## Details

### Worked Sketch 2: Chat (1:1 and groups)

* **Connections**: clients hold WebSockets to chat servers; a connection registry (Redis: `user → server`) tells you where to deliver.
* **Send path**: client → chat server → assign a per-conversation sequence number → persist (assignment and write happen in one transaction per conversation, so seq N is never visible before N-1 commits) (wide-column store keyed by `(conversation_id, seq)`) → look up recipients' servers → push. Offline recipients get a push notification; on reconnect the client fetches messages after its last seen `seq`.
* **Ordering and duplicates**: a per-conversation sequence gives ordering; client-generated message IDs make retries idempotent: a unique key on `(conversation_id, client_msg_id)` makes a retried send return the stored row and its original `seq` instead of inserting a duplicate.
* **Groups**: fan out to members on write for small groups; large channels are read on demand.
* **Presence**: heartbeats with TTL keys; broadcast changes only to contacts who are online.

### Ordering and idempotent sends, checked

```python
class Conversation:
    def __init__(self):
        self.messages, self.next_seq, self.by_client_id = [], 1, {}

    def send(self, client_msg_id, text):
        if client_msg_id in self.by_client_id:          # a retry after a lost ack: return the original
            return self.by_client_id[client_msg_id]
        seq = self.next_seq                              # assigned and stored together (one transaction)
        self.next_seq += 1
        self.messages.append((seq, text))
        self.by_client_id[client_msg_id] = seq
        return seq

    def sync(self, after_seq):
        return [m for m in self.messages if m[0] > after_seq]


conv = Conversation()
assert conv.send("a-1", "hi") == 1
assert conv.send("b-1", "hello") == 2
assert conv.send("a-1", "hi") == 1                       # the client retried: no duplicate message
assert conv.sync(after_seq=1) == [(2, "hello")]          # a reconnecting client fetches what it missed
assert [s for s, _ in conv.messages] == [1, 2]
```

### Estimates

50 M daily users sending 40 messages a day is 2 billion messages a day, about 23,000 per second on average and about
70,000 at peak. At about 100 bytes each, that is 200 GB a day of new messages, roughly 70 TB a year before
replication, which favours a write-optimized, horizontally partitioned store (Cassandra, ScyllaDB, HBase). Concurrent
WebSocket connections are the other scaling axis: at around 50,000-100,000 connections per server, 10 M concurrent
users need on the order of 100-200 servers.

### Group chat and delivery states

* **Fan-out on write** for groups up to a few hundred members: write once, push to each online member's server.
* **Large channels** (thousands of members): members pull recent messages when they open the channel; push only a
  "new activity" signal.
* **Delivery receipts:** sent (server acked), delivered (recipient's device acked), read (recipient opened); each is a
  small event on the same pipeline, batched.
* **End-to-end encryption** (Signal protocol) means the server stores ciphertext and cannot search or moderate
  content; mention it if privacy is a requirement.

## Interview Questions

### Q: What are the functional and non-functional requirements, and what is out of scope?

Functional: 1:1 and group messaging, delivery to online users in real time, offline delivery with sync on reconnect,
message history, online presence, delivery and read receipts. Non-functional: low latency (under about 200 ms
end to end), messages never lost, per-conversation ordering, high availability, support for multiple devices per user.
Out of scope unless asked: voice and video calls, media processing, search.

*Follow-ups:* does ordering need to be global (no, per conversation is enough and far cheaper).

### Q: What do the estimates say dominates: reads, writes, storage or bandwidth?

Writes and persistent connections dominate: tens of thousands of messages per second and millions of concurrent
WebSockets. Storage grows by hundreds of GB a day. Reads are mostly recent messages of open conversations, served from
the newest partitions or a cache. So the store must be write-optimized and partitioned by conversation, and the
connection tier must scale horizontally.

*Follow-ups:* how long to keep history (forever for most products; tier old data to cheaper storage).

### Q: What are the API and the data model?

WebSocket events: `send {client_msg_id, conversation_id, body}`, `ack {client_msg_id, seq}`, `message {conversation_id,
seq, sender, body, sent_at}`, `receipt {conversation_id, seq, type}`. REST: `GET /conversations/{id}/messages?after_seq=`
for sync and history. Data: `messages` partitioned by `conversation_id`, clustered by `seq`; `conversations` and
`members`; per-user `last_read_seq` per conversation; a Redis registry `user → [connection server]`.

*Follow-ups:* why not a single relational table (billions of rows a day; it works with partitioning, but a wide-column
store fits the access pattern of "latest N for a conversation" naturally).

### Q: Walk one request end to end through the high-level design.

Alice's client sends a message with a client-generated id over its WebSocket. Her chat server assigns the next sequence
number for the conversation and persists the message, then acknowledges to Alice with the sequence number. It looks up
Bob's connection server in the registry and publishes the message there; Bob's server pushes it over Bob's WebSocket
and Bob's client acknowledges delivery. If Bob is offline, a notification service sends a push notification, and when
Bob reconnects his client asks for messages after his last seen sequence number.

*Follow-ups:* what if Bob has a phone and a laptop (the registry maps a user to several connections; each device
tracks its own last seen sequence).

### Q: What are the two hardest parts, and how do you handle them?

Reliable, ordered, exactly-once-looking delivery: assign sequence numbers per conversation at persistence time, let
clients retry with the same client message id (deduplicated server-side), and have clients sync by sequence number on
reconnect, so a lost push is repaired by the next fetch. Scaling connections: stateless chat servers holding WebSockets,
a registry to locate users, pub/sub between servers, and graceful draining on deploys so clients reconnect elsewhere.

*Follow-ups:* how do you assign sequence numbers without a bottleneck (one writer per conversation at a time: route a
conversation's sends to one partition owner, or use the store's conditional writes).

## Gotchas

* Timestamps from clients cannot order messages; clocks disagree.
* A push without persistence first loses messages when the recipient's server crashes.
* Presence updates to every contact on every heartbeat is a fan-out storm; send changes only, to online contacts.
* Group membership changes must be ordered with messages, or a removed member keeps receiving.

## Where I Used It

[CollabBoard](https://github.com/Surge77/collabboard) uses the same real-time building blocks: per-room connections,
presence, and sync of shared state through Liveblocks.

## Related

* [System Design index](../README.md)
* [Case Study: Notification System](Notifications.md)
* [Queues, the Outbox Pattern and Dead-Letter Queues](../07_Queues_Outbox_DLQ.md)

## Sources

Alex Xu, *System Design Interview* (vol. 1), ch. 12 (design a chat system). Kleppmann, *Designing Data-Intensive
Applications*, ch. 5 and 11 (ordering, consistent prefix reads, message brokers). Discord engineering blog, "How
Discord Stores Billions of Messages" (2017).
