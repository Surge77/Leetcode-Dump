# React Rendering and Hooks

**Subject:** Web and Full-Stack Fundamentals · **Status:** Draft · **Asked by:** both

## One-Minute Answer

A React component is a function from **props and state** to a description of UI (elements). When state changes, React
**re-renders** that component (and, by default, its children), producing a new element tree; **reconciliation**
compares it with the previous tree (the virtual DOM diff) and the **commit** phase applies only the needed DOM changes.
In lists, **keys** tell React which item is which across renders, so use stable ids, not array indexes. **Hooks** give
function components state and lifecycle: `useState` (state that triggers re-render), `useEffect` (side effects after
render, with a dependency array and cleanup), `useRef` (a mutable box that does not re-render), `useMemo`/`useCallback`
(cache values and functions between renders), `useContext` (read shared values). Hooks must be called in the same order
every render, at the top level, because React identifies them by call order.

## Core Idea

```mermaid
flowchart LR
    T["Trigger: setState, new props, context change"] --> R["Render: call components, build element tree (pure)"]
    R --> D["Reconcile: diff with previous tree, keys match list items"]
    D --> C["Commit: apply DOM changes, run refs and layout effects"]
    C --> E["Run useEffect callbacks after paint"]
```

Rendering is calculating; committing is changing the DOM. A render can happen without any DOM change.

## Details

### Why hook order matters, and stale closures, in a 30-line hook runtime

```javascript
const assert = require('node:assert');

// A miniature of how React stores hook state: an array indexed by call order per component.
function createRuntime(component) {
  const hooks = [];
  let cursor = 0;
  let output;
  const runtime = {
    useState(initial) {
      const i = cursor++;
      if (!(i in hooks)) hooks[i] = initial;
      const setState = next => {
        hooks[i] = typeof next === 'function' ? next(hooks[i]) : next;
        runtime.render();                                  // a state change triggers a re-render
      };
      return [hooks[i], setState];
    },
    render() { cursor = 0; output = component(runtime); return output; },
    get output() { return output; },
  };
  return runtime;
}

function Counter({ useState }) {
  const [count, setCount] = useState(0);
  const [label] = useState('clicks');
  return { text: `${count} ${label}`, increment: () => setCount(count + 1), incrementSafe: () => setCount(c => c + 1) };
}

const app = createRuntime(Counter);
app.render();
app.output.increment();
assert.strictEqual(app.output.text, '1 clicks');           // state persisted between "renders" by call order

// Stale closure: two updates from the same render both read count = 1
const stale = app.output;
stale.increment(); stale.increment();
assert.strictEqual(app.output.text, '2 clicks');           // not 3: both closures captured count = 1

// The functional updater reads the latest state instead
const fresh = app.output;
fresh.incrementSafe(); fresh.incrementSafe();
assert.strictEqual(app.output.text, '4 clicks');

// Breaking the rules: a hook called conditionally shifts every later hook's slot
let showExtra = true;
function Conditional({ useState }) {
  if (showExtra) useState('extra');                        // conditional hook: forbidden in React
  const [name] = useState('asha');
  return name;
}
const broken = createRuntime(Conditional);
assert.strictEqual(broken.render(), 'asha');
showExtra = false;
assert.strictEqual(broken.render(), 'extra');              // reads the wrong slot: state mixed up
```

### useEffect, dependencies and cleanup

```jsx
function OrderStatus({ orderId }) {
  const [status, setStatus] = useState('loading');

  useEffect(() => {
    const controller = new AbortController();
    fetch(`/api/orders/${orderId}`, { signal: controller.signal })
      .then(r => r.json())
      .then(data => setStatus(data.status))
      .catch(err => { if (err.name !== 'AbortError') setStatus('error'); });
    return () => controller.abort();          // cleanup: runs before the next effect and on unmount
  }, [orderId]);                              // re-run only when orderId changes

  return <p>{status}</p>;
}
```

* No dependency array: runs after every render. `[]`: once after mount. `[a, b]`: when `a` or `b` change.
* Include every value from the component the effect uses; missing ones create stale closures (the lint rule
  `react-hooks/exhaustive-deps` catches them).
* Effects are for synchronizing with external systems (network, subscriptions, timers, DOM APIs). Do not use an effect to
  compute values from props or state; compute them during render.
* In development Strict Mode, React mounts, unmounts and remounts components to surface missing cleanups.

### Re-renders and performance

* A component re-renders when its state changes, its parent re-renders, or a context it reads changes. Re-rendering is
  usually cheap; optimize only measured problems.
* `React.memo(Component)` skips re-rendering when props are shallowly equal; `useCallback` and `useMemo` keep function
  and object identities stable so memoized children actually skip. (The React Compiler automates much of this.)
* Lift state only as high as needed; split contexts so unrelated updates do not re-render everything; virtualize long
  lists.
* **Keys:** with index keys, inserting at the top makes React reuse the wrong components and mix up their state (inputs
  keep old values); use stable ids.

### State management choices

Local `useState` for component state; `useReducer` for complex transitions; lift state up for siblings; Context for
low-frequency global values (theme, user); a server-cache library (TanStack Query) for data fetched from APIs; a store
(Redux Toolkit, Zustand) for complex client state shared widely.

## Interview Questions

### Q: What is the virtual DOM, and how does reconciliation work?

Components return lightweight element objects describing the UI. On each render React builds a new tree and diffs it
with the previous one using heuristics: elements of a different type are replaced wholesale, same-type elements are
updated in place, and children in lists are matched by key. Only the computed differences are applied to the real DOM
in the commit phase, which keeps DOM work minimal and lets you write UI as a function of state.

*Follow-ups:* is the virtual DOM "faster than the DOM" (no; it makes declarative updates efficient enough, the speed comes
from doing less DOM work).

### Q: Why do lists need keys, and why not use the index?

Keys identify which item is which between renders so React can move, add and remove items correctly and keep each
item's state. Index keys change meaning when items are inserted, removed or reordered, so React reuses the wrong
component instance: inputs show the wrong text and animations or state attach to the wrong row. Use a stable, unique id.

*Follow-ups:* when is an index key acceptable (a static list that is never reordered or filtered).

### Q: Explain useEffect and its dependency array.

`useEffect` runs a side effect after React commits a render. The dependency array controls when it re-runs: on every
render without it, only after mount with `[]`, or when listed values change. The function it returns is a cleanup that
runs before the next execution and on unmount, to cancel requests, clear timers and unsubscribe. Every reactive value
used inside should be listed, or the effect reads stale values.

*Follow-ups:* `useEffect` vs `useLayoutEffect` (after paint vs before paint; use the layout version only to measure the
DOM before the user sees it).

### Q: What are the rules of hooks, and why do they exist?

Call hooks only at the top level of function components or custom hooks, never in loops, conditions or nested functions,
and only from React functions. React stores hook state in a list ordered by call position, so the order must be identical
on every render; a conditional hook shifts every later hook onto the wrong state, as the runtime above shows.

*Follow-ups:* what is a custom hook (a function starting with `use` that composes other hooks to share stateful logic,
such as `useDebounce` or `useFetch`).

### Q: useMemo vs useCallback vs React.memo?

`useMemo` caches a computed value between renders until its dependencies change; `useCallback` caches a function
identity the same way. `React.memo` wraps a component so it skips re-rendering when its props are shallowly equal.
They work together: memoizing a child only helps if the props you pass, including callbacks and objects, keep the same
identity. Use them for measured hot spots, not everywhere.

*Follow-ups:* why does a new object literal in props defeat `React.memo` (it is a new reference every render).

## Gotchas

* Calling `setState` then reading the state variable in the same handler gives the old value; state updates are
  scheduled and batched.
* Mutating state objects or arrays in place does not trigger a re-render; create new ones.
* An effect that sets state it depends on, without guards, loops forever.
* Fetching in effects without cancellation causes race conditions when props change quickly.

## Where I Used It

[CollabBoard](https://github.com/Surge77/collabboard) is built on React 19 and Next.js 16, including real-time presence
and a tldraw canvas, where unnecessary re-renders are visible as lag.

## Related

* [Web index](README.md)
* Previous: [Browser Rendering and Web Performance](04_Browser_Rendering_and_Performance.md)
* Next: [CSR, SSR, SSG and Next.js](06_Rendering_Strategies_and_Nextjs.md)
* [Scope, Closures, Hoisting and `this`](02_Closures_Scope_and_this.md) for closures.

## Sources

react.dev, "Render and Commit", "Preserving and Resetting State", "Rendering Lists" (keys), "Rules of Hooks",
"Synchronizing with Effects", "You Might Not Need an Effect" and the `useMemo`, `useCallback` and `memo` references. Dan
Abramov, "A Complete Guide to useEffect" (2019).
