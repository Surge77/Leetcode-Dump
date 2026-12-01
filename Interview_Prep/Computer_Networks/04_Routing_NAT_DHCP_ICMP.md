# Routing, NAT, DHCP and ICMP

**Subject:** Computer Networks · **Status:** Draft · **Asked by:** service

## One-Minute Answer

A router forwards each packet by looking up the destination IP in its **forwarding table** and choosing the entry
with the **longest matching prefix**. Tables are filled by **routing protocols**: inside one organization, **link-
state** protocols (OSPF: every router learns the whole topology and runs Dijkstra) or **distance-vector** protocols
(RIP: routers share distance estimates with neighbours, Bellman-Ford style); between organizations, **BGP**, a
path-vector protocol driven by policy. **NAT** lets many private hosts share one public IP by rewriting addresses and
ports at the edge. **DHCP** hands a joining host its IP, mask, gateway and DNS server through Discover, Offer,
Request, Acknowledge. **ICMP** carries errors and diagnostics; `ping` uses echo requests and `traceroute` relies on
"time exceeded" replies.

## Core Idea

| Forwarding table entry | Next hop |
|---|---|
| 10.0.0.0/8 | router A |
| 10.1.0.0/16 | router B |
| 10.1.5.0/24 | router C |
| 0.0.0.0/0 (default route) | ISP |

A packet for 10.1.5.9 matches all four entries; the most specific, `/24`, wins, so it goes to C. A packet for
8.8.8.8 matches only the default route.

## Details

### Longest-prefix match and shortest paths

```python
import heapq
import ipaddress

table = {"10.0.0.0/8": "A", "10.1.0.0/16": "B", "10.1.5.0/24": "C", "0.0.0.0/0": "ISP"}


def next_hop(dest):
    addr = ipaddress.ip_address(dest)
    matches = [ipaddress.ip_network(p) for p in table if addr in ipaddress.ip_network(p)]
    return table[str(max(matches, key=lambda n: n.prefixlen))]


assert [next_hop(d) for d in ("10.1.5.9", "10.1.9.9", "10.200.0.1", "8.8.8.8")] == ["C", "B", "A", "ISP"]

# Link state (OSPF-like): every router knows every link cost and runs Dijkstra.
links = {"u": {"v": 2, "w": 5, "x": 1}, "v": {"u": 2, "w": 3, "x": 2}, "w": {"u": 5, "v": 3, "x": 3, "y": 1, "z": 5},
         "x": {"u": 1, "v": 2, "w": 3, "y": 1}, "y": {"x": 1, "w": 1, "z": 2}, "z": {"w": 5, "y": 2}}


def dijkstra(src):
    dist, heap = {src: 0}, [(0, src)]
    while heap:
        d, node = heapq.heappop(heap)
        if d > dist[node]:
            continue
        for nb, cost in links[node].items():
            if d + cost < dist.get(nb, float("inf")):
                dist[nb] = d + cost
                heapq.heappush(heap, (d + cost, nb))
    return dist


# Distance vector (RIP-like): repeat "my distance = min over neighbours of link + their distance" until stable.
def distance_vector(src):
    dist = {n: (0 if n == src else float("inf")) for n in links}
    for _ in range(len(links) - 1):
        for node in links:
            for nb, cost in links[node].items():
                dist[nb] = min(dist[nb], dist[node] + cost)
    return dist


assert dijkstra("u") == {"u": 0, "v": 2, "w": 3, "x": 1, "y": 2, "z": 4}
assert distance_vector("u") == dijkstra("u")          # same answer, reached by gossip instead of a global map
```

### Link state vs distance vector vs BGP

| | Link state (OSPF, IS-IS) | Distance vector (RIP) | Path vector (BGP) |
|---|---|---|---|
| What is shared | Each router floods its own links to everyone | Each router sends its distance table to neighbours | Full AS paths to each prefix |
| Algorithm | Dijkstra on the full map | Bellman-Ford, distributed | Policy, then shortest AS path |
| Convergence | Fast | Slow; **count-to-infinity** after failures (split horizon and poisoned reverse help) | Slow, policy-driven |
| Scope | Inside one network (intra-AS) | Small networks | Between networks (inter-AS): the internet |

An **autonomous system** (AS) is a network under one administration with its own routing policy (an ISP, Google, a
university). BGP connects about 75,000 of them; a bad BGP announcement can take a large service offline, as Facebook
showed in October 2021.

### NAT

```python
nat_table = {}                                       # (private ip, port) -> public port
PUBLIC_IP, next_port = "203.0.113.7", 40000


def outbound(src_ip, src_port):
    global next_port
    key = (src_ip, src_port)
    if key not in nat_table:
        nat_table[key] = next_port
        next_port += 1
    return PUBLIC_IP, nat_table[key]


def inbound(public_port):
    for key, port in nat_table.items():
        if port == public_port:
            return key
    return None                                       # no mapping: unsolicited inbound packets are dropped


assert outbound("192.168.1.10", 51000) == ("203.0.113.7", 40000)
assert outbound("192.168.1.11", 51000) == ("203.0.113.7", 40001)   # same private port, different public port
assert inbound(40001) == ("192.168.1.11", 51000)
assert inbound(45000) is None                                       # why a home server needs port forwarding
```

NAT breaks the end-to-end model: a host behind it cannot be reached until it sends first, which is why peer-to-peer
apps need hole punching (STUN) or relays (TURN), and why port forwarding exists.

### DHCP: DORA

1. **Discover:** the client, with no address yet, broadcasts from `0.0.0.0` to `255.255.255.255` (UDP 68 → 67).
2. **Offer:** a DHCP server offers an address and lease time.
3. **Request:** the client broadcasts which offer it accepts (so other servers withdraw theirs).
4. **Acknowledge:** the server confirms, along with the subnet mask, default gateway and DNS servers.

The client renews at half the lease time. With no answer it falls back to a 169.254.x.x link-local address.

### ICMP, ping and traceroute

* ICMP messages: echo request and reply (ping), destination unreachable, time exceeded, fragmentation needed.
* `ping` measures reachability and round-trip time with echo requests.
* `traceroute` sends packets with TTL 1, 2, 3, ...; each router that decrements TTL to 0 replies "time exceeded",
  revealing itself, until the destination answers.

### IP Addressing and Routing

* **NAT** lets many private hosts share one public IP by rewriting ports; it is why inbound connections to a home machine need port forwarding.
* **DHCP** hands out IPs; **ARP** finds the MAC for an IP on the local network; routers forward packets by longest-prefix match.
* `ping` uses ICMP echo; `traceroute` uses increasing TTLs so each router reports back.

## Interview Questions

### Q: How does a router forward a packet (longest-prefix match)?

It looks up the destination address in its forwarding table, finds every prefix that contains it, and uses the most
specific one (the longest prefix), then sends the packet out of that entry's interface toward the next hop, after
decrementing the TTL and recomputing the header checksum. The `0.0.0.0/0` default route matches everything and is used
when nothing more specific does.

*Follow-ups:* how do routers do this fast (tries or TCAM hardware that match all prefixes in one lookup).

### Q: Distance-vector vs link-state routing; what are RIP, OSPF and BGP?

In link-state routing each router floods the state of its own links, so every router has the full map and computes
shortest paths with Dijkstra: fast convergence, more memory and CPU. In distance-vector routing each router only tells
its neighbours its current distances, and they update with Bellman-Ford: simple, but slow to converge and prone to
count-to-infinity. RIP is distance vector (hop count, max 15), OSPF is link state, and BGP is a path-vector protocol
used between autonomous systems, choosing routes by policy.

*Follow-ups:* what is count-to-infinity (after a link fails, two routers keep raising each other's distance estimate
in small steps because each believes the other still has a route).

### Q: How does NAT work, and why does it break inbound connections?

A NAT router rewrites the source IP and port of outgoing packets to its public IP and a unique port, remembers the
mapping, and rewrites replies back to the private host. A packet arriving from outside that matches no mapping has no
private destination, so it is dropped; servers behind NAT need a static port-forwarding rule, and peer-to-peer apps
need hole punching or relays.

*Follow-ups:* how many connections can one public IP handle (about 64,000 ports per protocol per destination;
carrier-grade NAT shares one IP among many customers).

### Q: Walk through DHCP's DORA exchange.

Discover: the new client broadcasts asking for configuration. Offer: a server proposes an address. Request: the
client broadcasts which offer it takes. Acknowledge: the server confirms the lease and sends the mask, gateway and DNS
servers. Broadcasts are used because the client has no address yet; a relay agent forwards them across subnets.

*Follow-ups:* what is a DHCP lease (a time-limited assignment the client renews, so unused addresses return to the
pool).

### Q: How do ping and traceroute work?

`ping` sends ICMP echo requests and times the echo replies, showing reachability, loss and round-trip time.
`traceroute` sends probes with increasing TTL; each router that drops a probe because its TTL reached zero sends back an
ICMP time-exceeded message, so you learn the routers along the path in order.

*Follow-ups:* why might ping fail while the website works (firewalls often drop ICMP but allow TCP 443).

## Gotchas

* Longest prefix, not first match and not lowest cost.
* NAT is not a firewall, though it blocks unsolicited inbound traffic as a side effect.
* DHCP runs over UDP (ports 67 and 68), not TCP.
* Dijkstra cannot handle negative link costs; routing metrics are always positive.

## Where I Used It

Not used in a project yet. Uptick, my uptime monitor, has to account for this layer. It probes from several regions
and only opens an incident when 2 of 3 agree, because one region's routing problem can make a healthy site look
down.

## Related

* [Computer Networks index](README.md)
* Previous: [IP Addressing and Subnetting](03_IP_Addressing_and_Subnetting.md)
* Next: [TCP and UDP](05_TCP_and_UDP.md)

## Sources

Kurose and Ross, *Computer Networking: A Top-Down Approach* (8th ed.), ch. 4 (the network layer data plane:
forwarding, longest-prefix matching, NAT, DHCP) and ch. 5 (control plane: link-state and distance-vector routing, OSPF,
BGP, ICMP; the six-router example graph follows its Dijkstra example). RFC 2131 (DHCP), RFC 792 (ICMP), RFC 3022
(NAT), RFC 4271 (BGP-4).
