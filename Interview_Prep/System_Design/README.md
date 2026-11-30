# System Design

For SDE-1/SDE-2 rounds: a repeatable 45-minute structure, the building blocks with their trade-offs, the numbers to estimate with, and worked case studies. Interviewers grade the *reasoning*, not a "correct" diagram.

**Status** is `Stub` (outline, plus any material migrated from the old single page), `Draft` (written in full, not yet reviewed) or `Reviewed` (checked and rewritten in the author's own words). Every note follows [the concept template](../../LeetcodeTemplates/ConceptTemplate.md).

## Topics

| # | Topic | Status | Asked by |
|---|---|---|---|
| 01 | [Approach and Back-of-the-Envelope Estimation](01_Approach_and_Estimation.md) | Stub | both |
| 02 | [Scaling and Load Balancing](02_Scaling_and_Load_Balancing.md) | Stub | both |
| 03 | [Caching](03_Caching.md) | Stub | both |
| 04 | [Replication, Sharding and IDs](04_Replication_and_Sharding.md) | Stub | product |
| 05 | [Consistent Hashing](05_Consistent_Hashing.md) | Stub | product |
| 06 | [CAP, Consistency Models and Consensus](06_CAP_Consistency_Consensus.md) | Stub | product |
| 07 | [Queues, the Outbox Pattern and Dead-Letter Queues](07_Queues_Outbox_DLQ.md) | Stub | product |
| 08 | [Reliability: Timeouts, Retries, Circuit Breakers, Rate Limits](08_Reliability_and_Rate_Limiting.md) | Stub | product |
| 09 | [Blob Storage, CDNs and Search](09_Storage_CDN_Search.md) | Stub | product |
| 10 | [Observability](10_Observability.md) | Stub | product |

## Case Studies

| Case study | Status |
|---|---|
| [URL Shortener](case_studies/URL_Shortener.md) | Stub |
| [Chat (1:1 and Groups)](case_studies/Chat.md) | Stub |
| [Rate Limiter](case_studies/Rate_Limiter.md) | Stub |
| [News Feed](case_studies/News_Feed.md) | Stub |
| [Notification System](case_studies/Notifications.md) | Stub |
| [Typeahead Search](case_studies/Typeahead.md) | Stub |
| [Payments and a Ledger](case_studies/Payments.md) | Stub |
| [Collaborative Editor](case_studies/Collaborative_Editor.md) | Stub |

## How to Practise

* Say each sketch aloud with a 45-minute timer, drawing boxes on paper.
* For every component you add, state the trade-off you're making ("cache-aside, so a write must invalidate the key").
* Your own projects are design stories too; see [Projects.md](../Projects.md). Uptick's quorum probing and incident model and Citewise's retrieval pipeline are real design decisions you can defend.
