# Browser Rendering and Web Performance

**Subject:** Web and Full-Stack Fundamentals · **Status:** Draft · **Asked by:** product

## One-Minute Answer

To show a page the browser follows the **critical rendering path**: parse HTML into the **DOM**, parse CSS into the
**CSSOM**, combine them into the **render tree** (visible elements with computed styles), run **layout** (compute every
element's size and position), **paint** (fill in pixels) and **composite** (assemble layers on the GPU). CSS is
render-blocking and synchronous `<script>` tags are parser-blocking, so `defer`/`async` scripts and critical CSS speed up
first render. After load, changing geometry triggers **reflow** (layout) and then repaint; changing only color triggers
repaint; changing `transform` or `opacity` can skip both and only composite. Performance is measured with **Core Web
Vitals**: **LCP** (largest content visible, good ≤ 2.5 s), **INP** (interaction responsiveness, good ≤ 200 ms) and
**CLS** (layout stability, good ≤ 0.1). The big levers: ship less JavaScript, optimize images, cache, and use a CDN.

## Core Idea

```mermaid
flowchart LR
    H["HTML"] --> DOM["DOM"]
    C["CSS"] --> CSSOM["CSSOM"]
    DOM & CSSOM --> RT["Render tree"] --> L["Layout (reflow)"] --> P["Paint"] --> CO["Composite (GPU layers)"]
    JS["JavaScript"] -. "can modify DOM/CSSOM, blocks parsing if synchronous" .-> DOM
```

| Change | Work triggered | Cost |
|---|---|---|
| `width`, `height`, `top`, font size, adding elements | Layout → paint → composite | Highest |
| `color`, `background`, `box-shadow` | Paint → composite | Medium |
| `transform`, `opacity` (on their own layer) | Composite only | Lowest: animate these |

## Details

### Loading: getting to first render quickly

```html
<head>
  <link rel="preconnect" href="https://cdn.example.com">          <!-- start DNS/TCP/TLS early -->
  <link rel="preload" as="image" href="/hero.avif" fetchpriority="high">   <!-- the LCP image -->
  <style>/* critical above-the-fold CSS inlined */</style>
  <link rel="stylesheet" href="/app.css">                         <!-- render-blocking: keep it small -->
  <script src="/app.js" defer></script>                           <!-- runs after parsing, in order -->
  <script src="/analytics.js" async></script>                     <!-- runs whenever it arrives -->
</head>
<body>
  <img src="/hero.avif" width="1200" height="600" alt="...">      <!-- explicit size prevents layout shift -->
  <img src="/below-fold.webp" loading="lazy" width="400" height="300" alt="...">
</body>
```

* **`defer`** downloads in parallel and runs after the HTML is parsed, in order; **`async`** runs as soon as it
  downloads, in any order (for independent scripts such as analytics). Plain `<script>` blocks parsing.
* **Images** are usually the largest bytes: modern formats (AVIF, WebP), responsive `srcset`, correct dimensions,
  lazy-loading below the fold, a CDN.
* **JavaScript:** code-split by route, tree-shake unused code, defer non-critical scripts, and avoid shipping large
  libraries for small features.
* **Caching:** long-lived, content-hashed static assets (`app.3f9a1c.js` with `max-age=31536000, immutable`).
* **Fonts:** `font-display: swap`, preload the main font, subset it.

### Runtime: staying smooth

```js
// Layout thrashing: interleaving reads and writes forces a synchronous layout on every iteration.
for (const el of items) el.style.width = container.offsetWidth + 'px';   // read, write, read, write...

// Batch reads, then writes: one layout.
const width = container.offsetWidth;
for (const el of items) el.style.width = width + 'px';

// Animate with transform instead of top/left, in sync with the display.
requestAnimationFrame(() => { box.style.transform = `translateX(${x}px)`; });
```

* Keep main-thread tasks short (under 50 ms); split long work or move it to a Web Worker, which helps INP.
* Debounce or throttle scroll, resize and input handlers; use passive listeners for scroll.
* Virtualize long lists (render only visible rows).
* Reserve space for images, ads and embeds to avoid layout shifts (CLS).

### Measuring

* **Lab:** Lighthouse and Chrome DevTools Performance panel (a filmstrip, long tasks, layout and paint events).
* **Field:** real-user metrics (the `web-vitals` library, Chrome UX Report), because users' devices and networks differ
  from a developer laptop.
* **Other metrics:** TTFB (server and network), FCP (first content painted), TBT (total blocking time, a lab proxy for
  INP), bundle size.

## Interview Questions

### Q: What happens between receiving HTML and seeing pixels?

The browser parses HTML into the DOM and CSS into the CSSOM, executing or deferring scripts as it encounters them; it
builds the render tree of visible nodes with computed styles, runs layout to compute geometry, paints each layer into
pixels and composites the layers on the GPU. Blocking CSS and synchronous scripts delay this, so critical resources
should be small and early, and everything else deferred.

*Follow-ups:* why is CSS render-blocking (rendering without styles would flash unstyled content and then re-layout).

### Q: Reflow vs repaint, and how do you avoid unnecessary reflows?

Reflow (layout) recomputes positions and sizes after a geometry change and is the most expensive; repaint redraws pixels
after a visual change that keeps geometry. Avoid them by batching DOM reads before writes (no layout thrashing),
changing classes instead of many inline styles, animating `transform` and `opacity`, and avoiding layout-affecting
properties in animations.

*Follow-ups:* what forces a synchronous layout (reading `offsetWidth`, `getBoundingClientRect`, `scrollTop` after a style
change).

### Q: What are Core Web Vitals, and how would you improve each?

LCP measures when the largest content element renders (good under 2.5 s): improve server time, preload the hero image,
use a CDN and smaller images, and cut render-blocking resources. INP measures how quickly the page responds to
interactions (good under 200 ms): break up long tasks, ship less JavaScript, and defer non-urgent work. CLS measures
unexpected layout shifts (good under 0.1): set dimensions on images and embeds, reserve space for dynamic content, and
avoid inserting content above existing content.

*Follow-ups:* lab vs field data (synthetic tests on one device vs metrics from real users; field data decides rankings).

### Q: `async` vs `defer` on script tags?

Both download without blocking HTML parsing. `async` executes as soon as the download finishes, possibly before parsing
ends and in any order, so it suits independent scripts like analytics. `defer` waits until parsing is complete and
executes in document order, so it suits application scripts that depend on the DOM or on each other. ES modules are
deferred by default.

*Follow-ups:* what does a plain `<script>` in the head do (stops parsing until it downloads and runs).

## Gotchas

* Lazy-loading the LCP image makes LCP worse.
* Images without width and height cause layout shift when they load.
* A fast developer machine on office Wi-Fi hides problems; throttle CPU and network when testing.
* Third-party scripts (chat widgets, trackers) are frequent performance killers.

## Where I Used It

[DevTrends](https://github.com/Surge77/DevTrends) is a live Next.js site serving pages at about 110 ms time to first
byte. [CollabBoard](https://github.com/Surge77/collabboard) renders a canvas whose interactions must stay smooth while
syncing in real time.

## Related

* [Web index](README.md)
* Previous: [Promises and async/await](03_Promises_and_Async.md)
* Next: [React Rendering and Hooks](05_React_Rendering_and_Hooks.md)
* [Computer Networks: What Happens When You Type a URL](../Computer_Networks/11_Type_a_URL.md)

## Sources

web.dev, "Core Web Vitals", "Optimize Largest Contentful Paint", "Interaction to Next Paint" and "Avoid large, complex
layouts and layout thrashing". MDN, "Critical rendering path" and "`<script>`: async and defer". Google Developers,
"Rendering performance" (pixel pipeline). Ilya Grigorik, *High Performance Browser Networking*.
