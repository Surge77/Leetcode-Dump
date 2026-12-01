# CSR, SSR, SSG and Next.js

**Subject:** Web and Full-Stack Fundamentals · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Where and when HTML is produced decides speed, SEO and freshness. **Client-side rendering (CSR)**: the server sends a
nearly empty page and JavaScript builds the UI in the browser: simple hosting and rich interactivity, but a slow first
paint and weak SEO. **Server-side rendering (SSR)**: the server renders HTML per request with fresh data, then the
browser **hydrates** it (attaches React's event handlers): fast first content and good SEO, at a server cost per
request. **Static site generation (SSG)**: HTML built once at build time and served from a CDN: fastest and cheapest,
but stale until rebuilt. **Incremental static regeneration (ISR)**: static pages regenerated in the background after a
revalidation interval or on demand. Next.js's App Router adds **React Server Components** (components that run only on
the server and send no JavaScript) and **streaming** with Suspense, mixing these strategies per route and even per
component.

## Core Idea

| Strategy | HTML produced | Data freshness | First paint | SEO | Server cost | Fits |
|---|---|---|---|---|---|---|
| CSR | In the browser | Live (fetched by the client) | Slow (download + run JS) | Weak | Minimal | Dashboards behind login |
| SSR | On each request | Live per request | Fast | Strong | Per request | Personalized or fast-changing pages |
| SSG | At build time | As of the last build | Fastest (CDN) | Strong | None per request | Docs, blogs, marketing |
| ISR | At build, then regenerated | Up to N seconds old, or on-demand | Fastest | Strong | Occasional | Product pages, listings |
| Streaming + RSC | Server, sent in chunks | Live | Fast, shell first | Strong | Per request | Pages with slow parts |

## Details

### Stale-while-revalidate (how ISR serves fast and stays fresh), simulated

```javascript
const assert = require('node:assert');

function createIsrCache(render, revalidateSeconds) {
  const pages = new Map();                       // path -> { html, builtAt }
  let rebuilds = 0;
  return {
    get(path, now) {
      const page = pages.get(path);
      if (!page) {                               // first request: render now (blocking)
        const fresh = { html: render(path, now), builtAt: now };
        pages.set(path, fresh);
        rebuilds++;
        return { html: fresh.html, status: 'MISS' };
      }
      if (now - page.builtAt >= revalidateSeconds) {
        const stale = page.html;                 // serve the stale page immediately...
        pages.set(path, { html: render(path, now), builtAt: now });   // ...and regenerate for the next visitor
        rebuilds++;
        return { html: stale, status: 'STALE' };
      }
      return { html: page.html, status: 'HIT' };
    },
    get rebuilds() { return rebuilds; },
  };
}

let price = 499;
const cache = createIsrCache((path, now) => `${path}: Rs ${price} (built at ${now}s)`, 60);

assert.strictEqual(cache.get('/product/7', 0).status, 'MISS');
assert.strictEqual(cache.get('/product/7', 30).status, 'HIT');
price = 449;                                     // the database changes
const served = cache.get('/product/7', 61);      // after the revalidation window
assert.strictEqual(served.status, 'STALE');
assert.ok(served.html.includes('Rs 499'));       // this visitor still gets the old page, instantly
const next = cache.get('/product/7', 62);
assert.strictEqual(next.status, 'HIT');
assert.ok(next.html.includes('Rs 449'));         // the following visitor gets the regenerated page
assert.strictEqual(cache.rebuilds, 2);
```

### Hydration

SSR sends HTML so the user sees content early, but buttons do nothing until React loads the JavaScript, re-renders
the same tree in the browser and attaches handlers: **hydration**. If the server and client render different output
(dates, random ids, `window` checks), React reports a **hydration mismatch**. Large pages pay hydration cost in
interaction latency, which is the problem Server Components, partial hydration and streaming address.

### Next.js App Router essentials

* **Server Components by default:** they can fetch data and read secrets directly on the server, and ship zero
  JavaScript. Add `'use client'` only to components needing state, effects or browser APIs.
* **Route segments** in `app/` folders with `page.tsx`, `layout.tsx` (shared, persists across navigation),
  `loading.tsx` (streamed fallback) and `error.tsx`.
* **Data fetching and caching:** fetch in Server Components; choose static, revalidated (`revalidate` interval, or
  `revalidatePath`/`revalidateTag` on demand) or dynamic rendering per route. Caching defaults have changed between
  Next.js versions, so check the version's documentation.
* **Route Handlers** (`app/api/.../route.ts`) for API endpoints; **Server Actions** for form mutations from the client.
* **Middleware** runs before a request is handled (redirects, auth checks, rewrites).
* **Streaming:** wrap slow parts in `<Suspense>` so the page shell arrives first and slow sections stream in.

## Interview Questions

### Q: CSR vs SSR vs SSG: when would you use each?

CSR for highly interactive apps behind a login where SEO does not matter (admin dashboards). SSR for pages that must be
fresh per request and indexable, or personalized (search results, a logged-in home feed). SSG for content that changes
rarely and must be very fast and cheap (documentation, blogs, landing pages); ISR when that content changes occasionally
(product pages). Modern frameworks let you choose per route.

*Follow-ups:* how does each affect Core Web Vitals (SSG/SSR improve LCP; heavy hydration or CSR bundles hurt INP).

### Q: What is hydration, and what causes hydration errors?

Hydration is React running in the browser over server-rendered HTML to attach event handlers and make it interactive,
reusing the existing DOM. Errors happen when the client's first render differs from the server's HTML: using
`Date.now()`, random values, `typeof window` branches or locale-dependent formatting during render, or invalid HTML
nesting. Fix by rendering the same output on both sides and moving browser-only logic into effects.

*Follow-ups:* what is the cost of hydration (the full component JavaScript must download and run before the page is
interactive).

### Q: What are React Server Components?

Components that render only on the server: they can access databases, files and secrets directly, and their code is never
sent to the browser, only their rendered output. Client Components (`'use client'`) handle interactivity and are hydrated.
Composing them lets most of a page ship no JavaScript, while interactive islands remain. They are not the same as SSR,
which renders client components to HTML and still hydrates them all.

*Follow-ups:* can a Server Component use `useState` (no; state and effects need a Client Component).

### Q: How does ISR work?

Pages are generated statically and cached. After the revalidation interval, the next request still gets the cached
(stale) page immediately, while the framework regenerates it in the background; later requests get the fresh version.
On-demand revalidation triggers regeneration when data changes (for example from a CMS webhook). This is the
stale-while-revalidate pattern applied to whole pages.

*Follow-ups:* the trade-off (one visitor per window sees stale data; choose the interval by how stale the page may be).

## Gotchas

* Putting `'use client'` at the top of a large tree sends all of it to the browser.
* Reading cookies or headers makes a route dynamic, which can silently disable static rendering.
* Secrets in Client Components (or in `NEXT_PUBLIC_` variables) are visible to every user.
* SSR does not make slow APIs fast; it moves the wait to the server, so stream and cache.

## Where I Used It

[DevTrends](https://github.com/Surge77/DevTrends) and [CollabBoard](https://github.com/Surge77/collabboard) are Next.js 16
apps deployed on Vercel. DevTrends serves its pages at about 110 ms time to first byte, which depends directly on these
rendering and caching choices.

## Related

* [Web index](README.md)
* Previous: [React Rendering and Hooks](05_React_Rendering_and_Hooks.md)
* Next: [Authentication: Sessions, JWT and OAuth](07_Auth_Sessions_JWT_OAuth.md)
* [System Design: Caching](../System_Design/03_Caching.md) and [Blob Storage, CDNs and Search](../System_Design/09_Storage_CDN_Search.md)

## Sources

Next.js documentation, "Rendering" (Server and Client Components, static and dynamic rendering, streaming),
"Incremental Static Regeneration" and "Caching". react.dev, "Server Components" and `hydrateRoot`. web.dev, "Rendering
on the Web" (Jason Miller and Addy Osmani). RFC 5861 (HTTP `stale-while-revalidate`).
