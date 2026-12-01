# Case Study: Notification System

**Subject:** System Design · **Status:** Draft · **Asked by:** product

## One-Minute Answer

A notification system takes events from other services ("order shipped", "drug recall alert") and delivers them over
channels: **push** (APNs, FCM), **SMS**, **email** and **in-app**. Producers publish events to a queue instead of
calling providers directly. A notification service applies **user preferences** (opted-out channels, quiet hours),
**templates and localization**, **deduplication** (an idempotency key per notification) and **rate caps** per user,
then puts per-channel jobs on separate queues so a slow email provider cannot delay push. Channel workers call
third-party providers with retries, backoff and fallback providers, record delivery status, and dead-letter what keeps
failing. Events originate from a **transactional outbox**, so a notification is sent if and only if its business change
committed.

## Core Idea

```mermaid
flowchart LR
    S1["Order service (outbox)"] --> Q["Event queue"]
    S2["Alerts service (outbox)"] --> Q
    Q --> NS["Notification service: prefs, template, dedup, rate cap"]
    NS --> PQ["push queue"] --> PW["Push workers"] --> APNs["APNs / FCM"]
    NS --> EQ["email queue"] --> EW["Email workers"] --> ESP["Email provider"]
    NS --> SQ["SMS queue"] --> SW["SMS workers"] --> SMS["SMS provider"]
    PW & EW & SW --> LOG[("Delivery log")]
    PW & EW & SW -->|"repeated failure"| DLQ["Dead-letter queue"]
```

## Details

### Preferences, dedup and caps, checked

```python
prefs = {"asha": {"email", "push"}, "ravi": {"sms"}}          # channels each user allows
sent_keys, delivered, per_user_today = set(), [], {}
DAILY_CAP = 3


def notify(user, event_id, kind, channels, critical=False):
    key = f"{event_id}:{user}"                                 # idempotency: one notification per event per user
    if key in sent_keys:
        return "duplicate"
    allowed = [c for c in channels if c in prefs.get(user, set())]
    if not allowed:
        return "opted-out"
    if not critical and per_user_today.get(user, 0) >= DAILY_CAP:
        return "capped"                                        # marketing waits; critical alerts never do
    sent_keys.add(key)
    per_user_today[user] = per_user_today.get(user, 0) + 1
    delivered.extend((user, c, kind) for c in allowed)
    return "queued"


assert notify("asha", "ord-1", "shipped", ["email", "sms"]) == "queued"
assert notify("asha", "ord-1", "shipped", ["email", "sms"]) == "duplicate"        # retried event, no second email
assert notify("ravi", "promo-1", "sale", ["email"]) == "opted-out"
assert [notify("asha", f"promo-{i}", "sale", ["push"]) for i in range(3)] == ["queued", "queued", "capped"]
assert notify("asha", "recall-9", "drug recall", ["push"], critical=True) == "queued"
assert ("asha", "sms", "shipped") not in delivered                                # asha never allowed SMS
```

### Design details

* **Priorities:** separate queues (or priority lanes) so a two-factor code or a safety alert never waits behind a
  marketing blast.
* **Templates:** stored centrally with variables and per-locale versions; render at send time.
* **Provider failures:** retries with exponential backoff and jitter, circuit breakers per provider, fallback to a
  second SMS or email provider, then the dead-letter queue.
* **Device tokens:** stored per user and device; remove tokens the provider reports as invalid.
* **Scheduling and quiet hours:** delayed jobs for "send at 9 a.m. local time".
* **Tracking:** delivery status (queued, sent, delivered, opened, failed) in a log for support and analytics.

## Interview Questions

### Q: What are the functional and non-functional requirements, and what is out of scope?

Functional: send push, SMS, email and in-app notifications triggered by events or scheduled campaigns; respect user
preferences and opt-outs; templates with localization; delivery tracking. Non-functional: no lost critical
notifications, no duplicates, low latency for transactional messages (seconds), high throughput for campaigns,
resilience to provider outages. Out of scope unless asked: building the push or SMS infrastructure itself (use APNs,
FCM, SMS gateways).

*Follow-ups:* what is "soft real time" here (two-factor codes within seconds; a weekly digest can take hours).

### Q: What do the estimates say dominates: reads, writes, storage or bandwidth?

Suppose 10 M push, 1 M SMS and 5 M emails a day: about 115 push, 12 SMS and 58 emails per second on average, but
campaigns create bursts of millions within minutes, so queue buffering and worker scaling dominate. Provider rate limits
and cost (SMS is expensive) are real constraints. Storage is the delivery log: about 16 M rows a day.

*Follow-ups:* how do you send a campaign to 50 M users (batch the audience, enqueue gradually, respect provider rate
limits, and let workers scale out).

### Q: What are the API and the data model?

Internal API or event: `notify {event_id, user_id(s), type, data, priority, channels?}`. Admin API for templates and
campaigns. Data: `user_preferences(user_id, channel, enabled, quiet_hours)`, `devices(user_id, platform, token)`,
`templates(type, locale, channel, body)`, `notifications(id, user_id, type, idempotency_key UNIQUE, status,
created_at)`, `delivery_attempts(notification_id, channel, provider, status, error)`.

*Follow-ups:* where does the idempotency key come from (event id plus user id, generated by the producer).

### Q: Walk one request end to end through the high-level design.

The order service commits "order shipped" together with an outbox row; a relay publishes it to the event queue. The
notification service consumes it, loads the user's preferences and devices, checks the idempotency key and caps,
renders the template in the user's language, and enqueues a push job and an email job. Push workers call FCM and APNs,
email workers call the email provider; each records the result, retries transient failures with backoff, and sends
persistent failures to the dead-letter queue.

*Follow-ups:* what if the user has no app installed (fall back to email or SMS by preference order).

### Q: What are the two hardest parts, and how do you handle them?

Exactly-once-looking delivery: producers publish through an outbox (no lost events), the notification service
deduplicates on an idempotency key stored under a unique constraint (no duplicate sends on redelivery), and channel
workers make provider calls idempotent where providers allow it. Provider unreliability and limits: per-channel queues,
retries with backoff, circuit breakers and fallback providers, and rate limiting to stay within provider quotas.

*Follow-ups:* how do you test duplicate safety (drills that replay events and kill workers mid-send, then count sends).

## Gotchas

* Calling the SMS provider synchronously inside the order transaction couples checkout to a third party's uptime.
* Retries without an idempotency key send the same OTP or alert several times.
* One queue for every channel lets a slow email provider delay push.
* Ignoring opt-outs is a legal problem, not just a UX one.

## Where I Used It

The Dream Monks drug-alert notifications (my internship) follow this design. A PostgreSQL trigger writes an outbox row
with each alert, claim and replay functions feed a worker, and delivery goes through Novu, which handles channels and
templates. Drills covering outage, retry and replay produced no duplicate notifications, across 168 tests.

## Related

* [System Design index](../README.md)
* [Queues, the Outbox Pattern and Dead-Letter Queues](../07_Queues_Outbox_DLQ.md)
* [Reliability: Timeouts, Retries, Circuit Breakers, Rate Limits](../08_Reliability_and_Rate_Limiting.md)

## Sources

Alex Xu, *System Design Interview* (vol. 1), ch. 10 (design a notification system). Chris Richardson, *Microservices
Patterns*, ch. 3 (transactional outbox, idempotent consumers). Firebase Cloud Messaging and Apple Push Notification
service documentation (device tokens, error handling).
