# HTTP, REST and Real-Time Transports

**Subject:** Computer Networks · **Status:** Draft · **Asked by:** both

## One-Minute Answer

HTTP is a stateless request-response protocol: a client sends a **method** (`GET`, `POST`, `PUT`, `PATCH`,
`DELETE`), a path and **headers**, and the server returns a **status code**, headers and a body. **Safe** methods do
not change state (`GET`); **idempotent** ones have the same effect whether sent once or many times (`GET`, `PUT`,
`DELETE`), which makes them safe to retry; `POST` is neither. **Caching** uses `Cache-Control`, and validators
(`ETag`/`If-None-Match`) let the server answer `304 Not Modified` with no body. HTTP/1.1 reuses connections,
HTTP/2 multiplexes many streams over one TCP connection, and HTTP/3 runs over QUIC to avoid TCP head-of-line
blocking. **REST** is a style that models resources as URLs operated on with these methods. For server-pushed data,
use **WebSockets** (full duplex), **SSE** (server to client stream) or long polling.

## Core Idea

```text
GET /api/orders/42 HTTP/1.1                    HTTP/1.1 200 OK
Host: shop.example.com                         Content-Type: application/json
Accept: application/json                       Cache-Control: private, max-age=60
Authorization: Bearer eyJhbGciOi...            ETag: "v7"
If-None-Match: "v6"                            Content-Length: 58

                                               {"id": 42, "status": "shipped", "total": 1299}
```

Request line, headers, blank line, optional body; the response mirrors it with a status line.

## Details

### HTTP

* **Methods**: `GET` (read, safe, idempotent), `POST` (create or act, not idempotent), `PUT` (replace, idempotent), `PATCH` (partial update), `DELETE` (idempotent). *Idempotent* = repeating it has the same effect as doing it once, so it is safe to retry.
* **Status codes**: `200` OK, `201` Created, `204` No Content, `301`/`308` permanent redirect, `302`/`307` temporary, `304` Not Modified, `400` Bad Request, `401` unauthenticated (send credentials), `403` forbidden (the server refuses, whoever you are; logging in again will not help), `404`, `409` Conflict, `429` Too Many Requests, `500`, `502` Bad Gateway (the proxy got a bad answer from upstream), `503` Unavailable, `504` Gateway Timeout.
* **Versions**: HTTP/1.1 = keep-alive reuses the connection, and pipelining lets a client send several requests before the responses arrive, but responses must come back in request order, so one slow response blocks the rest (browsers disable pipelining). HTTP/2 = many streams multiplexed over one TCP connection, binary framing, header compression. HTTP/3 = HTTP/2's ideas over QUIC (UDP), no TCP head-of-line blocking, faster handshakes.
* **Caching**: `Cache-Control: max-age=3600`, `no-cache` (revalidate first), `no-store` (never cache). Validators: `ETag` + `If-None-Match`, or `Last-Modified` + `If-Modified-Since`, give `304` with no body.
* **Cookies** carry session state over a stateless protocol: `HttpOnly` (no JS access, limits XSS damage), `Secure` (HTTPS only), `SameSite=Lax/Strict` (limits CSRF).
* **CORS**: the browser blocks cross-origin reads unless the server answers with `Access-Control-Allow-Origin`. Non-simple requests send an `OPTIONS` preflight first. CORS is enforced by browsers, not servers, so it is not an auth mechanism.
* **REST vs WebSocket vs SSE vs long polling**: request/response vs a full-duplex persistent connection (chat, collaboration) vs a server → client stream over HTTP (live feeds) vs a held-open request (fallback).

### Conditional requests, run against a real local server

```python
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    etag = '"v7"'

    def do_GET(self):
        if self.headers.get("If-None-Match") == self.etag:
            self.send_response(304)                     # client's copy is current: no body
            self.send_header("ETag", self.etag)
            self.end_headers()
            return
        body = b'{"id": 42, "status": "shipped"}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("ETag", self.etag)
        self.send_header("Cache-Control", "private, max-age=60")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):                       # keep test output quiet
        pass


server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)          # port 0: any free port
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/api/orders/42"
try:
    with urllib.request.urlopen(url, timeout=5) as first:
        assert first.status == 200 and first.headers["ETag"] == '"v7"'
        assert first.read() == b'{"id": 42, "status": "shipped"}'
    revalidate = urllib.request.Request(url, headers={"If-None-Match": '"v7"'})
    try:
        urllib.request.urlopen(revalidate, timeout=5)
        raise AssertionError("expected 304")
    except urllib.error.HTTPError as err:              # urllib reports 304 as an "error" with no body
        assert err.code == 304
finally:
    server.shutdown()
    server.server_close()
```

### REST in practice

| Action | Request | Success status | Idempotent? |
|---|---|---|---|
| List orders | `GET /orders?status=open&page=2` | 200 | yes |
| Read one | `GET /orders/42` | 200, or 404 | yes |
| Create | `POST /orders` | 201 with `Location: /orders/43` | no (use an `Idempotency-Key` header to make retries safe) |
| Replace | `PUT /orders/42` | 200 or 204 | yes |
| Partial update | `PATCH /orders/42` | 200 | not necessarily |
| Delete | `DELETE /orders/42` | 204 (repeat: 404 or 204, same end state) | yes |

REST constraints: stateless requests (each carries everything needed, such as a token), uniform interface (resources
named by URLs, manipulated through standard methods and representations), cacheable responses, a layered system.
Version APIs (`/v1/`), paginate lists, and return structured errors with the right status codes.

### HTTP versions

* **HTTP/1.1:** text protocol; persistent connections (keep-alive); responses must come back in order, so browsers
  open about six connections per host to parallelize.
* **HTTP/2:** binary framing, many concurrent streams on one TCP connection, header compression (HPACK), server
  push (now deprecated). Fixes HTTP-level head-of-line blocking but a lost TCP segment still stalls every stream.
* **HTTP/3:** HTTP over QUIC (UDP): streams are independent at the transport level, the transport and TLS handshakes
  are combined (1-RTT, 0-RTT on resumption), and connections survive network changes (Wi-Fi to mobile).

### Proxies, Load Balancers, CDNs

* **Forward proxy** acts for clients (corporate filtering). **Reverse proxy** acts for servers (TLS termination, caching, routing): nginx, Envoy.
* **L4 load balancer** routes by IP/port (fast, protocol-agnostic). **L7** routes by HTTP content (path, header, cookie), so it can do sticky sessions and canary releases.
* Algorithms: round robin, least connections, consistent hashing (keeps a key on the same server as servers come and go).
* **CDN**: edge servers cache static content close to users; the origin is hit only on a miss.

## Interview Questions

### Q: HTTP methods: which are safe and which are idempotent?

Safe (no side effects intended): `GET`, `HEAD`, `OPTIONS`. Idempotent (repeating has the same effect as doing it once):
the safe methods plus `PUT` and `DELETE`. `POST` is neither, and `PATCH` is not guaranteed to be idempotent
(`{"op": "increment"}` is not). Idempotency matters because clients, proxies and load balancers retry requests after
timeouts.

*Follow-ups:* how do you make `POST /payments` retry-safe (an idempotency key stored with a unique constraint; a
repeated key returns the first result).

### Q: Status codes you must know, including 401 vs 403 and 502 vs 504.

2xx success (200, 201 Created, 204 No Content); 3xx redirection (301/308 permanent, 302/307 temporary, 304 Not
Modified); 4xx client errors (400, 401, 403, 404, 409 Conflict, 422, 429 Too Many Requests); 5xx server errors (500,
502, 503, 504). 401 means not authenticated: send valid credentials. 403 means the server refuses whoever you are. 502
means a gateway or proxy got an invalid response from the upstream server; 504 means the upstream did not answer in
time.

*Follow-ups:* 301 vs 308 (308 forbids changing the method, so a `POST` stays a `POST`).

### Q: HTTP/1.1 vs HTTP/2 vs HTTP/3?

HTTP/1.1 is text-based with persistent connections, but responses on a connection are strictly ordered, so browsers
open several connections. HTTP/2 is binary and multiplexes many streams over one TCP connection with header
compression, yet a single lost packet still blocks all streams at the TCP level. HTTP/3 maps HTTP onto QUIC over UDP,
so streams are independent, handshakes are faster and connections migrate across networks.

*Follow-ups:* why did HTTP/3 choose UDP instead of changing TCP (TCP is implemented in kernels and middleboxes that
are slow to change; QUIC lives in user space).

### Q: How do Cache-Control, ETag and 304 work together?

`Cache-Control: max-age=60` lets the client reuse a response for 60 seconds without asking. After that, it revalidates:
it sends the stored `ETag` in `If-None-Match`; if the resource is unchanged the server replies `304 Not Modified`
with no body, saving bandwidth, otherwise `200` with the new content and a new `ETag`. `no-cache` forces revalidation
every time; `no-store` forbids storing at all; `private` limits caching to the browser.

*Follow-ups:* `Last-Modified` and `If-Modified-Since` (the time-based validator, with one-second resolution).

### Q: REST vs WebSocket vs SSE vs long polling?

REST is request-response: the client asks, the server answers. WebSocket upgrades an HTTP connection to a persistent,
full-duplex channel for chat, multiplayer and collaborative editing. Server-Sent Events keep an HTTP response open and
stream events from server to client only, with automatic reconnection, good for feeds and notifications. Long polling
holds each request open until there is news, then the client immediately asks again, a fallback when nothing else
works.

*Follow-ups:* what does a WebSocket cost a server (one long-lived connection per client, so scaling needs connection-
aware load balancing and a pub/sub layer between servers).

### Q: What is CORS, and why is it not an authentication mechanism?

Browsers block a page from reading responses from another origin unless the server allows it with
`Access-Control-Allow-Origin`; non-simple requests first send an `OPTIONS` preflight. It protects users' browsers
from malicious pages reading data with the user's cookies. It does nothing against non-browser clients such as `curl`
or another server, which ignore CORS, so APIs still need authentication and authorization.

*Follow-ups:* why is `Access-Control-Allow-Origin: *` not allowed with credentials (it would let any site read
authenticated responses).

## Gotchas

* `PUT` replaces the whole resource; sending a partial body with `PUT` wipes the missing fields.
* Retries plus a non-idempotent `POST` equal duplicate orders.
* `204 No Content` must not have a body.
* Putting secrets or personal data in URLs leaks them into logs and browser history; use headers or the body.

## Where I Used It

* The Dream Monks Frappe CRM integration (my internship) is a NestJS service that syncs users, organizations and
  products into Frappe CRM over REST. Writes are idempotent and every call is recorded in a PostgreSQL audit log,
  covered by 138 Jest tests.
* [CollabBoard](https://github.com/Surge77/collabboard) syncs boards in real time over WebSockets through Liveblocks.

## Related

* [Computer Networks index](README.md)
* Previous: [DNS](07_DNS.md)
* Next: [HTTPS, TLS and Web Security](09_TLS_and_Web_Security.md)
* [System Design: Reliability](../System_Design/08_Reliability_and_Rate_Limiting.md) for idempotency keys and retries.

## Sources

Kurose and Ross, *Computer Networking: A Top-Down Approach* (8th ed.), ch. 2.2 (the web and HTTP: persistent
connections, message format, cookies, web caching, conditional GET, HTTP/2). RFC 9110 (HTTP semantics: methods, status
codes, conditional requests), RFC 9111 (HTTP caching), RFC 9113 (HTTP/2), RFC 9114 (HTTP/3), RFC 6455 (WebSocket).
Fielding, *Architectural Styles and the Design of Network-based Software Architectures* (2000), ch. 5 (REST).
