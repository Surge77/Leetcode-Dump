# The OSI and TCP/IP Layers

**Subject:** Computer Networks · **Status:** Stub · **Asked by:** service

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### The Layers

| OSI layer | TCP/IP layer | Examples | Unit |
|---|---|---|---|
| 7 Application, 6 Presentation, 5 Session | Application | HTTP, DNS, TLS*, SMTP, SSH | message |
| 4 Transport | Transport | TCP, UDP, QUIC | segment / datagram |
| 3 Network | Internet | IP, ICMP, routing | packet |
| 2 Data link, 1 Physical | Link | Ethernet, Wi-Fi, ARP*, switches | frame / bits |

\*TLS sits between transport and application; ARP maps IP → MAC inside one local network.

### Rapid-fire

| Question | Answer |
|---|---|
| Port numbers | HTTP 80, HTTPS 443, SSH 22, DNS 53, SMTP 25, PostgreSQL 5432, MySQL 3306, Redis 6379 |
| Latency vs bandwidth vs throughput | delay per message / capacity of the pipe / what you actually achieve |

## Interview Questions

### Q: Name the seven OSI layers and the four TCP/IP layers, with one protocol each.

Not answered yet.

### Q: What is encapsulation as data moves down the stack?

Not answered yet.

### Q: Latency vs bandwidth vs throughput?

Not answered yet.

### Q: Common port numbers.

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [Computer Networks index](README.md)
* Next: [Data Link Layer, Switches and ARP](02_Data_Link_and_ARP.md)

## Sources

Kurose and Ross, *Computer Networking: A Top-Down Approach* (8th ed.), ch. 1.
