# What Happens When You Type a URL

**Subject:** Computer Networks · **Status:** Draft · **Asked by:** both

## One-Minute Answer

The browser **parses** the URL, then **resolves** the host name to an IP address through its caches and DNS. It
opens a **TCP** connection to port 443 (three-way handshake), or uses QUIC over UDP for HTTP/3, and performs a **TLS**
handshake that verifies the server's certificate and agrees on session keys. It sends an **HTTP request**, which
usually reaches a CDN edge or load balancer that forwards it to an application server. That server may consult caches
and databases before returning a **response** with a status code, headers and HTML. The browser then **renders**: it
parses HTML into the DOM and CSS into the CSSOM, runs JavaScript, fetches sub-resources over the same connection,
lays out and paints. Each step can be cached, which is why the second visit is faster.

## Core Idea

```mermaid
flowchart LR
    U["URL typed"] --> P["Parse URL"] --> D["DNS: cache, resolver, root, TLD, authoritative"]
    D --> T["TCP handshake (or QUIC)"] --> S["TLS handshake + certificate check"]
    S --> H["HTTP request"] --> E["CDN / load balancer / reverse proxy"]
    E --> A["App server, cache, database"] --> R["HTTP response"]
    R --> B["Render: DOM, CSSOM, JS, layout, paint"]
```

Every arrow is a topic in this folder; the links in Details point to the deeper note.

## Details

### What Happens When You Type a URL

1. **Parse** the URL: scheme (`https`), host (`example.com`), port (443 by default), path, query.
2. **DNS**: browser cache → OS cache → the resolver (your ISP or 1.1.1.1). On a miss the resolver asks a root server → the `.com` TLD server → the domain's authoritative server, and gets an `A` (IPv4) or `AAAA` (IPv6) record. The answer is cached for its **TTL**.
3. **TCP**: three-way handshake `SYN → SYN-ACK → ACK` to the server's IP on port 443. (HTTP/3 uses QUIC over UDP instead.)
4. **TLS 1.3**: client hello (supported ciphers, key share) → server hello + certificate. The client checks the certificate chain against its trusted roots and the hostname, both sides derive session keys, and encrypted traffic starts after one round trip.
5. **HTTP request**: `GET /path` with headers (`Host`, cookies, `Accept-Encoding`). A load balancer or reverse proxy may route it to one of many servers. The response comes back with a status code, headers (`Cache-Control`, `Set-Cookie`) and a body.
6. **Render**: parse HTML → DOM, CSS → CSSOM, run JS, fetch sub-resources (often from a CDN, reusing the connection), lay out, paint.

Follow-ups to expect: *where can caching happen?* (browser, CDN, reverse proxy, application, database), *why is the second visit faster?* (DNS, TLS session resumption, HTTP cache), *what if DNS fails?*

### Step 1, parsing, checked

```python
from urllib.parse import parse_qs, urlsplit

url = urlsplit("https://shop.example.com/search?q=books&page=2#reviews")
assert (url.scheme, url.hostname, url.port or 443) == ("https", "shop.example.com", 443)
assert url.path == "/search" and parse_qs(url.query) == {"q": ["books"], "page": ["2"]}
assert url.fragment == "reviews"            # never sent to the server; the browser uses it to scroll
```

Before any network traffic, the browser also checks whether the input is a URL or a search, applies **HSTS** (a
remembered rule to always use HTTPS for this host), and may already have a prefetched DNS answer or a preconnected
socket.

### Where each step is covered

| Step | What to say | Deep dive |
|---|---|---|
| Name to address | Browser, OS and resolver caches, then root → TLD → authoritative, TTLs | [DNS](07_DNS.md) |
| Local delivery | Packets to the default gateway, ARP for its MAC | [Data Link and ARP](02_Data_Link_and_ARP.md) |
| Across the internet | Routers forward by longest-prefix match; NAT at the home router | [Routing, NAT, DHCP and ICMP](04_Routing_NAT_DHCP_ICMP.md) |
| Connection | SYN, SYN-ACK, ACK; QUIC for HTTP/3 | [TCP and UDP](05_TCP_and_UDP.md) |
| Security | TLS 1.3 handshake, certificate chain, session keys | [HTTPS, TLS and Web Security](09_TLS_and_Web_Security.md) |
| Request and response | Method, headers, cookies, status codes, caching headers | [HTTP and REST](08_HTTP_and_REST.md) |
| Rate of sending | Slow start for the first bytes of a new connection | [TCP Congestion Control](06_Congestion_Control.md) |
| Server side | CDN, load balancer, app servers, cache, database | [System Design](../System_Design/README.md) |

### Rendering, a little deeper

1. The HTML parser builds the **DOM** incrementally; a `<script>` without `async`/`defer` blocks parsing until it is
   downloaded and run.
2. CSS builds the **CSSOM**; rendering waits for CSS, so stylesheets are render-blocking.
3. DOM + CSSOM → **render tree** → **layout** (positions and sizes) → **paint** → **composite** layers on the GPU.
4. Images, fonts and scripts are fetched in parallel, reusing the connection (HTTP/2 multiplexing), often from a CDN.
5. Metrics users feel: time to first byte, largest contentful paint, interaction to next paint.

### Typical latency budget on a first visit

```python
rtt_ms = 50                                    # round trip to a nearby server
dns = rtt_ms                                   # one resolver round trip (more on a cold resolver cache)
tcp = rtt_ms                                   # SYN, SYN-ACK (the ACK rides with the request)
tls13 = rtt_ms                                 # one round trip for TLS 1.3
request = rtt_ms                               # request out, first byte back
assert dns + tcp + tls13 + request == 200      # about 200 ms before the first byte, before server time
assert dns + tcp + tls13 + request - (dns + tcp + tls13) == 50   # a reused connection pays only the request
```

That is why connection reuse, HTTP/3 (transport and TLS in one round trip), CDNs (smaller RTT) and caching matter
more than raw bandwidth.

## Interview Questions

### Q: Walk through everything from pressing Enter to the page rendering.

Parse the URL and check HSTS; resolve the name through browser, OS and resolver caches, falling back to root, TLD and
authoritative servers; open a TCP connection with a three-way handshake (or QUIC); run the TLS handshake and verify the
certificate; send the HTTP request with cookies; the request passes CDN or load balancer to an app server, which may
hit caches and databases; the response comes back with status, headers and HTML; the browser builds the DOM and
CSSOM, runs scripts, fetches sub-resources, lays out and paints. Adjust depth to the interviewer: they usually pick one
step to drill into.

*Follow-ups:* where does ARP fit (the client needs its gateway's MAC address to send the first packet off the local
network).

### Q: Where can caching happen along the way?

DNS answers in the browser, OS and resolver; TLS sessions (resumption skips part of the handshake); HTTP responses in
the browser cache, a CDN edge and a reverse proxy; application data in an in-memory cache such as Redis; query results
and pages in the database's buffer pool.

*Follow-ups:* how do you bust a cached static asset after a deploy (content-hashed file names such as
`app.3f9a1c.js` with a long `max-age`).

### Q: Why is the second visit faster?

DNS answers are cached, the TCP and TLS connection may still be open or the TLS session can be resumed, static
assets come from the browser cache or are revalidated with a cheap `304`, and the CDN edge is warm. Often only the
HTML document, or nothing at all, is fetched from the origin.

*Follow-ups:* what is a service worker (a script that can serve responses from a local cache, even offline).

### Q: What breaks if DNS fails, and what does the user see?

Without an address the browser cannot open a connection, so it shows an error such as `DNS_PROBE_FINISHED_NXDOMAIN`
(the name does not exist) or a resolution timeout. Sites the browser or OS has cached may still load until the TTL
expires. If only one authoritative provider is down, every domain hosted there fails at once, which is why large sites
use more than one DNS provider.

*Follow-ups:* how do you tell DNS from server failures (`nslookup` or `dig` the name; if it resolves, try connecting
to the IP directly).

## Gotchas

* The URL fragment (`#section`) is never sent to the server.
* The TCP handshake's final ACK can carry the HTTP request, so it is not a full extra round trip.
* HTTPS hides the path and headers, but the hostname leaks through DNS and SNI unless DoH and Encrypted Client Hello
  are used.
* Do not stop at "the server returns HTML"; interviewers often want the server side (load balancer, cache, database).

## Where I Used It

[DevTrends](https://github.com/Surge77/DevTrends) is live, so this whole path is real for it. It serves its pages at
about 110 ms time to first byte, and its server side aggregates 14+ third-party REST sources behind 76 API routes.

## Related

* [Computer Networks index](README.md)
* Previous: [Sockets and Network Programming](10_Sockets.md)
* [The OSI and TCP/IP Layers](01_Layers.md)

## Sources

Kurose and Ross, *Computer Networking: A Top-Down Approach* (8th ed.), ch. 6.7 ("Retrospective: a day in the life of
a web page request") and ch. 2-3. Ilya Grigorik, *High Performance Browser Networking* (O'Reilly, free online), ch. 1-4
(latency, TCP, TLS) and ch. 10-12 (browser networking, HTTP/2). Google web.dev, "How browsers work" and "Core Web
Vitals".
