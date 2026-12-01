# HTTPS, TLS and Web Security

**Subject:** Computer Networks · **Status:** Draft · **Asked by:** both

## One-Minute Answer

HTTPS is HTTP inside **TLS**, which gives three guarantees: **confidentiality** (encryption), **integrity**
(tampering is detected) and **authentication** (you are talking to the real `example.com`). In the TLS 1.3 handshake
the client sends supported ciphers and a key share; the server replies with its key share and a **certificate**
signed by a certificate authority. The client verifies the certificate chain up to a root it trusts and checks the
hostname, and both sides derive the same **symmetric session keys** with **ephemeral Diffie-Hellman**. Asymmetric
cryptography sets up trust and keys; fast symmetric ciphers (AES-GCM, ChaCha20-Poly1305) encrypt the data. Ephemeral
keys give **forward secrecy**. On top of a secure channel, web apps still have to stop **XSS**, **CSRF**, **SQL
injection** and **SSRF**.

## Core Idea

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    C->>S: ClientHello: TLS versions, cipher suites, key share (ECDHE public key)
    S->>C: ServerHello: chosen cipher, key share
    Note over C,S: both compute the shared secret, derive handshake keys
    S->>C: {Certificate, CertificateVerify (signature), Finished}  (encrypted)
    C->>C: verify chain to a trusted root, hostname, validity, signature
    C->>S: {Finished}
    C->>S: {HTTP request}  (application data, symmetric encryption)
```

TLS 1.3 needs one round trip before data flows (zero on resumption, with replay caveats); TLS 1.2 needed two.

## Details

### HTTPS and TLS

* **Goals**: confidentiality (encryption), integrity (MACs), authentication (certificates).
* **Asymmetric crypto** (key exchange, ECDHE) agrees on **symmetric** session keys, which an authenticated cipher (AES-GCM or ChaCha20-Poly1305) then uses to encrypt the data; symmetric crypto is used for the data because it is fast.
* **Certificates**: a CA signs "this public key belongs to example.com". The browser trusts a chain ending at a root CA it ships with. Forward secrecy (ephemeral keys) means a stolen server key can't decrypt past traffic.

### Symmetric vs asymmetric

| | Symmetric (AES, ChaCha20) | Asymmetric (RSA, ECDSA, ECDHE) |
|---|---|---|
| Keys | One shared secret | A public and private key pair |
| Speed | Very fast, hardware-accelerated | Hundreds to thousands of times slower |
| Problem it solves | Bulk encryption | Key exchange without a prior secret, and digital signatures |
| Role in TLS | Encrypts every record | ECDHE agrees on the secret; the certificate's key signs the handshake |

**Hashing** (SHA-256) is one-way and keyed hashing (**HMAC**) proves integrity and origin with a shared secret.
**Passwords** are stored with slow, salted hashes (bcrypt, scrypt, Argon2), never encrypted or plain SHA-256.

### Verifying a webhook with HMAC

```python
import hashlib
import hmac

secret = b"webhook-shared-secret"
body = b'{"action": "opened", "pull_request": 7}'
signature = "sha256=" + hmac.new(secret, body, hashlib.sha256).hexdigest()   # the sender adds this header


def verify(body, header):
    expected = "sha256=" + hmac.new(secret, body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, header)       # constant time: no timing side channel


assert verify(body, signature)
assert not verify(body.replace(b"7", b"8"), signature)                 # tampered body
assert not verify(body, "sha256=" + "0" * 64)                           # forged signature
```

### SQL injection, and the fix

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("CREATE TABLE users (name TEXT, is_admin INT); INSERT INTO users VALUES ('asha', 1), ('ravi', 0);")
attack = "nobody' OR '1'='1"

unsafe = db.execute(f"SELECT name FROM users WHERE name = '{attack}'").fetchall()    # string concatenation
assert unsafe == [("asha",), ("ravi",)]                                              # every row leaked

safe = db.execute("SELECT name FROM users WHERE name = ?", (attack,)).fetchall()    # parameterized query
assert safe == []                                                                    # input treated as data
```

### The usual web attacks

| Attack | What happens | Defences |
|---|---|---|
| XSS | Attacker's script runs in other users' browsers (stored in a comment, reflected from a URL) | Escape output by context, Content-Security-Policy, `HttpOnly` cookies, sanitize HTML |
| CSRF | A malicious site makes the victim's browser send a request that carries their cookies | `SameSite` cookies, anti-CSRF tokens, checking `Origin` |
| SQL injection | Input changes the structure of a query | Parameterized queries, least-privilege database accounts |
| SSRF | The server is tricked into fetching an internal URL (cloud metadata, admin panels) | Allow-lists, resolve the host once and block private ranges, guard against DNS rebinding |
| Man in the middle | Traffic intercepted on the network | TLS everywhere, HSTS, certificate validation |
| Credential stuffing, brute force | Leaked passwords tried at scale | Rate limiting, MFA, breached-password checks |

### Security Questions That Come Up

* **XSS**: injected script runs in other users' browsers → escape output, Content-Security-Policy, `HttpOnly` cookies.
* **CSRF**: a forged request rides the victim's cookies → `SameSite` cookies, anti-CSRF tokens.
* **SQL injection** → parameterised queries, never string concatenation.
* **DDoS** → rate limiting, CDN/WAF absorption, autoscaling.
* **Sessions vs JWT**: server-side session store (easy revocation) vs a signed self-contained token (stateless, hard to revoke before it expires; keep expiry short and refresh).

## Interview Questions

### Q: Walk through a TLS 1.3 handshake.

The client sends ClientHello with supported versions, cipher suites and an ephemeral key share. The server picks a
cipher, sends its key share, and both compute a shared secret with elliptic-curve Diffie-Hellman; from here
everything is encrypted. The server sends its certificate and a signature over the handshake proving it holds the
certificate's private key, then Finished; the client verifies the chain, hostname and signature and sends Finished.
Application data flows after one round trip.

*Follow-ups:* what changed from TLS 1.2 (one fewer round trip, RSA key exchange and weak ciphers removed, more of the
handshake encrypted).

### Q: Symmetric vs asymmetric encryption, and why TLS uses both.

Symmetric encryption uses one shared key and is fast, but two parties who have never met cannot agree on a key
securely with it alone. Asymmetric cryptography uses key pairs and can establish a shared secret over an open network
and prove identity with signatures, but it is slow. TLS uses asymmetric cryptography once per connection to
authenticate the server and agree on keys, then symmetric authenticated encryption for all the data.

*Follow-ups:* what is a digital signature (a hash of the data encrypted, conceptually, with the private key; anyone can
verify it with the public key).

### Q: How does certificate validation work, and what is forward secrecy?

The server presents its certificate and intermediates. The client checks each signature up to a root certificate in
its trust store, that the certificate is within its validity dates and not revoked, and that the hostname matches the
certificate's subject alternative names. Forward secrecy means each session's keys come from ephemeral Diffie-Hellman
keys that are discarded afterwards, so stealing the server's long-term private key later does not decrypt recorded
past traffic.

*Follow-ups:* what is certificate pinning (an app accepting only specific keys, defeating interception by a rogue CA
but complicating key rotation).

### Q: XSS vs CSRF vs SQL injection, and the fix for each.

XSS injects script into pages other users load, so it runs with their session; fix it by escaping output for its
context, a Content-Security-Policy, and `HttpOnly` cookies. CSRF makes a victim's browser send an authenticated
request from another site; fix it with `SameSite` cookies and anti-CSRF tokens. SQL injection lets input rewrite a
query; fix it with parameterized queries, never string concatenation.

*Follow-ups:* does HTTPS prevent any of these (no; TLS protects data in transit, not the application's logic).

### Q: Sessions vs JWTs?

A session stores state on the server and gives the browser an opaque id in a cookie; revoking access is deleting
the session, but every request needs a session store lookup. A JWT is a signed, self-contained token carrying claims;
any server with the key can verify it without a lookup, which suits distributed systems, but it cannot be revoked
before it expires unless you add a deny-list. Keep JWT lifetimes short and pair them with refresh tokens.

*Follow-ups:* where to store a token in the browser (an `HttpOnly`, `Secure`, `SameSite` cookie is safer than
`localStorage`, which any XSS can read).

## Gotchas

* HTTPS encrypts the path, headers and body, but the hostname is visible (SNI, unless Encrypted Client Hello) and so
  are IP addresses and timing.
* Comparing signatures with `==` leaks timing; use a constant-time comparison.
* CORS is not authentication.
* Base64 is encoding, not encryption.

## Where I Used It

* [AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) verifies every GitHub webhook with HMAC-SHA256
  before processing it, the pattern in the code above.
* Uptick, my uptime monitor, fetches URLs that users submit, so it guards against SSRF and DNS rebinding. Otherwise a
  user could point a probe at internal addresses.

## Related

* [Computer Networks index](README.md)
* Previous: [HTTP, REST and Real-Time Transports](08_HTTP_and_REST.md)
* Next: [Sockets and Network Programming](10_Sockets.md)
* [DNS](07_DNS.md) for rebinding and cache poisoning.

## Sources

Kurose and Ross, *Computer Networking: A Top-Down Approach* (8th ed.), ch. 8 (security: cryptography, integrity and
digital signatures, end-point authentication, TLS, firewalls). RFC 8446 (TLS 1.3), RFC 2104 (HMAC). OWASP Top 10 and
OWASP Cheat Sheet Series (XSS, CSRF, SQL injection, SSRF).
