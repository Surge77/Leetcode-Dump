# CAP, Consistency Models and Consensus

**Subject:** System Design · **Status:** Draft · **Asked by:** product

## One-Minute Answer

**CAP**: when a network partition separates replicas, a system must choose **consistency** (refuse or delay some
requests so nobody reads stale data) or **availability** (answer everything, possibly with stale data). **PACELC**
adds that even without a partition you trade **latency** against consistency. Consistency models run from strong to
weak: **linearizable** (behaves like one copy), **sequential**, **causal**, **read-your-writes**, **monotonic reads**,
**eventual** (replicas converge if writes stop); pick the weakest the feature tolerates. Getting several machines to
agree on one value despite failures is **consensus**; **Raft** and **Paxos** solve it with a leader and majority
quorums, so a cluster of `2f + 1` nodes survives `f` failures. **CRDTs** avoid consensus for data types whose
concurrent updates can always be merged.

## Core Idea

| Feature | Weakest acceptable model | Why |
|---|---|---|
| Like counts, view counts | Eventual | A few seconds of disagreement harms nobody |
| Your own profile edit | Read-your-writes | You must see your change; others can wait |
| Chat messages in a thread | Causal | A reply must never appear before its question |
| Account balance, stock levels, unique usernames | Linearizable (or serializable transactions) | Two people must not both get the last item |
| Leader election, locks, configuration | Consensus | Exactly one leader, even during failures |

## Details

### Concepts Interviewers Probe

* **CAP**: during a network partition you choose consistency (refuse some requests) or availability (serve possibly stale data). **PACELC** adds: even without a partition, you trade latency against consistency.
* **Consistency levels**: strong, read-your-writes, monotonic reads, eventual. Pick the weakest the feature tolerates: likes can be eventual, payments can't.

### Majorities, and a CRDT

```python
def tolerated_failures(nodes):
    return (nodes - 1) // 2                     # a majority must survive to elect a leader and commit


assert [tolerated_failures(n) for n in (3, 4, 5, 7)] == [1, 1, 2, 3]   # 4 nodes tolerate no more than 3 do


class GCounter:
    """Grow-only counter CRDT: each replica increments only its own slot; merge takes the max per slot."""

    def __init__(self, replica):
        self.replica, self.counts = replica, {}

    def increment(self, n=1):
        self.counts[self.replica] = self.counts.get(self.replica, 0) + n

    def merge(self, other):
        for r, c in other.counts.items():
            self.counts[r] = max(self.counts.get(r, 0), c)

    def value(self):
        return sum(self.counts.values())


mumbai, delhi = GCounter("mumbai"), GCounter("delhi")
mumbai.increment(3)                              # both sides keep accepting likes during a partition
delhi.increment(5)
mumbai.merge(delhi)
delhi.merge(mumbai)
mumbai.merge(delhi)                              # merging again changes nothing (idempotent)
assert mumbai.value() == delhi.value() == 8      # converged without coordination, no update lost
```

The merge is commutative, associative and idempotent, so replicas can exchange state in any order, any number of times,
and still converge. Counters that also decrement use two G-counters (a PN-counter); collaborative text editors use
sequence CRDTs (Yjs, Automerge).

### Consensus with Raft, in brief

1. **Leader election:** nodes start as followers; if one hears no heartbeat within a randomized timeout, it becomes a
   candidate for a new **term** and asks for votes; a candidate with votes from a majority becomes leader. Randomized
   timeouts make split votes rare.
2. **Log replication:** clients send commands to the leader, which appends them to its log and replicates them; an
   entry is **committed** once a majority has stored it, and is then applied to every node's state machine in order.
3. **Safety:** a node only votes for a candidate whose log is at least as up to date as its own, so a new leader
   always has every committed entry. Terms let nodes reject stale leaders.

Used in etcd (Kubernetes' brain), Consul, CockroachDB, TiKV and Kafka's KRaft. Paxos is the older, harder-to-explain
equivalent (Google's Chubby and Spanner). **Two-phase commit** is *not* consensus-safe: a coordinator crash between
phases blocks participants.

### Why majorities

Any two majorities of the same cluster share at least one node, so a decision made by one majority is always visible
to the next. That is the same overlap argument as `R + W > N` quorums. An even-sized cluster adds cost without adding
fault tolerance, which is why clusters are 3, 5 or 7 nodes.

## Interview Questions

### Q: State CAP and PACELC.

CAP: in a distributed data store, when a network partition occurs, you must choose between consistency
(linearizability: every read sees the latest write) and availability (every request to a live node gets a non-error
answer). Partitions are not optional, so the choice is really CP vs AP during a partition. PACELC: if there is a
Partition, choose Availability or Consistency; Else, choose Latency or Consistency, because synchronous coordination
costs latency even when the network is healthy.

*Follow-ups:* classify systems (ZooKeeper and etcd: PC/EC; Cassandra by default: PA/EL; DynamoDB with strongly
consistent reads: PC/EC for those reads).

### Q: Strong vs eventual vs read-your-writes consistency, with a feature that needs each.

Strong (linearizable) consistency makes every read return the latest committed write, as if there were one copy:
needed for inventory, balances and unique usernames. Eventual consistency only promises replicas converge if writes
stop: fine for like counts and view counts. Read-your-writes guarantees a user sees their own updates, while others
may see them later: needed for profile edits and posted comments.

*Follow-ups:* what is causal consistency (operations that are causally related are seen in the same order by
everyone; concurrent ones may differ).

### Q: How does a quorum (R + W > N) give consistency?

With N replicas, a write is acknowledged once W of them store it and a read asks R of them. If R + W > N, every read
set overlaps every write set in at least one replica, so the read sees the latest acknowledged write and returns the
newest version by timestamp or version number. N = 3, W = 2, R = 2 tolerates one slow or failed replica for both
reads and writes.

*Follow-ups:* does a quorum give linearizability (not by itself: concurrent writes, sloppy quorums and read repair
timing can still produce anomalies).

### Q: What problem do Raft and Paxos solve, and how does leader election work?

They make a group of machines agree on a sequence of values (a replicated log) even if some crash or messages are
delayed, so the group behaves like one reliable machine. In Raft, followers that miss heartbeats for a randomized
timeout become candidates, increment the term and request votes; a candidate with a majority leads that term and
replicates log entries, which commit once a majority stores them. A majority requirement means a 5-node cluster
survives 2 failures.

*Follow-ups:* why randomized timeouts (so candidates rarely start elections at the same moment and split the vote).

### Q: What is a CRDT, and when is it enough instead of consensus?

A conflict-free replicated data type is designed so concurrent updates on different replicas can always be merged
automatically into the same result, with a merge that is commutative, associative and idempotent. Examples: counters,
sets, and sequence types for collaborative text. CRDTs are enough when every concurrent update can be merged without
violating an invariant; they are not enough when the rule is "at most one" (the last seat, a unique username), which
needs coordination.

*Follow-ups:* CRDT vs operational transformation (OT, used by Google Docs, transforms concurrent operations against
each other through a central server; CRDTs need no central server).

## Gotchas

* CAP's C is linearizability, not ACID's consistency.
* "We chose AP" does not mean no consistency at all; it means bounded staleness during partitions.
* Even-sized consensus clusters tolerate no more failures than one node fewer.
* Two-phase commit is atomic commitment, not fault-tolerant consensus.

## Where I Used It

* [CollabBoard](https://github.com/Surge77/collabboard) uses CRDT-based sync (Liveblocks/Yjs). When two people move the
  same shape at once, their edits merge without a central lock.
* Uptick, my uptime monitor, uses a 2-of-3 quorum across probe regions before declaring an incident. A single
  region's network problem cannot raise a false alarm.

## Related

* [System Design index](README.md)
* Previous: [Consistent Hashing](05_Consistent_Hashing.md)
* Next: [Queues, the Outbox Pattern and Dead-Letter Queues](07_Queues_Outbox_DLQ.md)
* [DBMS: NoSQL and the CAP Theorem](../DBMS/11_NoSQL_and_CAP.md) and [Case Study: Collaborative
  Editor](case_studies/Collaborative_Editor.md)

## Sources

Kleppmann, *Designing Data-Intensive Applications*, ch. 5 (replication lag guarantees) and ch. 9 (consistency and
consensus: linearizability, CAP, ordering, total order broadcast, two-phase commit). Ongaro and Ousterhout, "In Search
of an Understandable Consensus Algorithm" (Raft, USENIX ATC 2014). Abadi, "Consistency Tradeoffs in Modern Distributed
Database System Design" (PACELC, IEEE Computer 2012). Shapiro et al., "Conflict-free Replicated Data Types" (2011).
