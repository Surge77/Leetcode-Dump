# HTTPS, TLS and Web Security

**Subject:** Computer Networks · **Status:** Stub · **Asked by:** both

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### HTTPS and TLS

* **Goals**: confidentiality (encryption), integrity (MACs), authentication (certificates).
* **Asymmetric crypto** (key exchange, ECDHE) agrees on **symmetric** session keys, which an authenticated cipher (AES-GCM or ChaCha20-Poly1305) then uses to encrypt the data; symmetric crypto is used for the data because it is fast.
* **Certificates**: a CA signs "this public key belongs to example.com". The browser trusts a chain ending at a root CA it ships with. Forward secrecy (ephemeral keys) means a stolen server key can't decrypt past traffic.

### Security Questions That Come Up

* **XSS**: injected script runs in other users' browsers → escape output, Content-Security-Policy, `HttpOnly` cookies.
* **CSRF**: a forged request rides the victim's cookies → `SameSite` cookies, anti-CSRF tokens.
* **SQL injection** → parameterised queries, never string concatenation.
* **DDoS** → rate limiting, CDN/WAF absorption, autoscaling.
* **Sessions vs JWT**: server-side session store (easy revocation) vs a signed self-contained token (stateless, hard to revoke before it expires; keep expiry short and refresh).

## Interview Questions

### Q: Walk through a TLS 1.3 handshake.

Not answered yet.

### Q: Symmetric vs asymmetric encryption, and why TLS uses both.

Not answered yet.

### Q: How does certificate validation work, and what is forward secrecy?

Not answered yet.

### Q: XSS vs CSRF vs SQL injection, and the fix for each.

Not answered yet.

### Q: Sessions vs JWTs?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Candidates: [AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) (HMAC-SHA256 webhook verification) and Uptick (SSRF and DNS rebinding defences).

## Related

* [Computer Networks index](README.md)
* Previous: [HTTP, REST and Real-Time Transports](08_HTTP_and_REST.md)
* Next: [Sockets and Network Programming](10_Sockets.md)

## Sources

Kurose and Ross, *Computer Networking: A Top-Down Approach* (8th ed.), ch. 8.
