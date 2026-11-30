# Routing, NAT, DHCP and ICMP

**Subject:** Computer Networks · **Status:** Stub · **Asked by:** service

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### IP Addressing and Routing

* **NAT** lets many private hosts share one public IP by rewriting ports; it is why inbound connections to a home machine need port forwarding.
* **DHCP** hands out IPs; **ARP** finds the MAC for an IP on the local network; routers forward packets by longest-prefix match.
* `ping` uses ICMP echo; `traceroute` uses increasing TTLs so each router reports back.

## Interview Questions

### Q: How does a router forward a packet (longest-prefix match)?

Not answered yet.

### Q: Distance-vector vs link-state routing; what are RIP, OSPF and BGP?

Not answered yet.

### Q: How does NAT work, and why does it break inbound connections?

Not answered yet.

### Q: Walk through DHCP's DORA exchange.

Not answered yet.

### Q: How do ping and traceroute work?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [Computer Networks index](README.md)
* Previous: [IP Addressing and Subnetting](03_IP_Addressing_and_Subnetting.md)
* Next: [TCP and UDP](05_TCP_and_UDP.md)

## Sources

Kurose and Ross, *Computer Networking: A Top-Down Approach* (8th ed.), ch. 4 and 5.
