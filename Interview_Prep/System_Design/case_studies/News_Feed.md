# Case Study: News Feed

**Subject:** System Design · **Status:** Stub · **Asked by:** product

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Concepts Interviewers Probe

* **Fan-out on write vs on read** (feeds): precompute every follower's timeline (fast reads, expensive for celebrities) vs assemble at read time (cheap writes, slow reads). The usual answer is hybrid: push for normal users, pull for accounts with huge follower counts.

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
