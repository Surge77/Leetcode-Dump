# DNS

**Subject:** Computer Networks · **Status:** Draft · **Asked by:** both

## One-Minute Answer

DNS translates names such as `www.example.com` into IP addresses. It is a distributed, hierarchical database: **root
servers** know the servers for each top-level domain (`.com`, `.in`), **TLD servers** know each domain's
**authoritative servers**, and the authoritative servers hold the actual records. Your device asks a **recursive
resolver** (your ISP's, or a public one such as 1.1.1.1 or 8.8.8.8), which does the legwork: on a cache miss it asks a
root server, is **referred** to the TLD server, then to the authoritative server, and returns the answer. Every answer
carries a **TTL** and is cached at each level, so most lookups never leave the resolver. Common records: `A` (IPv4),
`AAAA` (IPv6), `CNAME` (alias), `MX` (mail), `NS` (name servers), `TXT` (verification, SPF).

## Core Idea

```mermaid
sequenceDiagram
    participant B as Browser / OS stub
    participant R as Recursive resolver
    participant Root as Root server
    participant TLD as .com TLD server
    participant A as example.com authoritative
    B->>R: A record for www.example.com? (recursive query)
    R->>Root: www.example.com?
    Root-->>R: referral: ask the .com servers
    R->>TLD: www.example.com?
    TLD-->>R: referral: ask ns1.example.com
    R->>A: www.example.com?
    A-->>R: A 93.184.215.14, TTL 3600
    R-->>B: 93.184.215.14 (and caches it for an hour)
```

The browser makes one **recursive** query; the resolver makes **iterative** queries, following referrals itself.

## Details

### Resolution with caching, simulated

```python
servers = {
    "root": {"com.": ("referral", "tld-com")},
    "tld-com": {"example.com.": ("referral", "ns-example")},
    "ns-example": {"www.example.com.": ("A", "93.184.215.14", 3600),
                   "shop.example.com.": ("CNAME", "www.example.com.", 300)},
}


class Resolver:
    def __init__(self):
        self.cache, self.queries = {}, []

    def resolve(self, name, now):
        hit = self.cache.get(name)
        if hit and hit[1] > now:                                   # cached and TTL not expired
            return hit[0]
        server, labels = "root", name.split(".")
        while True:
            self.queries.append(server)
            zone = servers[server]
            match = next(z for z in (".".join(labels[i:]) for i in range(len(labels))) if z in zone)
            record = zone[match]
            if record[0] == "referral":
                server = record[1]                                 # iterative: follow the referral ourselves
            elif record[0] == "CNAME":
                return self.resolve(record[1], now)                # restart with the canonical name
            else:
                self.cache[name] = (record[1], now + record[2])
                return record[1]


r = Resolver()
assert r.resolve("www.example.com.", now=0) == "93.184.215.14"
assert r.queries == ["root", "tld-com", "ns-example"]             # cold cache: three servers asked
assert r.resolve("www.example.com.", now=100) == "93.184.215.14"
assert len(r.queries) == 3                                        # cache hit: no new queries
assert r.resolve("www.example.com.", now=4000) and len(r.queries) == 6   # TTL expired: asked again
assert r.resolve("shop.example.com.", now=4100) == "93.184.215.14"     # CNAME: resolve the alias's target
```

Real resolvers also cache the referrals (the `.com` servers rarely change), so after the first lookup in a TLD they
skip the root entirely.

### Record types

| Type | Maps | Example |
|---|---|---|
| `A` / `AAAA` | name → IPv4 / IPv6 address | `www → 93.184.215.14` |
| `CNAME` | name → another name (alias) | `shop → www.example.com` (not allowed at the zone apex) |
| `MX` | domain → mail server, with priority | `10 mail.example.com` |
| `NS` | zone → its authoritative servers | `ns1.example.com` |
| `TXT` | arbitrary text | SPF, DKIM, domain-ownership verification |
| `SOA` | zone metadata | primary server, serial, refresh timers |
| `PTR` | IP → name (reverse DNS) | `14.215.184.93.in-addr.arpa → www.example.com` |
| `SRV` | service → host and port | `_sip._tcp` |

### Caching and TTLs

* Caches exist in the browser, the OS (stub resolver), the recursive resolver and sometimes the router.
* A long TTL means fewer lookups and resilience if the authoritative server is down, but slow propagation of changes;
  lower the TTL a day before a planned migration.
* Negative answers (`NXDOMAIN`, the name does not exist) are cached too, for the zone's negative TTL.

### Transport and security

* Mostly UDP port 53: a question and answer each fit in one packet, so a handshake would double the latency. TCP is
  used for answers too large for UDP and for zone transfers between servers.
* Plain DNS is unauthenticated and unencrypted. **DNSSEC** signs records so resolvers can verify them; **DNS over HTTPS
  / TLS** encrypts the query between client and resolver.
* **Cache poisoning** tricks a resolver into caching a forged answer; random query ids and source ports, and DNSSEC,
  defend against it.
* DNS is also a load-balancing tool: return several A records, or answer by the client's location (GeoDNS), which is
  how CDNs route users to a nearby edge.

### DNS

* Record types: `A`/`AAAA` (IP), `CNAME` (alias to another name), `MX` (mail), `TXT` (verification, SPF), `NS` (authoritative servers).
* Mostly UDP port 53; TCP for large answers and zone transfers.
* DNS-based load balancing returns different IPs per query; GeoDNS answers by the client's location. TTL trades freshness for fewer lookups.

### Rapid-fire

| Question | Answer |
|---|---|
| Why is DNS on UDP? | One small request and answer; a handshake would double the latency |

## Interview Questions

### Q: Walk through resolving example.com from an empty cache.

The browser and OS caches miss, so the OS stub asks its recursive resolver. The resolver asks a root server, which
refers it to the `.com` TLD servers; a TLD server refers it to the domain's authoritative name servers; the
authoritative server returns the A record and its TTL. The resolver caches every answer and referral and returns the
address to the client, which caches it too.

*Follow-ups:* how does the resolver find the root servers (a built-in "root hints" list of 13 named root server
addresses, served by over a thousand machines through anycast).

### Q: Recursive vs iterative queries?

In a recursive query the client asks the server to return the final answer, doing whatever lookups are needed; that
is how a device talks to its resolver. In an iterative query the server answers with what it knows, often a referral
to a more specific server, and the asker follows it; that is how the resolver talks to root, TLD and authoritative
servers.

*Follow-ups:* why don't root servers answer recursively (they would be overwhelmed and would hold enormous caches).

### Q: A, AAAA, CNAME, MX, NS and TXT records.

A maps a name to an IPv4 address and AAAA to an IPv6 address. CNAME makes a name an alias of another name, so the
resolver restarts with the target. MX lists a domain's mail servers with priorities. NS names the authoritative
servers for a zone. TXT holds free text used for SPF, DKIM and ownership verification.

*Follow-ups:* why can't the bare domain (`example.com`) be a CNAME (it must also hold SOA and NS records, and a CNAME
cannot coexist with other records; providers offer ALIAS or flattening instead).

### Q: Why is DNS mostly on UDP, and when does it use TCP?

A typical query and response are small and fit in one UDP datagram, so UDP answers in one round trip without
connection setup; the client simply retries on loss. TCP is used when a response is too large for UDP (the truncated
flag tells the client to retry over TCP), for zone transfers between servers, and for DNS over TLS.

*Follow-ups:* what limits UDP response size (512 bytes originally; EDNS(0) raises it, typically to about 1,232 bytes).

### Q: How do TTLs and caching trade freshness for speed?

Each record's TTL says how long resolvers may cache it. Long TTLs mean fewer queries, faster lookups and resilience
when authoritative servers are unreachable, but a change takes up to the TTL to reach everyone. Short TTLs allow
fast failover and migrations at the cost of more queries and latency.

*Follow-ups:* how do you migrate a website with minimal downtime (lower the TTL well in advance, switch the record,
raise the TTL again afterwards).

## Gotchas

* "DNS propagation" is just caches expiring; nothing is pushed.
* A CNAME chain costs an extra lookup per hop.
* Negative answers are cached, so a typo'd name can keep failing after you create the record.
* DNS failures often look like "the site is down" even when the servers are fine.

## Where I Used It

Uptick, my uptime monitor, defends against **DNS rebinding**. A hostname a user submits must not resolve to an
internal address between the safety check and the actual probe, which is the server-side request forgery risk in
[TLS and Web Security](09_TLS_and_Web_Security.md).

## Related

* [Computer Networks index](README.md)
* Previous: [TCP Congestion Control](06_Congestion_Control.md)
* Next: [HTTP, REST and Real-Time Transports](08_HTTP_and_REST.md)
* [What Happens When You Type a URL](11_Type_a_URL.md)

## Sources

Kurose and Ross, *Computer Networking: A Top-Down Approach* (8th ed.), ch. 2.4 (DNS: services, hierarchy, recursive
and iterative queries, caching, records and messages). RFC 1034 and RFC 1035 (domain names), RFC 2181 (clarifications,
CNAME at the apex), RFC 2308 (negative caching), RFC 8484 (DNS over HTTPS), RFC 6891 (EDNS(0)).
