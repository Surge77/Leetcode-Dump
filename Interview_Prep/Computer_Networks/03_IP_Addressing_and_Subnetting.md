# IP Addressing and Subnetting

**Subject:** Computer Networks · **Status:** Draft · **Asked by:** service

## One-Minute Answer

An IPv4 address is 32 bits, written as four decimal octets (`192.168.10.70`). It splits into a **network part** and
a **host part**; **CIDR** notation `/26` says the first 26 bits are the network. The **subnet mask** is those bits set
to 1 (`/26` = `255.255.255.192`). For a prefix `/n`, a subnet has `2^(32-n)` addresses and `2^(32-n) - 2` usable
hosts, because the all-zeros host is the **network address** and the all-ones host is the **broadcast address**. The
old **classes** (A `/8`, B `/16`, C `/24`) wasted addresses, so CIDR replaced them in 1993. Private ranges
(`10/8`, `172.16/12`, `192.168/16`) are reused behind NAT. **IPv6** uses 128-bit addresses, so address scarcity and
NAT are no longer needed.

## Core Idea

```text
192.168.10.70/26
11000000.10101000.00001010.01 000110
|-------- network (26 bits) --| host (6 bits)

mask       255.255.255.192   (26 ones)
network    192.168.10.64     (host bits all 0)
broadcast  192.168.10.127    (host bits all 1)
hosts      .65 to .126       (2^6 - 2 = 62)
```

To find the network address, AND the address with the mask. The block size in the last interesting octet is
`256 - mask octet` (256 - 192 = 64), so /26 networks start at .0, .64, .128 and .192.

## Details

### Worked examples, checked with the standard library

```python
import ipaddress

net = ipaddress.ip_network("192.168.10.0/26")
assert str(net.netmask) == "255.255.255.192"
assert net.num_addresses == 64 and net.num_addresses - 2 == 62           # usable hosts
assert str(net.network_address) == "192.168.10.0"
assert str(net.broadcast_address) == "192.168.10.63"
hosts = list(net.hosts())
assert (str(hosts[0]), str(hosts[-1])) == ("192.168.10.1", "192.168.10.62")

# Which subnet is a host in? AND it with the mask.
iface = ipaddress.ip_interface("10.1.37.200/20")
assert str(iface.network) == "10.1.32.0/20"
assert str(iface.network.broadcast_address) == "10.1.47.255"             # 16 third-octet values: 32..47

# Split a /24 into four equal subnets (borrow 2 bits: /26).
quarters = [str(s) for s in ipaddress.ip_network("192.168.1.0/24").subnets(new_prefix=26)]
assert quarters == ["192.168.1.0/26", "192.168.1.64/26", "192.168.1.128/26", "192.168.1.192/26"]

# Smallest subnet for 50 hosts: need 2^h - 2 >= 50, so h = 6 host bits, a /26.
host_bits = next(h for h in range(1, 33) if 2 ** h - 2 >= 50)
assert 32 - host_bits == 26

# Private and special ranges
assert ipaddress.ip_address("172.20.5.9").is_private
assert not ipaddress.ip_address("172.32.0.1").is_private                 # 172.16/12 ends at 172.31.255.255
assert ipaddress.ip_address("127.0.0.1").is_loopback
assert ipaddress.ip_network("10.0.0.0/24").supernet(new_prefix=16) == ipaddress.ip_network("10.0.0.0/16")
```

### Doing it by hand

1. Host bits = 32 - prefix. Addresses = 2^(host bits). Hosts = that minus 2.
2. Mask: write `prefix` ones; the partial octet is 128, 192, 224, 240, 248, 252, 254 for 1 to 7 ones.
3. Block size = 256 - the partial mask octet. The network address is the largest multiple of the block size not above
   the address in that octet; the broadcast is the next network minus one.
4. Example: `10.1.37.200/20` → the partial octet is the third with mask 240, block 16; multiples of 16 near 37: 32,
   so the network is `10.1.32.0`, broadcast `10.1.47.255`.

| Prefix | Mask | Addresses | Usable hosts |
|---|---|---|---|
| /24 | 255.255.255.0 | 256 | 254 |
| /25 | 255.255.255.128 | 128 | 126 |
| /26 | 255.255.255.192 | 64 | 62 |
| /27 | 255.255.255.224 | 32 | 30 |
| /28 | 255.255.255.240 | 16 | 14 |
| /30 | 255.255.255.252 | 4 | 2 (point-to-point links) |
| /32 | 255.255.255.255 | 1 | one host route |

### Classes, and why CIDR replaced them

| Class | First octet | Default prefix | Networks x hosts |
|---|---|---|---|
| A | 1-126 | /8 | 126 networks of ~16.7 M hosts |
| B | 128-191 | /16 | ~16 K networks of 65,534 hosts |
| C | 192-223 | /24 | ~2 M networks of 254 hosts |
| D | 224-239 | — | Multicast |
| E | 240-255 | — | Reserved |

A company needing 2,000 addresses had to take a class B (65,534), wasting most of it. CIDR allows any prefix length
(a `/21` gives 2,046 hosts) and lets routers aggregate many networks into one route (**supernetting**), which also
shrank internet routing tables. 127.0.0.0/8 is loopback.

### Special addresses and IPv6

* Private (RFC 1918): `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`; not routed on the internet, so used behind NAT.
* `169.254.0.0/16` link-local (no DHCP answer), `100.64.0.0/10` carrier-grade NAT, `0.0.0.0` "this host / any".
* IPv6: 128 bits in eight groups of hex, zeros compressed (`2001:db8::1`); hosts usually get a `/64` and form their
  own address (SLAAC); no broadcast (multicast instead); `::1` is loopback, `fe80::/10` link-local.

### IP Addressing and Routing

* IPv4 = 32 bits; **CIDR** `10.0.0.0/24` = 256 addresses (24 network bits). Private ranges: `10/8`, `172.16/12`, `192.168/16`.
* IPv6 = 128 bits, no NAT needed, written `2001:db8::1`.

## Interview Questions

### Q: IPv4 classes A, B and C, and why CIDR replaced them.

Class A addresses (first octet 1-126) had an 8-bit network part, B (128-191) 16 bits, C (192-223) 24 bits, so a
network got 16 million, 65 thousand or 254 hosts with nothing in between. That wasted address space and bloated
routing tables. CIDR (1993) lets the prefix be any length, written `/n`, so allocations fit the need and routes can be
aggregated.

*Follow-ups:* what is supernetting (combining adjacent networks into one shorter prefix, for example four /24s into a
/22).

### Q: For 192.168.10.0/26, give the mask, number of hosts, network and broadcast addresses.

The mask is 255.255.255.192 (26 ones). There are 6 host bits: 64 addresses and 62 usable hosts. Network address
192.168.10.0, broadcast 192.168.10.63, hosts .1 to .62. The next /26 starts at 192.168.10.64.

*Follow-ups:* the subnet of 192.168.10.70/26 (block size 64, so network .64, broadcast .127).

### Q: Split a /24 into four subnets.

Four subnets need 2 more network bits, so each is a /26 with 64 addresses and 62 hosts: .0/26, .64/26, .128/26 and
.192/26. In general, borrowing `k` bits makes `2^k` subnets, each with `2^(host bits - k)` addresses.

*Follow-ups:* variable-length subnetting (VLSM: give a 100-host LAN a /25 and point-to-point links a /30 from the
same block, allocating the largest first).

### Q: Private address ranges, and IPv4 vs IPv6.

Private ranges are 10.0.0.0/8, 172.16.0.0/12 and 192.168.0.0/16; anyone may use them internally and NAT translates
them at the edge. IPv4 has about 4.3 billion 32-bit addresses, which ran out; IPv6 has 128-bit addresses, a simpler
fixed-size header, no broadcast, no need for NAT, and built-in autoconfiguration. The two coexist (dual stack) because
IPv6 is not backward compatible.

*Follow-ups:* how to write `2001:0db8:0000:0000:0000:0000:0000:0001` (`2001:db8::1`; `::` once per address).

## Gotchas

* Usable hosts are `2^h - 2`; /31 is a special case allowed on point-to-point links (RFC 3021).
* 172.16/12 covers 172.16.0.0 to 172.31.255.255, not all of 172.x.
* The block size comes from the octet where the mask stops being 255, not always the last octet.

## Where I Used It

Not used in a project yet.

## Related

* [Computer Networks index](README.md)
* Previous: [Data Link Layer, Switches and ARP](02_Data_Link_and_ARP.md)
* Next: [Routing, NAT, DHCP and ICMP](04_Routing_NAT_DHCP_ICMP.md)

## Sources

Kurose and Ross, *Computer Networking: A Top-Down Approach* (8th ed.), ch. 4.3 (IPv4 addressing, CIDR, subnets,
DHCP, NAT, IPv6). RFC 4632 (CIDR), RFC 1918 (private address space), RFC 4291 (IPv6 addressing architecture). Python
documentation, `ipaddress` module.
