# DNS

**Subject:** Computer Networks · **Status:** Stub · **Asked by:** both

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Rapid-fire

| Question | Answer |
|---|---|
| Why is DNS on UDP? | One small request and answer; a handshake would double the latency |

### DNS

* Record types: `A`/`AAAA` (IP), `CNAME` (alias to another name), `MX` (mail), `TXT` (verification, SPF), `NS` (authoritative servers).
* Mostly UDP port 53; TCP for large answers and zone transfers.
* DNS-based load balancing returns different IPs per query; GeoDNS answers by the client's location. TTL trades freshness for fewer lookups.

## Interview Questions

### Q: Walk through resolving example.com from an empty cache.

Not answered yet.

### Q: Recursive vs iterative queries?

Not answered yet.

### Q: A, AAAA, CNAME, MX, NS and TXT records.

Not answered yet.

### Q: Why is DNS mostly on UDP, and when does it use TCP?

Not answered yet.

### Q: How do TTLs and caching trade freshness for speed?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [Computer Networks index](README.md)
* Previous: [TCP Congestion Control](06_Congestion_Control.md)
* Next: [HTTP, REST and Real-Time Transports](08_HTTP_and_REST.md)

## Sources

Kurose and Ross, *Computer Networking: A Top-Down Approach* (8th ed.), ch. 2.4.
