# HTTP, REST and Real-Time Transports

**Subject:** Computer Networks · **Status:** Stub · **Asked by:** both

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### HTTP

* **Methods**: `GET` (read, safe, idempotent), `POST` (create or act, not idempotent), `PUT` (replace, idempotent), `PATCH` (partial update), `DELETE` (idempotent). *Idempotent* = repeating it has the same effect as doing it once, so it is safe to retry.
* **Status codes**: `200` OK, `201` Created, `204` No Content, `301`/`308` permanent redirect, `302`/`307` temporary, `304` Not Modified, `400` Bad Request, `401` unauthenticated (send credentials), `403` forbidden (the server refuses, whoever you are; logging in again will not help), `404`, `409` Conflict, `429` Too Many Requests, `500`, `502` Bad Gateway (the proxy got a bad answer from upstream), `503` Unavailable, `504` Gateway Timeout.
* **Versions**: HTTP/1.1 = keep-alive reuses the connection, and pipelining lets a client send several requests before the responses arrive, but responses must come back in request order, so one slow response blocks the rest (browsers disable pipelining). HTTP/2 = many streams multiplexed over one TCP connection, binary framing, header compression. HTTP/3 = HTTP/2's ideas over QUIC (UDP), no TCP head-of-line blocking, faster handshakes.
* **Caching**: `Cache-Control: max-age=3600`, `no-cache` (revalidate first), `no-store` (never cache). Validators: `ETag` + `If-None-Match`, or `Last-Modified` + `If-Modified-Since`, give `304` with no body.
* **Cookies** carry session state over a stateless protocol: `HttpOnly` (no JS access, limits XSS damage), `Secure` (HTTPS only), `SameSite=Lax/Strict` (limits CSRF).
* **CORS**: the browser blocks cross-origin reads unless the server answers with `Access-Control-Allow-Origin`. Non-simple requests send an `OPTIONS` preflight first. CORS is enforced by browsers, not servers, so it is not an auth mechanism.
* **REST vs WebSocket vs SSE vs long polling**: request/response vs a full-duplex persistent connection (chat, collaboration) vs a server → client stream over HTTP (live feeds) vs a held-open request (fallback).

### Proxies, Load Balancers, CDNs

* **Forward proxy** acts for clients (corporate filtering). **Reverse proxy** acts for servers (TLS termination, caching, routing): nginx, Envoy.
* **L4 load balancer** routes by IP/port (fast, protocol-agnostic). **L7** routes by HTTP content (path, header, cookie), so it can do sticky sessions and canary releases.
* Algorithms: round robin, least connections, consistent hashing (keeps a key on the same server as servers come and go).
* **CDN**: edge servers cache static content close to users; the origin is hit only on a miss.

## Interview Questions

### Q: HTTP methods: which are safe and which are idempotent?

Not answered yet.

### Q: Status codes you must know, including 401 vs 403 and 502 vs 504.

Not answered yet.

### Q: HTTP/1.1 vs HTTP/2 vs HTTP/3?

Not answered yet.

### Q: How do Cache-Control, ETag and 304 work together?

Not answered yet.

### Q: REST vs WebSocket vs SSE vs long polling?

Not answered yet.

### Q: What is CORS, and why is it not an authentication mechanism?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Candidates: Dream Monks Frappe CRM sync (REST, idempotent writes) and [CollabBoard](https://github.com/Surge77/collabboard) (real-time sync over WebSockets).

## Related

* [Computer Networks index](README.md)
* Previous: [DNS](07_DNS.md)
* Next: [HTTPS, TLS and Web Security](09_TLS_and_Web_Security.md)

## Sources

Kurose and Ross, *Computer Networking: A Top-Down Approach* (8th ed.), ch. 2.2.
