# TCP and UDP

**Subject:** Computer Networks · **Status:** Draft · **Asked by:** both

## One-Minute Answer

Both are transport protocols that use **ports** to deliver data to the right process. **UDP** sends independent
datagrams with an 8-byte header and no guarantees: no connection, no ordering, no retransmission. That makes it fast
and lets the application decide what matters (DNS, video calls, games, QUIC). **TCP** gives a reliable, ordered byte
stream over an unreliable network. It opens a connection with a **three-way handshake** (SYN, SYN-ACK, ACK), numbers
every byte with **sequence numbers**, uses **acknowledgements**, **retransmits** after a timeout or three duplicate
ACKs, controls the sending rate with a **receive window** (flow control, protecting the receiver) and a **congestion
window** (congestion control, protecting the network), and closes each direction separately with FIN/ACK, leaving the
closer in **TIME_WAIT**.

## Core Idea

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    C->>S: SYN seq=x
    S->>C: SYN-ACK seq=y ack=x+1
    C->>S: ACK ack=y+1
    Note over C,S: data flows both ways
    C->>S: FIN
    S->>C: ACK
    S->>C: FIN
    C->>S: ACK
    Note over C: TIME_WAIT (2 x MSL) before the port pair is reused
```

## Details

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

### How TCP makes delivery reliable

* **Sequence numbers** count bytes, so the receiver can reorder segments and drop duplicates.
* **Cumulative ACKs:** "ack = 5001" means every byte up to 5000 arrived. SACK (selective ACK) also reports blocks
  received after a gap.
* **Retransmission:** on a **timeout** (the RTO, computed from a smoothed RTT plus four times its variation) or on
  **three duplicate ACKs** (fast retransmit, without waiting for the timer).
* **Checksum** over header and data detects corruption; a bad segment is dropped and later retransmitted.
* **Flow control:** the receiver advertises its free buffer space (`rwnd`); the sender never has more unacknowledged
  data in flight than that.

### Sliding-window protocols

```python
def stop_and_wait_utilization(packet_bits, bandwidth_bps, rtt_s):
    transmit = packet_bits / bandwidth_bps
    return transmit / (rtt_s + transmit)          # fraction of time the sender is actually sending


assert round(stop_and_wait_utilization(8000, 1e9, 0.030), 5) == 0.00027   # 1 KB packets, 1 Gbit/s, 30 ms RTT


def retransmissions(window, lost_index, total):
    """Packets resent after one loss, once the sender has filled its window."""
    in_flight_after_loss = min(window, total - lost_index)
    return {"go_back_n": in_flight_after_loss, "selective_repeat": 1}


assert retransmissions(window=4, lost_index=2, total=8) == {"go_back_n": 4, "selective_repeat": 1}
```

* **Stop-and-wait:** send one packet, wait for its ACK. Simple, but on a long fat link the sender idles almost all the
  time (0.027% utilization above).
* **Go-Back-N:** up to N unacknowledged packets in flight; the receiver accepts only in order, so after a loss the
  sender resends the lost packet *and everything after it*.
* **Selective Repeat:** the receiver buffers out-of-order packets and ACKs each one; only the lost packet is resent.
  Needs a window no larger than half the sequence-number space.
* TCP is a hybrid: cumulative ACKs like Go-Back-N, buffering of out-of-order data and SACK like Selective Repeat.

### Picking TCP or UDP

* TCP: anything that must arrive complete and in order and can tolerate a retransmission delay: web pages, APIs, file
  transfer, database connections, SSH, email.
* UDP: when late data is useless or the application handles loss itself: live audio and video, games, DNS lookups
  (one small question and answer), DHCP, and QUIC, which builds its own reliability and encryption on top of UDP so it
  can evolve outside operating-system kernels and avoid TCP's head-of-line blocking.

## Interview Questions

### Q: TCP vs UDP, and when to pick each.

TCP is connection-oriented, reliable, ordered and congestion-controlled, with a 20-byte minimum header and a
handshake before data. UDP is connectionless and best-effort with an 8-byte header; datagrams may be lost, duplicated
or reordered. Pick TCP for correctness (APIs, files, databases) and UDP when timeliness beats completeness (calls,
games, streaming) or when a request fits in one packet (DNS).

*Follow-ups:* can you build reliability on UDP (yes, QUIC and many game protocols do, choosing exactly which
guarantees they need).

### Q: Walk through the three-way handshake and the four-way teardown. Why TIME_WAIT?

The client sends SYN with its initial sequence number x; the server answers SYN-ACK with its own number y and ack
x+1; the client sends ACK y+1. Both sides now know the other can send and receive, and both initial sequence numbers
are confirmed, which two messages could not do. Teardown is FIN, ACK in each direction, because each side closes its
sending half independently. The side that closes first waits in TIME_WAIT for twice the maximum segment lifetime so
that its last ACK can be resent if lost and delayed segments from the old connection expire before the same port pair
is reused.

*Follow-ups:* what is a SYN flood (an attacker sends many SYNs and never completes the handshake, filling the server's
half-open queue; SYN cookies defend against it); why random initial sequence numbers (to stop attackers guessing them
and injecting data).

### Q: How does TCP guarantee reliable, ordered delivery?

Every byte has a sequence number; the receiver acknowledges what it has received in order and buffers out-of-order
segments; the sender keeps unacknowledged data and retransmits it after a timeout or three duplicate ACKs; a checksum
catches corruption; and duplicates are discarded by sequence number. The application sees a continuous, ordered
stream.

*Follow-ups:* is TCP message-oriented (no, it is a byte stream: two `send` calls can arrive as one `recv`, so
applications need framing such as length prefixes or delimiters).

### Q: Stop-and-wait vs Go-Back-N vs Selective Repeat?

Stop-and-wait has one packet in flight, which wastes most of a high-latency link. Go-Back-N keeps up to N packets in
flight with cumulative ACKs; after a loss it resends the lost packet and all later ones. Selective Repeat also pipelines
but acknowledges packets individually and buffers out-of-order ones, so only the lost packet is resent, at the cost of
receiver buffering and per-packet timers.

*Follow-ups:* which wastes more bandwidth on a lossy link (Go-Back-N: one loss resends a whole window).

### Q: Flow control vs congestion control?

Flow control protects the receiver: it advertises how much buffer space it has (the receive window) and the sender
never exceeds it. Congestion control protects the network: the sender keeps a congestion window it grows while
things go well and shrinks on signs of loss. The sender's limit is the smaller of the two windows.

*Follow-ups:* what does a zero window mean (the receiver's buffer is full; the sender pauses and probes until it
reopens).

## Gotchas

* TCP does not preserve message boundaries.
* A TCP connection is identified by the 4-tuple, so one server port serves many clients at once.
* Many connections in TIME_WAIT on a server usually means the server, not the client, is closing first.
* UDP is not "unreliable" in the sense of broken; it simply leaves reliability to the application.

## Where I Used It

Not used in a project yet beyond ordinary HTTP over TCP. [CollabBoard](https://github.com/Surge77/collabboard)'s
real-time sync runs over WebSockets, which are long-lived TCP connections.

## Related

* [Computer Networks index](README.md)
* Previous: [Routing, NAT, DHCP and ICMP](04_Routing_NAT_DHCP_ICMP.md)
* Next: [TCP Congestion Control](06_Congestion_Control.md)
* [Sockets and Network Programming](10_Sockets.md)

## Sources

Kurose and Ross, *Computer Networking: A Top-Down Approach* (8th ed.), ch. 3 (transport layer: UDP, principles of
reliable data transfer, stop-and-wait utilization example, Go-Back-N, Selective Repeat, TCP connection management,
flow control). RFC 9293 (TCP), RFC 768 (UDP), RFC 6298 (computing TCP's retransmission timer), RFC 9000 (QUIC).
