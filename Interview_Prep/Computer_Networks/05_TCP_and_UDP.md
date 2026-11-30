# TCP and UDP

**Subject:** Computer Networks · **Status:** Stub · **Asked by:** both

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### TCP vs UDP

| | TCP | UDP |
|---|---|---|
| Connection | Handshake first | None |
| Delivery | Reliable, ordered: sequence numbers, ACKs, retransmission | Best effort, may drop or reorder |
| Control | Flow control (receiver window) and congestion control (slow start, AIMD) | None, the app decides |
| Header | 20+ bytes | 8 bytes |
| Use for | Web, APIs, file transfer, databases | DNS, video calls, games, QUIC |

* **Three-way handshake**: `SYN(seq=x)` → `SYN-ACK(seq=y, ack=x+1)` → `ACK(ack=y+1)`. Two messages are not enough because both sides must confirm they can send *and* receive.
* **Teardown**: `FIN → ACK`, `FIN → ACK` (four steps; each direction closes separately). The side that closes first waits in **TIME_WAIT** (2 × MSL) so late packets don't leak into a new connection.
* **Flow control** protects the *receiver* (sliding window). **Congestion control** protects the *network* (congestion window: slow start doubles it every round trip; a loss seen through three duplicate ACKs halves it, while a retransmission timeout drops it to one segment and restarts slow start).
* **Head-of-line blocking**: one lost TCP segment stalls everything behind it. This is why HTTP/3 moved to QUIC, whose streams are independent.

## Interview Questions

### Q: TCP vs UDP, and when to pick each.

Not answered yet.

### Q: Walk through the three-way handshake and the four-way teardown. Why TIME_WAIT?

Not answered yet.

### Q: How does TCP guarantee reliable, ordered delivery?

Not answered yet.

### Q: Stop-and-wait vs Go-Back-N vs Selective Repeat?

Not answered yet.

### Q: Flow control vs congestion control?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [Computer Networks index](README.md)
* Previous: [Routing, NAT, DHCP and ICMP](04_Routing_NAT_DHCP_ICMP.md)
* Next: [TCP Congestion Control](06_Congestion_Control.md)

## Sources

Kurose and Ross, *Computer Networking: A Top-Down Approach* (8th ed.), ch. 3.
