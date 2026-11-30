# CAP, Consistency Models and Consensus

**Subject:** System Design · **Status:** Stub · **Asked by:** product

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Concepts Interviewers Probe

* **CAP**: during a network partition you choose consistency (refuse some requests) or availability (serve possibly stale data). **PACELC** adds: even without a partition, you trade latency against consistency.
* **Consistency levels**: strong, read-your-writes, monotonic reads, eventual. Pick the weakest the feature tolerates: likes can be eventual, payments can't.

## Interview Questions

### Q: State CAP and PACELC.

Not answered yet.

### Q: Strong vs eventual vs read-your-writes consistency, with a feature that needs each.

Not answered yet.

### Q: How does a quorum (R + W > N) give consistency?

Not answered yet.

### Q: What problem do Raft and Paxos solve, and how does leader election work?

Not answered yet.

### Q: What is a CRDT, and when is it enough instead of consensus?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Candidates: Uptick (2-of-3 quorum across probe regions) and [CollabBoard](https://github.com/Surge77/collabboard) (CRDT sync).

## Related

* [System Design index](README.md)
* Previous: [Consistent Hashing](05_Consistent_Hashing.md)
* Next: [Queues, the Outbox Pattern and Dead-Letter Queues](07_Queues_Outbox_DLQ.md)

## Sources

Martin Kleppmann, *Designing Data-Intensive Applications*, ch. 9; Alex Xu, *System Design Interview* (vols. 1 and 2).
