# Query Processing and Join Algorithms

**Subject:** DBMS · **Status:** Draft · **Asked by:** product

## One-Minute Answer

A query goes through four stages: **parse** (check syntax and names), **rewrite** (expand views, simplify),
**plan** (the optimizer enumerates equivalent relational-algebra trees and access paths and picks the cheapest by
estimated cost, using table statistics), and **execute** (pull rows through the operator tree). For joins it
chooses between **nested loop** (good when the outer side is small and the inner side has an index), **hash join**
(build a hash table on the smaller input, probe with the larger; best for big equi-joins), and **sort-merge**
(sort both sides on the key and merge; good when inputs are already sorted or the join is a range). `EXPLAIN`
shows the chosen plan, and `EXPLAIN ANALYZE` runs it and shows real row counts and times.

## Core Idea

```mermaid
flowchart LR
    SQL["SQL text"] --> P["Parser"] --> RW["Rewriter (views, rules)"] --> O["Optimizer: plans x cost model x statistics"] --> E["Executor: operator tree"]
```

The optimizer's job is mostly estimating **how many rows** each step produces. A wrong row estimate is the root
cause of most bad plans.

## Details

### Three ways to join `R ⋈ S` on `R.k = S.k`

```python
from collections import defaultdict

R = [(1, "asha"), (2, "ravi"), (3, "meera"), (4, "kiran")]       # (dept_id, name)
S = [(1, "Engineering"), (2, "Sales"), (3, "HR"), (5, "Legal")]   # (id, dept_name)


def nested_loop(r, s):
    return [(a, b) for a in r for b in s if a[0] == b[0]]          # N_R x N_S comparisons


def hash_join(r, s):
    table = defaultdict(list)
    for b in s:                                                    # build on the smaller input
        table[b[0]].append(b)
    return [(a, b) for a in r for b in table[a[0]]]                # probe: O(N_R + N_S)


def sort_merge(r, s):
    r, s, i, j, out = sorted(r), sorted(s), 0, 0, []
    while i < len(r) and j < len(s):
        if r[i][0] < s[j][0]:
            i += 1
        elif r[i][0] > s[j][0]:
            j += 1
        else:                                                      # emit every pair with this key
            k, j0 = r[i][0], j
            while i < len(r) and r[i][0] == k:
                j = j0
                while j < len(s) and s[j][0] == k:
                    out.append((r[i], s[j]))
                    j += 1
                i += 1
    return out


expected = [((1, "asha"), (1, "Engineering")), ((2, "ravi"), (2, "Sales")), ((3, "meera"), (3, "HR"))]
assert sorted(nested_loop(R, S)) == sorted(hash_join(R, S)) == sorted(sort_merge(R, S)) == expected
```

| Algorithm | Cost (I/O, roughly) | Needs | Wins when |
|---|---|---|---|
| Nested loop | `N_R x N_S` comparisons (N = rows); block nested loop reads S once per block of R | nothing | One side is tiny |
| Index nested loop | `N_R x` (index lookup cost) | Index on the inner join column | Outer side is small, inner is big and indexed (the OLTP case) |
| Hash join | About `3(B_R + B_S)` page I/Os with partitioning (Grace hash join); `B_R + B_S` if the build side fits in memory | Equality predicate | Large inputs, no useful order, equi-join |
| Sort-merge join | Sort cost of both sides + `B_R + B_S` to merge | Sortable keys | Inputs already sorted (index order) or output needed sorted; also supports range joins |

### What the optimizer considers

* **Equivalence rules:** push selections down (filter before joining), push projections down, reorder joins
  (joins are associative and commutative), turn subqueries into joins.
* **Access paths per table:** sequential scan, index scan, index-only scan, bitmap scan.
* **Join order:** for `n` tables the number of orders explodes, so optimizers use dynamic programming over subsets
  (System R style) for small `n` and heuristics or genetic search for large `n` (PostgreSQL switches to GEQO at 12
  tables by default).
* **Cost model:** estimated page reads and CPU per row, driven by statistics: row counts, distinct values, most
  common values, histograms. **Selectivity** is the fraction of rows a predicate keeps; `status = 'NEW'` with 5%
  selectivity on a million rows estimates 50,000 rows.

### Reading a plan

```text
Hash Join  (cost=31.5..90.1 rows=1000)        <- estimated
  Hash Cond: (e.dept_id = d.id)
  ->  Seq Scan on employees e  (rows=1000)
  ->  Hash
        ->  Seq Scan on departments d  (rows=20)
```

Read inside out: scan departments, build a hash table, scan employees and probe. With `EXPLAIN ANALYZE`, compare
estimated `rows` with actual rows at each node; a 100x gap points at missing or stale statistics, correlated
columns, or a predicate the planner cannot estimate.

### Executor model

Most databases use the **iterator (Volcano) model**: every operator has `open / next / close`, and rows are pulled
one at a time from the root, so a pipeline (scan, filter, project) never materializes intermediate tables. Blocking
operators (sort, hash build, aggregation) must consume their whole input first. Analytical engines process
batches of values per call (vectorized execution) to cut per-row overhead.

## Interview Questions

### Q: What are the steps from SQL text to a result?

Parsing checks the syntax and resolves table and column names into a query tree. The rewriter expands views and
applies rules. The optimizer generates equivalent plans (join orders, join algorithms, index or table scans),
estimates each one's cost from statistics, and keeps the cheapest. The executor runs that plan as a tree of
operators that pass rows upward.

*Follow-ups:* what does a prepared statement save (parsing, and possibly planning, on every execution).

### Q: Nested-loop, hash and sort-merge join: when does the planner pick each?

Nested loop with an index on the inner side when the outer input is small: a few customers joined to their
orders. Hash join for large equi-joins with no helpful order: build on the smaller table, probe with the bigger.
Sort-merge when both inputs are already sorted on the key (for example by an index), when the output must be
sorted anyway, or for non-equality joins that hash join cannot do.

*Follow-ups:* what happens when the hash table does not fit in memory (partition both inputs by hash to disk,
then join partition by partition: Grace hash join).

### Q: How do you read an EXPLAIN plan, and what does a sequential scan tell you?

Read from the innermost (most indented) node outward; each node shows its estimated cost and rows, and `EXPLAIN
ANALYZE` adds actual rows and time. A sequential scan on a large table in a query that returns few rows usually
means a missing index, a predicate that prevents index use (a function on the column), or a bad estimate. On a
small table, or when most rows match, a sequential scan is the right choice.

*Follow-ups:* what is a bitmap heap scan (collect matching row locations from one or more indexes, sort them by
page, then read each page once).

### Q: What is selectivity, and why does the planner need table statistics?

Selectivity is the fraction of rows a predicate keeps. The planner multiplies selectivities to estimate row counts
at every step, and those counts decide join order and algorithm. Statistics (row count, distinct values, common
values, histograms) come from `ANALYZE`; without fresh ones the planner may think a filter keeps 1 row when it keeps
a million and choose a nested loop that runs for hours.

*Follow-ups:* why are correlated columns a problem (the planner assumes independence: `city = 'Pune' AND state =
'MH'` is estimated far too small; PostgreSQL's `CREATE STATISTICS` fixes it).

## Gotchas

* "Hash join is always fastest" is false: for a handful of outer rows with an indexed inner side, nested loop wins.
* `EXPLAIN` alone shows estimates; only `EXPLAIN ANALYZE` executes the query, so run it carefully on writes (wrap
  it in a transaction and roll back).
* Pushing a filter into a subquery or CTE may change the plan dramatically; PostgreSQL before version 12 never
  inlined CTEs.

## Where I Used It

Not yet in a project. A good exercise: run `EXPLAIN ANALYZE` on [DevTrends](https://github.com/Surge77/DevTrends)'s
slowest dashboard query and check whether the estimated rows match the actual ones.

## Related

* [DBMS index](README.md)
* Previous: [Indexing](07_Indexing.md)
* Next: [Recovery and the Write-Ahead Log](09_Recovery.md)
* [SQL: Joins](../SQL/02_Joins.md) for the query side of joins.

## Sources

Silberschatz, Korth and Sudarshan, *Database System Concepts* (7th ed.), ch. 15 (query processing: selection,
sorting, join algorithms) and ch. 16 (query optimization: equivalence rules, cost estimation, join ordering).
PostgreSQL documentation, ch. 14 (Performance Tips: Using EXPLAIN) and "Genetic Query Optimizer".
