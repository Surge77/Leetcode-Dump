# The JavaScript Event Loop

**Subject:** Web and Full-Stack Fundamentals · **Status:** Draft · **Asked by:** both

## One-Minute Answer

JavaScript runs your code on **one thread** with one **call stack**. Slow work (timers, network, file I/O) is handed to
the browser or Node.js, which runs it elsewhere and later queues a **callback**. The **event loop** repeatedly takes
the next task when the call stack is empty. There are two kinds of queues: **macrotasks** (tasks: `setTimeout`,
`setInterval`, I/O and UI events) and **microtasks** (`Promise.then/catch/finally`, `await` continuations,
`queueMicrotask`, `MutationObserver`). After each macrotask, the engine drains **all** microtasks before taking the next
macrotask (and, in browsers, before rendering). So synchronous code runs first, then microtasks, then timers, which is
why `setTimeout(fn, 0)` runs after a resolved promise's `.then`. A long synchronous loop blocks everything: no clicks,
no rendering, no timers.

## Core Idea

```text
call stack (sync code) ──empties──> drain ALL microtasks ──> (browser: render if needed) ──> next macrotask ──> ...

microtask queue:  promise reactions, await continuations, queueMicrotask      (Node: process.nextTick runs even earlier)
macrotask queue:  setTimeout / setInterval callbacks, I/O callbacks, UI events, setImmediate (Node)
```

## Details

### The ordering, checked in Node.js

```javascript
const assert = require('node:assert');
const log = [];

log.push('1 sync start');
setTimeout(() => log.push('6 timeout (macrotask)'), 0);
Promise.resolve().then(() => log.push('4 promise.then (microtask)'));
queueMicrotask(() => log.push('5 queueMicrotask (microtask)'));
process.nextTick(() => log.push('3 nextTick (Node: before promises)'));
(async () => {
  log.push('2 async fn runs synchronously until its first await');
  await null;
  log.push('5b after await (microtask)');
})();
log.push('2b sync end');

setTimeout(() => {
  assert.deepStrictEqual(log, [
    '1 sync start',
    '2 async fn runs synchronously until its first await',
    '2b sync end',
    '3 nextTick (Node: before promises)',
    '4 promise.then (microtask)',
    '5 queueMicrotask (microtask)',
    '5b after await (microtask)',
    '6 timeout (macrotask)',
  ]);
}, 10);
```

Microtasks run in the order they were queued, and a microtask that queues another microtask runs it in the same drain,
which is how an endless chain of promises can starve timers and rendering.

### Blocking the loop

```javascript
const assert = require('node:assert');
const start = Date.now();
let firedAfter = null;
setTimeout(() => { firedAfter = Date.now() - start; }, 0);
while (Date.now() - start < 50) { /* a busy loop holds the only thread */ }
setTimeout(() => {
  assert.ok(firedAfter >= 50, `a 0 ms timer still had to wait ${firedAfter} ms for the stack to clear`);
}, 0);
```

Fixes for heavy work: split it into chunks scheduled with `setTimeout` or `requestIdleCallback`, move it to a **Web
Worker** (browser) or **worker thread** (Node), or do it on the server.

### Browser vs Node.js

* **Browser:** one task per loop turn, then all microtasks, then possibly a render step (style, layout, paint) with
  `requestAnimationFrame` callbacks just before painting, roughly every 16 ms at 60 frames per second.
* **Node.js (libuv):** the loop has phases (timers → pending callbacks → poll for I/O → check (`setImmediate`) → close
  callbacks); `process.nextTick` callbacks run before promise microtasks, after each operation. Inside an I/O
  callback, `setImmediate` always runs before a `setTimeout(fn, 0)`.
* Node's libuv also has a small **thread pool** (file system, DNS lookup, crypto, compression), so "single-threaded"
  describes your JavaScript, not the runtime.

## Interview Questions

### Q: Explain the event loop.

JavaScript executes on a single call stack. Asynchronous operations are delegated to the runtime (browser APIs or
libuv), which queues callbacks when they finish. When the stack is empty, the event loop first runs every queued
microtask (promise reactions), then takes one macrotask (a timer, I/O or UI event), and repeats; browsers may render
between macrotasks. This gives concurrency without threads for your code, as long as no single task runs too long.

*Follow-ups:* is JavaScript single-threaded (your code runs on one thread; the runtime uses others for I/O, and Web
Workers or worker threads add real parallelism).

### Q: What is the output order of `setTimeout(..., 0)`, `Promise.then` and synchronous logs?

Synchronous code first, in order; then microtasks (`process.nextTick` in Node, then promise callbacks and `await`
continuations, in queue order); then macrotasks such as `setTimeout`. So `console.log`, then `.then`, then the timeout,
even with a 0 ms delay.

*Follow-ups:* where does code inside an `async` function before the first `await` run (synchronously, as part of the
caller).

### Q: Microtasks vs macrotasks?

Macrotasks are the units of work the loop picks one at a time: timers, I/O callbacks, user events, message events.
Microtasks are short follow-ups that must run as soon as the current task finishes: promise reactions, `await`
resumptions, `queueMicrotask`. The engine drains the entire microtask queue after every macrotask, so microtasks always
run before the next timer or render.

*Follow-ups:* why can promises freeze a page (a microtask that keeps queuing microtasks never lets the loop reach
rendering or timers).

### Q: How do you keep the UI responsive during heavy computation?

Do not run it in one long synchronous block. Break it into chunks that yield back to the loop between pieces, move it to
a Web Worker that communicates by messages, use `requestIdleCallback` for low-priority work, or compute on the server.
In Node, offload CPU work to worker threads or another service so the event loop can keep serving requests.

*Follow-ups:* what is a long task (anything over 50 ms on the main thread, which hurts interaction responsiveness).

## Gotchas

* `setTimeout(fn, 0)` means "at least 0 ms after the current task and all microtasks", not "immediately"; browsers clamp
  nested timers to at least 4 ms.
* `async` does not create a thread; CPU-heavy `async` functions still block.
* `forEach` with an `async` callback does not wait for the callbacks; use `for...of` with `await` or `Promise.all`.
* Unhandled promise rejections crash modern Node.js processes.

## Where I Used It

[DevTrends](https://github.com/Surge77/DevTrends) and [CollabBoard](https://github.com/Surge77/collabboard) are Next.js
and TypeScript apps whose server routes run on Node's event loop. DevTrends' aggregation over 14+ REST sources depends on
non-blocking I/O.

## Related

* [Web index](README.md)
* Next: [Scope, Closures, Hoisting and `this`](02_Closures_Scope_and_this.md)
* [Promises and async/await](03_Promises_and_Async.md)
* [Computer Networks: Sockets](../Computer_Networks/10_Sockets.md) for the event-loop server model.

## Sources

WHATWG HTML Living Standard, "Event loops" (tasks, microtask checkpoints, rendering). Node.js documentation, "The
Node.js Event Loop, Timers, and process.nextTick()". Jake Archibald, "Tasks, microtasks, queues and schedules" (2015).
MDN, "In depth: Microtasks and the JavaScript runtime environment".
