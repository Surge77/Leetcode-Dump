# Promises and async/await

**Subject:** Web and Full-Stack Fundamentals · **Status:** Draft · **Asked by:** both

## One-Minute Answer

A **Promise** represents a value that will be available later: it starts **pending** and settles once, either
**fulfilled** with a value or **rejected** with an error. `.then` registers what to do with the value and returns a
*new* promise, so steps chain; `.catch` handles errors anywhere earlier in the chain; `.finally` runs either way.
**`async/await`** is syntax over promises: an `async` function always returns a promise, and `await` pauses that
function (not the thread) until a promise settles, so asynchronous code reads top to bottom and uses `try/catch`.
Combinators run work concurrently: **`Promise.all`** (all succeed, or fail fast on the first rejection),
**`allSettled`** (every outcome), **`race`** (first to settle) and **`any`** (first success). The common bug is
awaiting independent calls one after another instead of starting them together.

## Core Idea

```text
pending ──resolve(v)──> fulfilled(v) ──> .then(onFulfilled) handlers run (as microtasks)
   └────reject(err)───> rejected(err)  ──> .catch(onRejected) / try { await } catch

sequential:  await a(); await b(); await c();          time = a + b + c
concurrent:  await Promise.all([a(), b(), c()]);       time = max(a, b, c)
```

## Details

### Promises in practice, checked in Node.js

```javascript
const assert = require('node:assert');

const delay = (ms, value, fail = false) =>
  new Promise((resolve, reject) => setTimeout(() => (fail ? reject(new Error(value)) : resolve(value)), ms));

async function main() {
  // Chaining: each then returns a new promise
  const n = await Promise.resolve(2).then(x => x * 10).then(x => x + 1);
  assert.strictEqual(n, 21);

  // try/catch with await; errors skip to the nearest handler
  try {
    await delay(5, 'db down', true);
    assert.fail('should have thrown');
  } catch (err) {
    assert.strictEqual(err.message, 'db down');
  }

  // Sequential vs concurrent
  let t = Date.now();
  await delay(40, 'a'); await delay(40, 'b');
  const sequential = Date.now() - t;
  t = Date.now();
  const both = await Promise.all([delay(40, 'a'), delay(40, 'b')]);
  const concurrent = Date.now() - t;
  assert.deepStrictEqual(both, ['a', 'b']);                 // results keep input order
  assert.ok(sequential >= 75 && concurrent < sequential, `${sequential} vs ${concurrent}`);

  // Combinators
  await assert.rejects(Promise.all([delay(5, 'ok'), delay(10, 'boom', true)]), /boom/);   // fails fast
  const settled = await Promise.allSettled([delay(5, 'ok'), delay(10, 'boom', true)]);
  assert.deepStrictEqual(settled.map(s => s.status), ['fulfilled', 'rejected']);
  assert.strictEqual(await Promise.race([delay(30, 'slow'), delay(5, 'fast')]), 'fast');
  assert.strictEqual(await Promise.any([delay(5, 'x', true), delay(15, 'first success')]), 'first success');

  // A timeout around any promise
  const withTimeout = (p, ms) => Promise.race([p, delay(ms, 'timeout', true)]);
  await assert.rejects(withTimeout(delay(100, 'slow api'), 20), /timeout/);

  // Retry with exponential backoff
  let attempts = 0;
  const flaky = async () => { attempts++; if (attempts < 3) throw new Error('503'); return 'ok'; };
  async function retry(fn, tries = 4, base = 5) {
    for (let i = 0; ; i++) {
      try { return await fn(); } catch (e) {
        if (i === tries - 1) throw e;
        await delay(base * 2 ** i);
      }
    }
  }
  assert.strictEqual(await retry(flaky), 'ok');
  assert.strictEqual(attempts, 3);

  // async functions always return promises
  const f = async () => 7;
  assert.ok(f() instanceof Promise);
}

main().catch(err => { console.error(err); process.exit(1); });
```

### Rules worth remembering

* **Return or await** promises inside `.then` and `async` functions; a forgotten `return` breaks the chain silently.
* **Handle every rejection** (`catch`, `try/catch`, or a top-level handler); unhandled rejections crash modern Node.
* **Start independent work before awaiting it** (`const [u, o] = await Promise.all([getUser(), getOrders()])`).
* **Limit concurrency** for many calls (batches, or a pool such as `p-limit`) to avoid overwhelming an API.
* **Cancellation:** promises cannot be canceled themselves; `fetch` and many APIs accept an `AbortController` signal.
* Callbacks → promises: wrap once with `new Promise` or use `util.promisify` in Node.

## Interview Questions

### Q: What is a promise, and what are its states?

An object representing the eventual result of an asynchronous operation. It is pending until it settles exactly once,
as fulfilled with a value or rejected with a reason; after that its state never changes. Consumers attach handlers with
`then`, `catch` and `finally`, which run asynchronously as microtasks even if the promise is already settled.

*Follow-ups:* what problem did promises solve (callback hell: deeply nested callbacks with scattered error handling).

### Q: async/await vs `.then` chains?

They are the same mechanism: `async` functions return promises and `await` is like `.then` that resumes the function.
`async/await` reads like synchronous code, works with ordinary `try/catch`, loops and conditionals, and gives clearer
stack traces; `.then` chains are handy for short transformations. Mixing them is fine, but avoid awaiting in sequence
what could run concurrently.

*Follow-ups:* does `await` block the thread (no, it suspends only that function; other code keeps running).

### Q: Promise.all vs allSettled vs race vs any?

`all` resolves with every result in order once all fulfill, and rejects as soon as one rejects. `allSettled` waits for
all and reports each outcome, never rejecting. `race` settles like whichever promise settles first, success or failure
(useful for timeouts). `any` resolves with the first fulfillment and rejects only if all reject (an `AggregateError`).

*Follow-ups:* does `Promise.all` cancel the others when one fails (no, they keep running; only the combined promise
rejects).

### Q: Implement a retry with backoff, or a timeout, for an async call.

Retry: loop up to N attempts, `await` the call inside `try`, on failure wait `base x 2^attempt` (plus jitter) and try
again, rethrowing after the last attempt; retry only transient errors. Timeout: `Promise.race` the call against a
promise that rejects after the deadline, ideally also aborting the underlying request with an `AbortController`.

*Follow-ups:* why add jitter (to stop many clients retrying in lockstep).

## Gotchas

* `array.forEach(async x => await save(x))` does not wait for anything; use `for...of` or `Promise.all(array.map(...))`.
* `await` inside a loop over independent items is accidental serialization.
* Throwing inside a `setTimeout` callback within a promise executor is not caught by that promise.
* `Promise.all` with thousands of requests can trip rate limits; batch them.

## Where I Used It

[DevTrends](https://github.com/Surge77/DevTrends) aggregates 14+ REST sources and calls three LLM vendors with fallback.
Both depend on concurrent requests, timeouts and retries, which is exactly this toolbox in TypeScript.

## Related

* [Web index](README.md)
* Previous: [Scope, Closures, Hoisting and `this`](02_Closures_Scope_and_this.md)
* Next: [Browser Rendering and Web Performance](04_Browser_Rendering_and_Performance.md)
* [The JavaScript Event Loop](01_Event_Loop.md) and [System Design: Reliability](../System_Design/08_Reliability_and_Rate_Limiting.md)

## Sources

MDN, "Using promises", "Promise" (`all`, `allSettled`, `race`, `any`) and "async function". ECMAScript Language
Specification, "Promise Objects". Node.js documentation, `util.promisify` and unhandled rejections.
