# What Happens When You Type a URL

**Subject:** Computer Networks · **Status:** Stub · **Asked by:** both

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### What Happens When You Type a URL

1. **Parse** the URL: scheme (`https`), host (`example.com`), port (443 by default), path, query.
2. **DNS**: browser cache → OS cache → the resolver (your ISP or 1.1.1.1). On a miss the resolver asks a root server → the `.com` TLD server → the domain's authoritative server, and gets an `A` (IPv4) or `AAAA` (IPv6) record. The answer is cached for its **TTL**.
3. **TCP**: three-way handshake `SYN → SYN-ACK → ACK` to the server's IP on port 443. (HTTP/3 uses QUIC over UDP instead.)
4. **TLS 1.3**: client hello (supported ciphers, key share) → server hello + certificate. The client checks the certificate chain against its trusted roots and the hostname, both sides derive session keys, and encrypted traffic starts after one round trip.
5. **HTTP request**: `GET /path` with headers (`Host`, cookies, `Accept-Encoding`). A load balancer or reverse proxy may route it to one of many servers. The response comes back with a status code, headers (`Cache-Control`, `Set-Cookie`) and a body.
6. **Render**: parse HTML → DOM, CSS → CSSOM, run JS, fetch sub-resources (often from a CDN, reusing the connection), lay out, paint.

Follow-ups to expect: *where can caching happen?* (browser, CDN, reverse proxy, application, database), *why is the second visit faster?* (DNS, TLS session resumption, HTTP cache), *what if DNS fails?*

## Interview Questions

### Q: Walk through everything from pressing Enter to the page rendering.

Not answered yet.

### Q: Where can caching happen along the way?

Not answered yet.

### Q: Why is the second visit faster?

Not answered yet.

### Q: What breaks if DNS fails, and what does the user see?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [Computer Networks index](README.md)
* Previous: [Sockets and Network Programming](10_Sockets.md)

## Sources

Kurose and Ross, *Computer Networking: A Top-Down Approach* (8th ed.), ch. 1-3.
