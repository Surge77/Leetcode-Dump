# Case Study: Collaborative Editor

**Subject:** System Design · **Status:** Draft · **Asked by:** product

## One-Minute Answer

In a collaborative editor (Google Docs, Figma, a shared whiteboard) several people edit the same document at once and
must all end up seeing the same result, with their own edits appearing instantly. Each client applies its edit
locally (**optimistic UI**) and sends it over a **WebSocket** to a server that owns the document session. Concurrent
edits are reconciled with **operational transformation (OT)**, which adjusts each operation against concurrent ones
through a central server (Google Docs), or with **CRDTs**, data types whose concurrent updates always merge to the same
state without a central arbiter (Figma-style systems, Yjs, Automerge, Liveblocks). The server keeps an ordered
operation log plus periodic **snapshots**, broadcasts operations and **presence** (cursors, selections) to everyone in
the document, and lets reconnecting clients catch up from their last known version.

## Core Idea

```mermaid
sequenceDiagram
    participant A as Client A
    participant S as Document session server
    participant B as Client B
    A->>A: apply "insert X at 0" locally
    B->>B: apply "insert Y at 3" locally
    A->>S: op v12: insert X at 0
    B->>S: op v12: insert Y at 3
    S->>S: order A's op first; transform B's against it -> insert Y at 4
    S-->>B: A's op (B transforms it against its pending op)
    S-->>A: B's op transformed: insert Y at 4
    Note over A,B: both documents converge
```

## Details

### Convergence with operational transformation, checked

```python
def apply(doc, op):
    kind, pos, text = op
    if kind == "ins":
        return doc[:pos] + text + doc[pos:]
    return doc[:pos] + doc[pos + len(text):]                          # "del": remove text at pos


def transform(op, against, op_wins_ties):
    """Shift `op` so it applies after `against` (insert/insert case)."""
    kind, pos, text = op
    _, apos, atext = against
    if apos < pos or (apos == pos and not op_wins_ties):
        return (kind, pos + len(atext), text)
    return op


doc = "cat"
a = ("ins", 0, "the ")                                                # Alice prefixes
b = ("ins", 3, "s")                                                   # Bob pluralizes, concurrently

naive_alice = apply(apply(doc, a), b)                                 # applying Bob's op unchanged on Alice's side
assert naive_alice == "thes cat"                                      # diverges: the classic bug

alice = apply(apply(doc, a), transform(b, a, op_wins_ties=False))
bob = apply(apply(doc, b), transform(a, b, op_wins_ties=True))
assert alice == bob == "the cats"                                     # transformed: both converge

# CRDT-style alternative for shapes on a whiteboard: last-writer-wins registers merged per property.
def merge(x, y):
    return {k: max(x.get(k, (0, "", None)), y.get(k, (0, "", None))) for k in x.keys() | y.keys()}


left = {"shape1.x": (5, "asha", 120), "shape1.color": (3, "asha", "red")}         # (lamport time, client, value)
right = {"shape1.x": (6, "ravi", 300), "shape1.color": (2, "ravi", "blue")}
assert merge(left, right) == merge(right, left)                       # same result in either order
assert merge(left, right)["shape1.x"][2] == 300 and merge(left, right)["shape1.color"][2] == "red"
```

### OT vs CRDT

| | Operational transformation | CRDT |
|---|---|---|
| Needs | A central server to order operations | Nothing central: peers can merge in any order |
| Data | Plain document plus an operation log | Extra metadata per element (ids, tombstones) |
| Complexity | Transformation functions for every pair of operation types; easy to get subtly wrong | Correct by construction for its data types; memory overhead |
| Offline / peer-to-peer | Awkward | Natural |
| Used by | Google Docs | Figma (CRDT-inspired), Yjs, Automerge, Liveblocks |

### Architecture details

* **Session affinity:** all clients of one document connect to the same session server (route by document id through
  consistent hashing), which holds the live state in memory and serializes operations.
* **Persistence:** append operations to a log (or a fast store) and snapshot the document every N operations, so
  loading means "latest snapshot + operations since".
* **Presence:** cursors and selections are ephemeral; broadcast them without persisting.
* **Reconnect:** the client sends its last acknowledged version and pending local operations; the server sends what it
  missed and transforms or merges the pending ones.
* **Permissions:** checked on join and on every operation, since a client can send anything over the socket.
* **Undo:** per user, by inverting that user's own operations (transformed against later ones), not a global undo.

## Interview Questions

### Q: What are the functional and non-functional requirements, and what is out of scope?

Functional: several users open and edit the same document at once; everyone sees others' edits within a fraction of a
second; cursors and presence; history and recovery; offline edits sync when back online. Non-functional: local edits
feel instant; all clients converge to the same document; no lost edits; scale to many documents, each with a modest
number of concurrent editors. Out of scope unless asked: comments, rich media, the rendering engine.

*Follow-ups:* how many concurrent editors per document (tens is typical; viewers can be many more and are cheaper).

### Q: What do the estimates say dominates: reads, writes, storage or bandwidth?

Per document, typing produces a few operations per second per active editor, each tiny (tens of bytes), so bandwidth
and storage are small; the challenge is the number of concurrent WebSocket connections and keeping each document's
session on one server. With 1 M concurrently open documents and five clients each, that is 5 M connections, roughly
50-100 session servers. Storage is dominated by operation logs, compacted by snapshots.

*Follow-ups:* what happens to a document with 500 viewers (fan-out of every operation to 500 sockets; batch and
throttle presence updates).

### Q: What are the API and the data model?

WebSocket messages: `join {doc_id, last_version}`, `op {doc_id, base_version, op, client_op_id}`, `ack {client_op_id,
version}`, `remote_op {version, op, author}`, `presence {user, cursor}`. REST for creating, listing and loading
documents. Data: `documents(id, owner, title)`, `snapshots(doc_id, version, content)`, `ops(doc_id, version, op,
author, ts)` with versions increasing per document, plus permissions.

*Follow-ups:* why include the base version in each op (the server needs it to know which concurrent operations to
transform against).

### Q: Walk one request end to end through the high-level design.

Alice types a character: her client applies it locally and sends the operation with its base version to the document's
session server. The server orders it, transforms it against any operations committed since that base version, assigns
the next version, appends it to the log, acknowledges to Alice and broadcasts it to the other clients. Each receiving
client transforms it against its own unacknowledged local operations and applies it. Every N versions the server writes
a snapshot.

*Follow-ups:* what if the session server crashes (clients reconnect, a new server loads the snapshot plus the log, and
clients resend unacknowledged operations, deduplicated by `client_op_id`).

### Q: What are the two hardest parts, and how do you handle them?

Convergence under concurrency: use OT with a single ordering point per document, or a CRDT that merges commutatively,
and test with randomized concurrent edit sequences that every replica ends identical. Real-time scale and failure:
route each document to one session server, keep connections stateless beyond the session, persist operations before
acknowledging, snapshot regularly, and make reconnection plus resend idempotent.

*Follow-ups:* why not lock the paragraph being edited (locks make editing feel slow and break with offline users;
merging is the better experience).

## Gotchas

* Applying remote operations without transforming them against pending local ones causes divergence.
* Last-writer-wins on a whole document loses edits; LWW is acceptable only per small property.
* Wall-clock timestamps cannot order concurrent edits; use version numbers or Lamport clocks.
* Presence traffic can exceed document traffic; throttle it.

## Where I Used It

[CollabBoard](https://github.com/Surge77/collabboard) is a real-time collaborative whiteboard. It has multi-user
presence and conflict-free sync through Liveblocks/Yjs CRDTs, so two people moving the same shape converge without a
lock. It also has OAuth, persistent boards on PostgreSQL, two-client end-to-end tests in Playwright, and an AI copilot
that turns prompts into editable diagrams.

## Related

* [System Design index](../README.md)
* [CAP, Consistency Models and Consensus](../06_CAP_Consistency_Consensus.md) for CRDTs.
* [Case Study: Chat](Chat.md) for the WebSocket and connection-registry side.

## Sources

Ellis and Gibbs, "Concurrency Control in Groupware Systems" (SIGMOD 1989, operational transformation). Shapiro et
al., "Conflict-free Replicated Data Types" (2011). Martin Kleppmann, *Designing Data-Intensive Applications*, ch. 5
(collaborative editing and conflict resolution). Figma engineering blog, "How Figma's multiplayer technology works"
(2019). Yjs documentation.
