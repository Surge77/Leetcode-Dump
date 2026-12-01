# Scope, Closures, Hoisting and `this`

**Subject:** Web and Full-Stack Fundamentals · **Status:** Draft · **Asked by:** both

## One-Minute Answer

JavaScript has **lexical scope**: a function can see variables from where it was *written*, looking outward through
enclosing scopes. `var` is function-scoped and **hoisted** (declared at the top of its function, initialized to
`undefined`); `let` and `const` are block-scoped and sit in a **temporal dead zone** until their declaration runs, so
using them early throws. A **closure** is a function together with the variables it captured from its outer scope; it
keeps them alive after the outer function returns, which powers private state, factories, callbacks and memoization.
**`this`** is decided by **how a function is called**: `obj.method()` sets it to `obj`, a plain call gives `undefined`
in strict mode, `new` gives the new object, `call`/`apply`/`bind` set it explicitly, and **arrow functions** have no own
`this`; they use the one from where they were defined.

## Core Idea

| Call form | `this` inside a regular function |
|---|---|
| `obj.method()` | `obj` |
| `fn()` (strict mode, modules, classes) | `undefined` |
| `new Fn()` | the newly created object |
| `fn.call(x, ...)`, `fn.apply(x, [...])`, `fn.bind(x)` | `x` |
| Arrow function `() => this` | the `this` of the enclosing scope, fixed at definition |
| Event handler `el.addEventListener('click', fn)` | `el` (the element) |

## Details

### Closures, hoisting and `this`, checked in Node.js

```javascript
'use strict';
const assert = require('node:assert');

// Closures: private state that outlives the outer call
function makeCounter() {
  let count = 0;                                   // not reachable from outside
  return { inc: () => ++count, value: () => count };
}
const a = makeCounter(), b = makeCounter();
a.inc(); a.inc(); b.inc();
assert.strictEqual(a.value(), 2);
assert.strictEqual(b.value(), 1);                  // each call creates a separate closure

// The classic loop bug: var is shared, let gets a fresh binding per iteration
const withVar = [], withLet = [];
for (var i = 0; i < 3; i++) withVar.push(() => i);
for (let j = 0; j < 3; j++) withLet.push(() => j);
assert.deepStrictEqual(withVar.map(f => f()), [3, 3, 3]);
assert.deepStrictEqual(withLet.map(f => f()), [0, 1, 2]);

// Hoisting
assert.strictEqual(typeof hoisted, 'function');     // function declarations are hoisted whole
function hoisted() {}
assert.strictEqual(early, undefined);                // var: declared, not yet assigned
var early = 5;
assert.throws(() => tdz, ReferenceError);            // let/const: temporal dead zone
let tdz = 1;

// this depends on the call site
const user = {
  name: 'Asha',
  regular() { return this && this.name; },
  arrow: () => typeof this,                          // module scope `this` here, not `user`
  later() { return [1].map(() => this.name)[0]; },   // arrow inside a method borrows the method's this
};
assert.strictEqual(user.regular(), 'Asha');
const detached = user.regular;
assert.strictEqual(detached(), undefined);           // lost `this`: plain call in strict mode
assert.strictEqual(detached.call({ name: 'Ravi' }), 'Ravi');
assert.strictEqual(user.regular.bind({ name: 'Meera' })(), 'Meera');
assert.strictEqual(user.later(), 'Asha');

// Memoization with a closure
function memoize(fn) {
  const cache = new Map();
  return n => (cache.has(n) ? cache.get(n) : (cache.set(n, fn(n)), cache.get(n)));
}
let calls = 0;
const slowSquare = memoize(n => { calls++; return n * n; });
slowSquare(9); slowSquare(9);
assert.strictEqual(calls, 1);

// Debounce: a closure over a timer id
function debounce(fn, ms) {
  let timer;
  return (...args) => { clearTimeout(timer); timer = setTimeout(() => fn(...args), ms); };
}
const seen = [];
const search = debounce(q => seen.push(q), 20);
search('j'); search('ja'); search('jav');
setTimeout(() => assert.deepStrictEqual(seen, ['jav']), 60);   // only the last keystroke fires
```

### Scope rules

* **Global, function, block and module scope.** `var` ignores blocks; `let`/`const` respect them.
* **`const`** prevents reassignment of the binding, not mutation of the object (`const arr = []; arr.push(1)` works).
* **Hoisting:** declarations are processed before code runs. Function declarations are fully hoisted; `var` is hoisted
  as `undefined`; `let`, `const` and `class` are hoisted but uninitialized (TDZ); function expressions and arrows assigned
  to variables follow their variable's rule.
* **Shadowing:** an inner declaration hides an outer one with the same name.

### Closures in real code

Event handlers and callbacks that remember their context, module patterns and private state, factory functions,
partial application and currying, memoization, debounce and throttle, and React hooks (each render's handlers close over
that render's props and state, which is the source of "stale closure" bugs).

## Interview Questions

### Q: What is a closure? Give a practical use.

A closure is a function bundled with references to the variables in the scope where it was created, so it can still
read and update them after that scope has returned. Practical uses: private state (a counter or a module's internals),
factories that customize functions, memoization caches, and debounce or throttle wrappers that remember a timer.

*Follow-ups:* can closures leak memory (yes, if a long-lived closure keeps a large object reachable, such as an event
listener that is never removed).

### Q: `var` vs `let` vs `const`, and what is hoisting?

`var` is function-scoped, can be redeclared, and is hoisted and initialized to `undefined`. `let` is block-scoped and
can be reassigned; `const` is block-scoped and cannot be reassigned. Both are hoisted but stay in the temporal dead
zone until their declaration line, so early access throws a `ReferenceError`. Hoisting means declarations are registered
when the scope is created, before code runs.

*Follow-ups:* why does the `for (var i...)` callback loop print 3, 3, 3 (all callbacks share one `i`, which is 3 when
they run; `let` creates a new binding per iteration).

### Q: How is `this` determined in JavaScript?

By the call site, not the definition, for regular functions: method call → the object; plain call → `undefined` in
strict mode (the global object in sloppy mode); `new` → the new instance; `call`/`apply`/`bind` → the given value.
Arrow functions have no own `this` and capture it lexically from the enclosing scope, which makes them ideal for
callbacks inside methods but wrong as object methods that need `this`.

*Follow-ups:* why do class methods lose `this` when passed as callbacks (they are called as plain functions; fix with
`bind` in the constructor or class-field arrow functions).

### Q: Implement debounce, and explain debounce vs throttle.

Debounce delays calling a function until calls have stopped for a given time: keep a timer in a closure, clear it on
every call, and set a new one (search-as-you-type fires once after typing pauses). Throttle calls the function at most
once per interval regardless of how often it is triggered (scroll or resize handlers).

*Follow-ups:* add a leading-edge option (fire on the first call, then ignore calls until the quiet period ends).

## Gotchas

* `const` objects are still mutable; use `Object.freeze` for shallow immutability.
* Passing `obj.method` as a callback loses `this`.
* Arrow functions cannot be used as constructors and have no `arguments` object.
* Top-level `this` differs: `undefined` in ES modules, `module.exports` in CommonJS files, `window` in browser scripts.

## Where I Used It

[CollabBoard](https://github.com/Surge77/collabboard) is a React 19 and TypeScript codebase. Closures appear in every
event handler and hook there, including the stale-closure issues that hooks' dependency arrays exist to prevent.

## Related

* [Web index](README.md)
* Previous: [The JavaScript Event Loop](01_Event_Loop.md)
* Next: [Promises and async/await](03_Promises_and_Async.md)
* [React Rendering and Hooks](05_React_Rendering_and_Hooks.md) for stale closures.

## Sources

MDN, "Closures", "Hoisting", "let" (temporal dead zone) and "this". Kyle Simpson, *You Don't Know JS Yet: Scope &
Closures* (2nd ed.). ECMAScript Language Specification, sections on environment records and function calls.
