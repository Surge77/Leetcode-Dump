# Authentication: Sessions, JWT and OAuth

**Subject:** Web and Full-Stack Fundamentals · **Status:** Draft · **Asked by:** both

## One-Minute Answer

**Authentication** proves who the user is; **authorization** decides what they may do. Passwords are stored as slow,
salted hashes (bcrypt, scrypt, Argon2), never encrypted or in plain text. After login, the server remembers the user in
one of two ways. **Sessions:** a random session id in an `HttpOnly`, `Secure`, `SameSite` cookie points to server-side
state, so logout and revocation are instant. **JWTs:** a signed token (`header.payload.signature`) carrying claims
such as user id and expiry, verifiable by any service with the key and no lookup, but hard to revoke, so keep access
tokens short-lived and pair them with refresh tokens. **OAuth 2.0** lets an app act on a user's behalf at another
service without seeing their password (authorization code flow with **PKCE**); **OpenID Connect** adds an ID token on
top of it for "Sign in with Google".

## Core Idea

```mermaid
sequenceDiagram
    participant U as User's browser
    participant App as Your app (client)
    participant IdP as Google (authorization server)
    U->>App: click "Sign in with Google"
    App->>U: redirect to IdP with client_id, scope, state, code_challenge (PKCE)
    U->>IdP: log in, consent
    IdP->>U: redirect back to App with ?code=...&state=...
    U->>App: code + state (App checks state)
    App->>IdP: exchange code + code_verifier (+ client secret) for tokens
    IdP-->>App: access token, ID token (OIDC), refresh token
    App->>U: set your own session cookie
```

## Details

### JWT signing and password hashing, checked in Node.js

```javascript
const assert = require('node:assert');
const crypto = require('node:crypto');

const b64url = buf => Buffer.from(buf).toString('base64url');
const SECRET = 'server-side-secret';

function signJwt(payload) {
  const header = b64url(JSON.stringify({ alg: 'HS256', typ: 'JWT' }));
  const body = b64url(JSON.stringify(payload));
  const sig = crypto.createHmac('sha256', SECRET).update(`${header}.${body}`).digest('base64url');
  return `${header}.${body}.${sig}`;
}

function verifyJwt(token, nowSeconds) {
  const [header, body, sig] = token.split('.');
  const expected = crypto.createHmac('sha256', SECRET).update(`${header}.${body}`).digest('base64url');
  if (sig.length !== expected.length || !crypto.timingSafeEqual(Buffer.from(sig), Buffer.from(expected))) {
    throw new Error('bad signature');
  }
  const claims = JSON.parse(Buffer.from(body, 'base64url').toString());
  if (claims.exp <= nowSeconds) throw new Error('expired');
  return claims;
}

const token = signJwt({ sub: 'user-42', role: 'customer', exp: 1_000 + 900 });   // 15-minute access token
assert.strictEqual(verifyJwt(token, 1_000).sub, 'user-42');
assert.throws(() => verifyJwt(token, 2_000), /expired/);

const [h, , s] = token.split('.');
const forged = `${h}.${b64url(JSON.stringify({ sub: 'user-42', role: 'admin', exp: 9e9 }))}.${s}`;
assert.throws(() => verifyJwt(forged, 1_000), /bad signature/);       // changing claims breaks the signature
assert.strictEqual(JSON.parse(Buffer.from(token.split('.')[1], 'base64url')).role, 'customer');   // readable by anyone

// Passwords: slow salted hash, compared in constant time
const salt = crypto.randomBytes(16);
const stored = crypto.scryptSync('correct horse', salt, 64);
const check = attempt => crypto.timingSafeEqual(crypto.scryptSync(attempt, salt, 64), stored);
assert.ok(check('correct horse') && !check('Correct horse'));

// PKCE: the app proves it started the flow without sending a secret through the browser
const verifier = b64url(crypto.randomBytes(32));
const challenge = crypto.createHash('sha256').update(verifier).digest('base64url');
assert.strictEqual(crypto.createHash('sha256').update(verifier).digest('base64url'), challenge);
```

The payload is only **encoded**, not encrypted: never put secrets or personal data in a JWT you would not show the user.

### Sessions vs JWTs

| | Server sessions | JWT access tokens |
|---|---|---|
| State | On the server (Redis, database) | In the token (self-contained) |
| Revocation | Delete the session: instant | Wait for expiry, or keep a deny-list (which reintroduces state) |
| Scaling | Needs a shared session store | Any service with the key can verify |
| Size per request | Small cookie | Larger header |
| Typical use | Web apps with one backend | APIs, mobile clients, service-to-service |

Common hybrid: short-lived access token (minutes) plus a long-lived, rotated, revocable **refresh token** stored securely
(an `HttpOnly` cookie), or plain sessions for a single web app.

### OAuth 2.0 and OpenID Connect

* **Roles:** resource owner (user), client (your app), authorization server (issues tokens), resource server (the API).
* **Authorization code + PKCE** is the recommended flow for web, mobile and single-page apps; the implicit flow and the
  password grant are deprecated. **Client credentials** is for machine-to-machine calls.
* **Scopes** limit what a token can do (`read:orders`); **state** protects against CSRF in the redirect; **PKCE**
  (`code_verifier` / `code_challenge`) stops a stolen authorization code being exchanged by an attacker.
* **OAuth is authorization** (access to an API); **OIDC** adds authentication: an **ID token** (a JWT about the user)
  and a userinfo endpoint. "Sign in with Google" is OIDC.

### Authorization

Check permissions on the server for every request: role-based access control (admin, staff, customer), attribute or
ownership checks ("this order belongs to this user"), and never trust roles or ids sent by the client. Broken access
control is consistently the top web vulnerability in the OWASP Top 10.

## Interview Questions

### Q: Session-based vs token-based (JWT) authentication?

Session-based auth stores state on the server and gives the browser an opaque id in a secure cookie; it is simple and
revocable, but every server needs the session store. Token-based auth issues a signed JWT that carries claims, so any
service can verify it statelessly, which suits APIs and microservices, but tokens cannot be revoked before expiry without
extra state. Use short-lived access tokens with refresh tokens, or sessions for a single web application.

*Follow-ups:* how do you log a user out with JWTs (delete the client's tokens, revoke the refresh token, and keep access
tokens short-lived or deny-listed).

### Q: What is inside a JWT, and is it secure?

Three base64url parts: a header (algorithm), a payload of claims (`sub`, `exp`, `iat`, roles) and a signature over the
first two. The signature makes it tamper-evident, not secret: anyone can decode the payload. It is secure if the
signature is verified with a fixed, expected algorithm and strong key, `exp` and audience are checked, tokens are
short-lived and sent over HTTPS, and no sensitive data is in the payload.

*Follow-ups:* the `alg: none` attack (libraries that trusted the header's algorithm accepted unsigned tokens; always pin
the algorithm).

### Q: Explain the OAuth 2.0 authorization code flow with PKCE.

The app redirects the user to the authorization server with its client id, requested scopes, a random `state` and a
`code_challenge` (the hash of a secret `code_verifier`). The user logs in and consents; the server redirects back with a
short-lived authorization code. The app checks `state`, then exchanges the code plus the `code_verifier` for tokens over
a back channel. PKCE ensures that only the app that started the flow can redeem the code.

*Follow-ups:* OAuth vs OIDC (OAuth grants API access; OIDC adds an ID token to tell the app who the user is).

### Q: Where should a browser store tokens?

Prefer an `HttpOnly`, `Secure`, `SameSite` cookie, which JavaScript cannot read, so an XSS bug cannot steal it; add CSRF
protection (SameSite, CSRF tokens). `localStorage` is readable by any script on the page, so tokens there are exposed to
XSS. For single-page apps, a backend-for-frontend that keeps tokens server-side and uses a session cookie is the
safest pattern.

*Follow-ups:* see [Browser Storage and Front-End Security](08_Browser_Storage_and_Security.md).

## Gotchas

* Hashing passwords with plain SHA-256 or MD5 is fast for attackers too; use a slow, salted algorithm.
* Checking authorization only in the UI (hiding a button) is not authorization.
* Long-lived JWTs with roles inside keep old permissions after a role change.
* Comparing tokens or hashes with `===` leaks timing; use constant-time comparison.

## Where I Used It

[CollabBoard](https://github.com/Surge77/collabboard) signs users in with Auth.js v5 OAuth (Google and GitHub).
[AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) authenticates GitHub webhooks with HMAC-SHA256
signatures, the same primitive as the HS256 JWT above.

## Related

* [Web index](README.md)
* Previous: [CSR, SSR, SSG and Next.js](06_Rendering_Strategies_and_Nextjs.md)
* Next: [Browser Storage and Front-End Security](08_Browser_Storage_and_Security.md)
* [Computer Networks: HTTPS, TLS and Web Security](../Computer_Networks/09_TLS_and_Web_Security.md)

## Sources

RFC 6749 (OAuth 2.0), RFC 7636 (PKCE), RFC 7519 (JWT), RFC 8725 (JWT best current practices), OAuth 2.0 Security Best
Current Practice (RFC 9700). OpenID Connect Core 1.0. OWASP Cheat Sheet Series: "Password Storage", "Session
Management" and "JSON Web Token". Node.js documentation, `crypto` (`createHmac`, `scrypt`, `timingSafeEqual`).
