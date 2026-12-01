# Data Link Layer, Switches and ARP

**Subject:** Computer Networks · **Status:** Draft · **Asked by:** service

## One-Minute Answer

The data link layer moves **frames** between devices on the same local network. Each network interface has a
48-bit **MAC address** (such as `3c:22:fb:1a:9e:04`), burned in by the manufacturer (and often randomized by phones
for privacy). A **switch** learns which MAC lives on which port and forwards each frame only there; a **hub** just
repeats bits to every port; a **router** connects different IP networks. Because IP packets need a MAC address for
the next hop, **ARP** asks the local network "who has 192.168.1.1?" by broadcast and caches the answer. Frames carry
a **CRC** so the receiver can detect corrupted bits. Old shared Ethernet used **CSMA/CD** to handle collisions;
modern full-duplex switched Ethernet has no collisions, so it is not needed (Wi-Fi uses CSMA/CA instead).

## Core Idea

```mermaid
sequenceDiagram
    participant A as Host A 192.168.1.10
    participant LAN as Switch (broadcast)
    participant G as Gateway 192.168.1.1
    A->>LAN: ARP request (to ff:ff:ff:ff:ff:ff) "Who has 192.168.1.1? Tell 192.168.1.10"
    LAN->>G: delivered to every port
    G-->>A: ARP reply (unicast) "192.168.1.1 is at 00:1a:2b:3c:4d:5e"
    A->>A: cache the mapping, send the IP packet in a frame to 00:1a:2b:3c:4d:5e
```

A host only ARPs for addresses on its own subnet. For anything else, it ARPs for its **default gateway** and hands
the packet to the router.

## Details

### Ethernet frame

```text
| dest MAC (6) | src MAC (6) | type (2), e.g. 0x0800 = IPv4 | payload (46-1500) | CRC-32 (4) |
```

The **MTU** of 1500 bytes is the payload limit; larger IP packets are fragmented or dropped (with "fragmentation
needed" sent back so the sender can lower its packet size). Jumbo frames (9000 bytes) exist inside data centres.

### How a switch learns

1. A frame arrives on port 3 from MAC `aa`; the switch records `aa → port 3` in its MAC table.
2. If it knows the destination's port, it forwards the frame there only; otherwise it **floods** it to every port
   except the incoming one.
3. Entries expire after a few minutes, so moved devices are relearned.

Broadcast frames (ARP requests, DHCP discovery) go to every port; a **VLAN** splits one switch into separate
broadcast domains. Loops between switches would make broadcasts circulate forever; the **Spanning Tree Protocol**
disables redundant links to prevent that.

### Error detection

```python
import binascii


def internet_checksum(data: bytes) -> int:
    """16-bit ones'-complement sum, as in the IPv4, TCP and UDP headers."""
    if len(data) % 2:
        data += b"\0"
    total = sum(int.from_bytes(data[i:i + 2], "big") for i in range(0, len(data), 2))
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)        # fold the carries back in
    return ~total & 0xFFFF


frame = b"hello, network"
corrupted = b"hellp, network"                           # one byte changed in transit
assert binascii.crc32(frame) != binascii.crc32(corrupted)
assert internet_checksum(frame) != internet_checksum(corrupted)

assert internet_checksum(b"he" + b"ll") == internet_checksum(b"ll" + b"he")   # order of words is invisible to the sum
assert binascii.crc32(b"hell") != binascii.crc32(b"llhe")                     # CRC catches reordering

parity = lambda bits: bits.count("1") % 2               # even parity bit
assert parity("1011001") == 0 and parity("1011011") == 1  # a single flipped bit changes the parity
```

* **Parity** detects any odd number of flipped bits but no even number.
* The **Internet checksum** is cheap to compute in software but misses errors such as reordered 16-bit words.
* **CRC** treats the frame as a polynomial and divides by a generator; CRC-32 detects all burst errors up to 32 bits
  long and nearly all others. Ethernet uses it in hardware.
* Detection is not correction: a bad frame is simply dropped, and TCP retransmits.

### Collisions: CSMA/CD and CSMA/CA

* **CSMA/CD** (classic shared Ethernet): listen before sending; if two stations transmit at once, both detect the
  collision, stop, and retry after a random **exponential backoff**. Requires frames long enough that a collision is
  detected while still sending (hence the 64-byte minimum frame).
* Full-duplex switched Ethernet gives each link its own channel in each direction, so collisions cannot happen.
* **CSMA/CA** (Wi-Fi): a radio cannot hear while it transmits, so it avoids collisions instead: wait for a quiet
  channel plus a random backoff, and require an acknowledgement for every frame.

### Rapid-fire

| Question | Answer |
|---|---|
| Hub vs switch vs router | broadcast everything / forward by MAC inside a LAN / forward by IP between networks |
| What is MTU? | Max frame payload (1500 bytes on Ethernet); larger packets get fragmented or dropped |

## Interview Questions

### Q: What is a MAC address, and how does ARP map an IP to one?

A MAC address is a 48-bit link-layer address identifying a network interface on the local network. To send an IP
packet to a neighbour (or to the gateway), a host needs the neighbour's MAC, so it broadcasts an ARP request "who has
this IP?"; the owner replies with its MAC, and the sender caches the answer for a few minutes. IPv6 does the same with
Neighbor Discovery over multicast.

*Follow-ups:* what is ARP spoofing (an attacker answers ARP requests with its own MAC to intercept traffic; defended by
dynamic ARP inspection and by encrypting traffic end to end).

### Q: Hub vs switch vs router?

A hub (layer 1) repeats every bit to every port: one shared collision domain. A switch (layer 2) forwards frames by
MAC address to the right port only, learning addresses as it goes. A router (layer 3) forwards packets between
different IP networks using a routing table, and separates broadcast domains.

*Follow-ups:* what is a broadcast domain (the set of devices that receive each other's broadcasts: one per VLAN or
router interface).

### Q: What is CSMA/CD, and why does modern Ethernet not need it?

Carrier Sense Multiple Access with Collision Detection: on a shared cable, a station listens before sending, and if a
collision happens while it transmits it stops, sends a jam signal, and retries after a random exponential backoff.
Modern Ethernet is switched and full-duplex: every device has a dedicated link to a switch port with separate send
and receive paths, so there is no shared medium to collide on.

*Follow-ups:* why does Wi-Fi use CSMA/CA instead (radios cannot listen while transmitting, and hidden stations cannot
hear each other).

### Q: How are errors detected (parity, checksum, CRC)?

Parity adds one bit so the count of 1s is even, catching any single-bit error. A checksum adds up the data in fixed
words; it is cheap and used in IP, TCP and UDP headers but misses some errors, such as swapped words. A CRC divides the
data, as a polynomial, by a fixed generator and sends the remainder; it catches all bursts up to its length and is
used in Ethernet and Wi-Fi frames.

*Follow-ups:* detection vs correction (correction codes such as Hamming or Reed-Solomon add enough redundancy to
repair errors; links usually just detect and drop).

### Q: What is MTU?

The maximum payload a link-layer frame can carry: 1500 bytes for standard Ethernet. An IP packet larger than the
path's smallest MTU must be fragmented (IPv4 routers may do it; IPv6 only the sender) or is dropped. Path MTU discovery
finds the smallest MTU on the route; a broken one causes connections that hang only on large transfers.

*Follow-ups:* MTU vs MSS (MSS is the largest TCP payload: the MTU minus IP and TCP headers, 1460 bytes on Ethernet).

## Gotchas

* MAC addresses matter only on the local link; they change at every router hop.
* ARP is IPv4 only; IPv6 uses Neighbor Discovery.
* A switch floods frames for unknown destinations, so a brand-new switch briefly behaves like a hub.

## Where I Used It

Not used in a project yet.

## Related

* [Computer Networks index](README.md)
* Previous: [The OSI and TCP/IP Layers](01_Layers.md)
* Next: [IP Addressing and Subnetting](03_IP_Addressing_and_Subnetting.md)

## Sources

Kurose and Ross, *Computer Networking: A Top-Down Approach* (8th ed.), ch. 6 (the link layer: error detection,
multiple access, CSMA/CD, link-layer addressing and ARP, Ethernet, switches, VLANs) and ch. 7.3 (802.11 and
CSMA/CA). RFC 826 (ARP), RFC 1071 (computing the Internet checksum).
