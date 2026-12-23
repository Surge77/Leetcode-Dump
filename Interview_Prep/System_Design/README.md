# System Design

For SDE-1/SDE-2 rounds: a repeatable 45-minute structure, the building blocks with their trade-offs, the numbers to estimate with, and worked case studies. Interviewers grade the *reasoning*, not a "correct" diagram.

**Status** is `Stub` (outline, plus any material migrated from the old single page), `Draft` (written in full, not yet reviewed) or `Reviewed` (checked and rewritten in the author's own words). Every note follows [the concept template](../../LeetcodeTemplates/ConceptTemplate.md).

## Topics

| # | Topic | Status | Asked by |
|---|---|---|---|
| 01 | [Approach and Back-of-the-Envelope Estimation](01_Approach_and_Estimation.md) | Draft | both |
| 02 | [Scaling and Load Balancing](02_Scaling_and_Load_Balancing.md) | Draft | both |
| 03 | [Caching](03_Caching.md) | Draft | both |
| 04 | [Replication, Sharding and IDs](04_Replication_and_Sharding.md) | Draft | product |
| 05 | [Consistent Hashing](05_Consistent_Hashing.md) | Draft | product |
| 06 | [CAP, Consistency Models and Consensus](06_CAP_Consistency_Consensus.md) | Draft | product |
| 07 | [Queues, the Outbox Pattern and Dead-Letter Queues](07_Queues_Outbox_DLQ.md) | Draft | product |
| 08 | [Reliability: Timeouts, Retries, Circuit Breakers, Rate Limits](08_Reliability_and_Rate_Limiting.md) | Draft | product |
| 09 | [Blob Storage, CDNs and Search](09_Storage_CDN_Search.md) | Draft | product |
| 10 | [Observability](10_Observability.md) | Draft | product |
| 11 | [Microservices and API Design](11_Microservices_and_APIs.md) | Draft | both |
| 12 | [Distributed Transactions, Sagas and Event Sourcing](12_Distributed_Transactions_and_Events.md) | Draft | product |
| 13 | [Bloom Filters](13_Bloom_Filters.md) | Draft | product |

## Case Studies

| Case study | Status |
|---|---|
| [URL Shortener](case_studies/URL_Shortener.md) | Draft |
| [Chat (1:1 and Groups)](case_studies/Chat.md) | Draft |
| [Rate Limiter](case_studies/Rate_Limiter.md) | Draft |
| [News Feed](case_studies/News_Feed.md) | Draft |
| [Notification System](case_studies/Notifications.md) | Draft |
| [Typeahead Search](case_studies/Typeahead.md) | Draft |
| [Payments and a Ledger](case_studies/Payments.md) | Draft |
| [Collaborative Editor](case_studies/Collaborative_Editor.md) | Draft |
| [Video Streaming (YouTube-Style)](case_studies/Video_Streaming.md) | Draft |

## How to Practice

* Say each sketch aloud with a 45-minute timer, drawing boxes on paper.
* For every component you add, state the trade-off you're making ("cache-aside, so a write must invalidate the key").
* Your own projects are design stories too; see [Projects.md](../Projects.md). Uptick's quorum probing and incident model and Citewise's retrieval pipeline are real design decisions you can defend.
