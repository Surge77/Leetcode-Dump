# Language Internals: Python

Interviewers ask about the language you code in. Know why your solution is fast or slow in it. Java has its own notes, starting with [the JVM and memory](Java/01_JVM_and_Memory.md). The Python blocks run as-is (`python -m unittest tools/tests/test_interview_prep.py` executes them).

## Python

### Data structures and their costs

| Operation | Cost | Why |
|---|---|---|
| `list.append`, `pop()` | O(1) amortized | dynamic array that over-allocates (grows ~1.125×) |
| `list.insert(0, x)`, `pop(0)`, `x in list` | O(n) | shifting / linear scan → use `collections.deque` or a set |
| `dict` / `set` get, set, `in` | O(1) average, O(n) worst | open-addressing hash table; insertion-ordered since 3.7 |
| `heapq.heappush/heappop` | O(log n) | binary min-heap in a list; negate values for a max-heap |
| `deque.appendleft/popleft` | O(1) | doubly linked blocks |
| `sorted`, `list.sort` | O(n log n), stable | Timsort (run-adaptive merge sort) |
| `s + t` in a loop | O(n²) total | strings are immutable → collect parts and `"".join(parts)` |

### The questions that come up

* **GIL**: CPython lets one thread run Python bytecode at a time. Threads still help for I/O-bound work (the GIL is released while waiting). For CPU-bound work use `multiprocessing` / `ProcessPoolExecutor`. Free-threaded builds without a GIL (PEP 703) are an opt-in build: experimental in 3.13, officially supported from 3.14, still not the default.
* **Memory**: reference counting frees most objects immediately; a cyclic garbage collector (generational) handles reference cycles. `sys.getrefcount`, `gc.collect()`.
* **Everything is an object; variables are names bound to objects.** Assignment never copies. `copy.copy` is shallow and `copy.deepcopy` deep.
* **Mutable vs immutable**: `list`, `dict`, `set` are mutable; `int`, `str`, `tuple`, `frozenset` are immutable (hashable, so they can be dict keys).
* **`is` vs `==`**: identity vs equality. Small ints (−5…256) and some strings are cached, so `is` can surprise you; compare values with `==`.
* **Default argument trap**: defaults are evaluated once, at definition time.
* **Generators** produce values lazily with `yield`: O(1) memory for a stream. A generator expression is `(x for x in …)`.
* **Decorators** wrap a function: `@lru_cache` memoizes (arguments must be hashable), `@dataclass` writes `__init__`/`__eq__`/`__repr__`.
* **`__slots__`** removes the per-instance `__dict__`: less memory, no new attributes.
* **Recursion limit** is ~1000 by default. Deep DFS needs `sys.setrecursionlimit` (plus a bigger thread stack) or an iterative rewrite; see [Deep recursion](#deep-recursion).

```python
import sys
from functools import lru_cache


def append_to(item, bucket=[]):  # the default list is created ONCE
    bucket.append(item)
    return bucket


assert append_to(1) == [1] and append_to(2) == [1, 2]  # surprise: shared state


def append_fixed(item, bucket=None):
    bucket = [] if bucket is None else bucket
    bucket.append(item)
    return bucket


assert append_fixed(1) == [1] and append_fixed(2) == [2]

a = [[0] * 3] * 2  # two references to ONE inner list
a[0][0] = 9
assert a == [[9, 0, 0], [9, 0, 0]]
grid = [[0] * 3 for _ in range(2)]  # the correct way: a new inner list per row
grid[0][0] = 9
assert grid == [[9, 0, 0], [0, 0, 0]]


@lru_cache(maxsize=None)
def ways(n):  # memoized recursion: O(n) instead of O(2^n)
    return 1 if n <= 1 else ways(n - 1) + ways(n - 2)


assert ways(80) == 37889062373143906
squares = (i * i for i in range(10**9))  # a generator: nothing is computed yet
assert next(squares) == 0 and sys.getsizeof(squares) < 500
```

### Deep recursion

A higher recursion limit alone is not enough: very deep calls can still use up the thread's stack and crash the program. So raise the limit and run the function in a thread with a bigger stack.

```python
import sys
import threading


def depth(n):
    return 0 if n == 0 else 1 + depth(n - 1)


result = []
old_limit = sys.getrecursionlimit()
old_stack = threading.stack_size(1 << 27)  # 128 MB for threads started from here on
sys.setrecursionlimit(1 << 20)
worker = threading.Thread(target=lambda: result.append(depth(200_000)))
worker.start()
worker.join()
threading.stack_size(old_stack)
sys.setrecursionlimit(old_limit)
assert result == [200_000]  # far beyond the default limit of 1000
```

### Contest and interview idioms

`from collections import Counter, defaultdict, deque` · `heapq.nlargest(k, xs)` · `bisect.bisect_left(sorted_xs, x)` · `itertools.accumulate` (prefix sums), `combinations`, `permutations`, `product` · `math.gcd`, `math.comb`, `pow(a, b, mod)`, `pow(a, -1, mod)` (modular inverse) · `sys.stdin.readline` for fast input.

## Python and Java Compared (a common question)

| | Python | Java |
|---|---|---|
| Typing | dynamic (optional hints) | static |
| Execution | interpreted bytecode (CPython) | JIT-compiled bytecode on the JVM, usually 10–50× faster for loops |
| Concurrency | GIL limits CPU-bound threads | real parallel threads |
| Integers | arbitrary precision | `int` 32-bit, `long` 64-bit; overflow wraps silently |
| In interviews | shortest code; watch constant factors (recursion, slicing copies) | verbose but predictable; watch overflow and boxing |
