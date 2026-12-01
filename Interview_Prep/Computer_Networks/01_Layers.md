# The OSI and TCP/IP Layers

**Subject:** Computer Networks · **Status:** Draft · **Asked by:** service

## One-Minute Answer

Networking is split into layers so each solves one problem and relies only on the layer below. The **OSI model** has
seven: physical (bits on a wire), data link (frames between neighbours, MAC addresses), network (packets across
networks, IP), transport (process-to-process delivery, TCP/UDP), session, presentation and application. The
**TCP/IP model** used on the real internet has four: link, internet, transport and application, folding OSI's top
three into one. Going down the stack, each layer **encapsulates** the data from above by adding its own header (a
segment inside a packet inside a frame); going up, each layer strips its header. Routers work up to layer 3,
switches to layer 2, and TCP/UDP ports identify the application.

## Core Idea

```text
Application   HTTP request: "GET / HTTP/1.1 ..."                    data
Transport     [TCP hdr: ports 51514 -> 443, seq, ack][   data   ]    segment
Internet      [IP hdr: 10.0.0.5 -> 93.184.215.14][ TCP + data   ]    packet
Link          [Eth hdr: MACs][ IP + TCP + data ][FCS]                frame
Physical      0110100101...                                          bits
```

Each hop strips and rebuilds only the link layer (new MAC addresses per hop); the IP header stays end to end
(except where NAT rewrites it), and the TCP header is read only by the two endpoints.

## Details

### The Layers

| OSI layer | TCP/IP layer | Examples | Unit |
|---|---|---|---|
| 7 Application, 6 Presentation, 5 Session | Application | HTTP, DNS, TLS*, SMTP, SSH | message |
| 4 Transport | Transport | TCP, UDP, QUIC | segment / datagram |
| 3 Network | Internet | IP, ICMP, routing | packet |
| 2 Data link, 1 Physical | Link | Ethernet, Wi-Fi, ARP*, switches | frame / bits |

\*TLS sits between transport and application; ARP maps IP → MAC inside one local network.

### What each layer is responsible for

| Layer | Job | Addressing | Devices |
|---|---|---|---|
| Application (7) | Meaning of the data: requests, responses | URLs, names | — |
| Presentation (6) | Encoding, compression, encryption (in theory) | — | — |
| Session (5) | Opening and closing dialogues, checkpoints | — | — |
| Transport (4) | Process-to-process delivery; reliability and flow control (TCP) | Ports | Firewalls, L4 load balancers |
| Network (3) | Routing packets across networks | IP addresses | Routers |
| Data link (2) | Frames between directly connected nodes, error detection | MAC addresses | Switches, bridges |
| Physical (1) | Signals on copper, fibre or radio | — | Hubs, repeaters, cables |

In practice TLS (encryption) and HTTP (application) cover OSI layers 5 to 7, which is why the TCP/IP model merges
them. Mnemonic, bottom up: "Please Do Not Throw Sausage Pizza Away".

### Encapsulation overhead

```python
mtu = 1500                                   # Ethernet payload limit in bytes
ipv4_header, tcp_header = 20, 20             # minimum sizes, no options
mss = mtu - ipv4_header - tcp_header         # largest TCP payload per packet
assert mss == 1460
assert round(mss / (mtu + 18) * 100, 1) == 96.2   # +18 for the Ethernet header and checksum: ~96% efficiency
```

### Latency, bandwidth, throughput

* **Latency:** time for one bit or message to arrive: propagation (distance / signal speed, about 5 µs per km in
  fibre), transmission (size / bandwidth), queuing and processing.
* **Bandwidth:** the capacity of the link, in bits per second.
* **Throughput:** what you actually achieve, limited by the slowest link, congestion, and protocol overheads such as
  TCP's window (throughput ≤ window / round-trip time).
* **Bandwidth-delay product:** bandwidth x RTT, the amount of data "in flight" needed to keep the pipe full.

```python
rtt_s = 0.150                                # India to the US, round trip
window_bytes = 64 * 1024                     # TCP window without window scaling
assert round(window_bytes * 8 / rtt_s / 1e6, 1) == 3.5      # at most ~3.5 Mbit/s, however fast the link
```

### Rapid-fire

| Question | Answer |
|---|---|
| Port numbers | HTTP 80, HTTPS 443, SSH 22, DNS 53, SMTP 25, PostgreSQL 5432, MySQL 3306, Redis 6379 |
| Latency vs bandwidth vs throughput | delay per message / capacity of the pipe / what you actually achieve |

## Interview Questions

### Q: Name the seven OSI layers and the four TCP/IP layers, with one protocol each.

OSI, bottom up: physical (Ethernet cabling, Wi-Fi radio), data link (Ethernet frames, ARP), network (IP, ICMP),
transport (TCP, UDP), session (RPC session setup), presentation (encoding such as TLS or JPEG, in textbook terms) and
application (HTTP, DNS, SMTP). TCP/IP: link (Ethernet, Wi-Fi), internet (IP), transport (TCP, UDP), application
(HTTP, DNS, SSH).

*Follow-ups:* why is OSI still taught if TCP/IP won (it is a clear vocabulary: "a layer-7 load balancer", "a layer-2
switch").

### Q: What is encapsulation as data moves down the stack?

Each layer treats what it gets from above as an opaque payload and prepends its own header (and the link layer a
trailer): application data becomes a TCP segment, which becomes an IP packet, which becomes an Ethernet frame. The
receiver removes the headers in reverse order. Each layer only reads its own header, which is what lets layers
change independently (IPv6 under TCP, Wi-Fi under IP).

*Follow-ups:* what is the protocol data unit at each layer (data, segment or datagram, packet, frame, bits).

### Q: Latency vs bandwidth vs throughput?

Latency is the delay for data to get from one end to the other. Bandwidth is the maximum rate the link can carry.
Throughput is the rate actually achieved, which is at most the bandwidth and is often limited by latency: a TCP
connection cannot exceed its window size divided by the round-trip time. More bandwidth does not reduce latency,
which is why a CDN near the user helps more than a faster origin link.

*Follow-ups:* what is jitter (variation in latency; it hurts calls and games more than average latency does).

### Q: Common port numbers.

HTTP 80, HTTPS 443, SSH 22, FTP 21, SMTP 25 (587 for submission), DNS 53, DHCP 67/68, PostgreSQL 5432, MySQL 3306,
Redis 6379, MongoDB 27017. Ports below 1024 are "well-known" and need privileges to bind on Unix; clients use
ephemeral ports (on Linux, 32768-60999 by default).

*Follow-ups:* what identifies a connection (the 4-tuple of source IP, source port, destination IP, destination
port, plus the protocol).

## Gotchas

* Switches are layer 2 and routers layer 3; a "layer 3 switch" can also route.
* TLS does not map cleanly onto one OSI layer; say "between transport and application".
* Bandwidth is not speed: a 1 Gbit/s link to another continent still has about 150 ms of round-trip latency.

## Where I Used It

Not used in a project yet as a standalone exercise.

## Related

* [Computer Networks index](README.md)
* Next: [Data Link Layer, Switches and ARP](02_Data_Link_and_ARP.md)
* [What Happens When You Type a URL](11_Type_a_URL.md) walks every layer.

## Sources

Kurose and Ross, *Computer Networking: A Top-Down Approach* (8th ed.), ch. 1 (protocol layers and service models,
encapsulation, delay, loss and throughput). Tanenbaum and Wetherall, *Computer Networks* (5th ed.), ch. 1.4
(reference models). IANA Service Name and Transport Protocol Port Number Registry.
