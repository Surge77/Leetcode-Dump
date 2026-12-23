# Indexing

**Subject:** DBMS · **Status:** Draft · **Asked by:** both

## One-Minute Answer

An index is an extra data structure that maps column values to row locations, so a lookup does not scan the whole
table. The default is a **B+ tree**: a balanced tree with a high fan-out (hundreds of keys per page) whose leaves
hold all the keys in sorted order and are linked together. That makes point lookups `O(log n)` with only 3 or 4
page reads, and range scans and `ORDER BY` cheap. A **clustered** index stores the table rows themselves in index
order (one per table); a **non-clustered** (secondary) index stores keys plus pointers to rows (many per table).
Indexes speed reads and cost space plus slower inserts, updates and deletes.

## Core Idea

```mermaid
flowchart TB
    R["root: 40 | 80"] --> A["10 | 25"]
    R --> B["55 | 70"]
    R --> C["90 | 120"]
    A --> L1["leaf: 1..24"]
    A --> L2["leaf: 25..39"]
    B --> L3["leaf: 40..69"]
    B --> L4["leaf: 70..79"]
    L1 -.next.-> L2 -.next.-> L3 -.next.-> L4
```

Inner nodes only route; every key lives in a leaf; leaves form a linked list. A range query descends once, then
walks the leaf chain.

## Details

### How shallow a B+ tree is

With 8 KB pages and small keys, one node holds a few hundred entries. Height grows with `log_fanout(n)`:

```python
import math

fanout = 500                       # entries per 8 KB page with ~16-byte keys
for rows, levels in [(500, 1), (250_000, 2), (125_000_000, 3)]:
    assert fanout ** levels >= rows
    assert math.ceil(math.log(rows, fanout) - 1e-9) == levels
# 125 million rows in 3 levels: the root and the level below usually sit in memory,
# so a point lookup costs about one or two disk reads.
```

### B-tree vs B+ tree

| | B-tree | B+ tree |
|---|---|---|
| Where data/keys live | In every node | Only in leaves; inner nodes hold copies used for routing |
| Fan-out | Lower (inner nodes also carry data) | Higher, so the tree is shallower |
| Range scan | In-order traversal across levels | Walk the linked leaves |
| Used by | Rarely as such | Almost every relational database ("B-tree index" in PostgreSQL and InnoDB means B+ tree) |

### Kinds of index

* **Clustered index:** the table rows are stored in index order (one per table, often the primary key).
  **Non-clustered:** a separate structure pointing to rows (many per table).
  InnoDB tables are always clustered on the primary key, and secondary indexes store the primary key as the
  pointer, so a secondary lookup is two descents. PostgreSQL tables are heaps; every index points at a physical
  row location (`ctid`), and `CLUSTER` reorders the heap once but does not keep it ordered.
* **Primary vs secondary:** on the key that determines physical order vs on any other column.
* **Dense vs sparse:** an entry for every search-key value vs one per block (works only on a file sorted by that
  key; the first level of a clustered index can be sparse).
* **Composite index** on `(a, b)`: sorted by `a`, then by `b` within each `a`. It serves `a = ?`,
  `a = ? AND b = ?`, `a = ? AND b > ?` and `ORDER BY a, b`, but not `b = ?` alone (**leftmost-prefix rule**).
  Put equality columns first, the range column last.
* **Covering index:** contains every column the query needs, so the table is never touched (an index-only scan).
  PostgreSQL adds payload columns with `INCLUDE (...)`.
* **Hash index:** `O(1)` equality lookups, useless for ranges and ordering.
* **Others:** bitmap (low-cardinality columns in warehouses), GIN (full-text, JSONB, arrays), GiST/R-tree
  (geometry), partial (`WHERE status = 'NEW'`), expression (`ON lower(email)`).

### Watching the planner use (and ignore) an index

SQLite's `EXPLAIN QUERY PLAN` shows the leftmost-prefix rule and covering indexes directly:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INT, created_at TEXT, total INT)")
db.executemany("INSERT INTO orders (customer_id, created_at, total) VALUES (?, ?, ?)",
               [(i % 100, f"2026-01-{i % 28 + 1:02d}", i) for i in range(5000)])
db.execute("CREATE INDEX idx_cust_date ON orders (customer_id, created_at)")


def plan(sql):
    return " ".join(row[3] for row in db.execute("EXPLAIN QUERY PLAN " + sql))


assert "USING INDEX idx_cust_date (customer_id=?)" in plan("SELECT * FROM orders WHERE customer_id = 7")
assert "created_at>?" in plan("SELECT * FROM orders WHERE customer_id = 7 AND created_at > '2026-01-10'")
assert "COVERING INDEX" in plan("SELECT customer_id, created_at FROM orders WHERE customer_id = 7")
assert "TEMP B-TREE" not in plan("SELECT * FROM orders WHERE customer_id = 7 ORDER BY created_at")  # already sorted
assert "TEMP B-TREE" in plan("SELECT * FROM orders WHERE customer_id = 7 ORDER BY total")         # must sort
assert plan("SELECT * FROM orders WHERE created_at = '2026-01-10'").startswith("SCAN")       # not leftmost
assert plan("SELECT * FROM orders WHERE customer_id + 0 = 7").startswith("SCAN")              # wrapped column
```

### When an index is not used

* The predicate wraps the column: `WHERE YEAR(created_at) = 2026`, `WHERE customer_id + 0 = 7`,
  `WHERE lower(email) = ?` without an expression index. Rewrite as a range or index the expression.
* Leading wildcard: `LIKE '%son'`.
* Type mismatch that forces a cast on the column (comparing a text column with a number in MySQL).
* Low selectivity: if the query returns a large fraction of the table, a sequential scan is cheaper than many
  random page reads, and the planner chooses it on purpose.
* The column is not the leftmost in a composite index.
* Stale statistics make the planner misjudge selectivity; `ANALYZE` refreshes them.

### Cost

Each index is updated on every insert, on deletes, and on updates of indexed columns, and takes disk and cache
space. Don't index small tables or columns with very few distinct values; do index foreign keys and the columns in
frequent `WHERE`, `JOIN` and `ORDER BY` clauses.

## Interview Questions

### Q: Why is a B+ tree the default index structure, and how does it differ from a B-tree?

It stays balanced under inserts and deletes, its huge fan-out keeps it three or four levels deep even for
hundreds of millions of rows, and its sorted, linked leaves make range scans and ordered output cheap. A B-tree
stores keys and data in every node, so its inner nodes hold fewer entries (lower fan-out) and range scans must
move up and down the tree; a B+ tree keeps data only in leaves.

*Follow-ups:* what happens when a leaf is full (it splits and pushes a separator key up; a root split adds a level);
why not a binary search tree (height `log2 n` means about 27 page reads for 100 million rows).

### Q: Clustered vs non-clustered index?

A clustered index is the table: rows are stored in its order, so there is one per table and a range scan on its
key reads consecutive pages. A non-clustered index is a separate structure of keys and row pointers; there can be
many, and each match costs an extra lookup into the table unless the index covers the query.

*Follow-ups:* what does InnoDB use as the pointer in a secondary index (the primary key, which is why a long
primary key makes every secondary index bigger).

### Q: Dense vs sparse index; what is a covering index?

A dense index has an entry for every key value; a sparse index has one per block and relies on the data being
sorted by that key, so it is smaller but only possible for the ordering key. A covering index contains every column
a query reads, so the query is answered from the index alone without visiting table rows.

*Follow-ups:* how do you make one in PostgreSQL (`CREATE INDEX ... (a, b) INCLUDE (c)`).

### Q: How does a composite index on (a, b) serve WHERE a = ?, WHERE b = ? and ORDER BY a, b?

The index is sorted by `a` first and by `b` within equal `a`. `a = ?` seeks to one contiguous run; `a = ? AND b
= ?` or `b > ?` narrows inside it; `ORDER BY a, b` reads the index in order with no sort. `b = ?` alone cannot seek,
because matching `b` values are scattered across every `a` run (some engines can "skip scan" when `a` has few
distinct values, but don't rely on it).

*Follow-ups:* which column goes first (the one used with equality in the most queries; the range column last).

### Q: When does a hash index beat a B+ tree, and when is an index not used at all?

A hash index wins only for exact-match lookups on a key that is never ranged or sorted, such as a session token.
An index goes unused when the predicate wraps the column in a function or arithmetic, when `LIKE` starts with a
wildcard, when the column is not the leftmost of a composite index, or when the query matches so many rows that a
sequential scan is cheaper.

*Follow-ups:* how do you check (`EXPLAIN` / `EXPLAIN ANALYZE`); what is selectivity (fraction of rows a predicate
keeps).

## Gotchas

* "Add an index to every column" slows writes and can confuse the planner; index for the queries you run.
* An index on a boolean or status column with three values rarely helps on its own; a **partial** index on the
  rare value often does.
* Composite index column order matters; `(a, b)` and `(b, a)` are different indexes.
* `COUNT(*)` on a large PostgreSQL table is slow even with indexes, because MVCC visibility is checked per row.

## Where I Used It

strata, my LSM-tree storage engine, chooses the other main design. Writes go to an in-memory sorted memtable and
are flushed as immutable sorted files (SSTables). A sparse index plus an optional
[Bloom filter](../System_Design/13_Bloom_Filters.md) per SSTable stops a
read from scanning every block. That makes writes sequential and cheap, and reads must check several files. A B+
tree updates in place, so reads are cheap and writes cost random I/O. That trade-off (write, read and space
amplification) is the LSM vs B-tree question in [Projects.md](../Projects.md).

## Related

* [DBMS index](README.md)
* Previous: [Concurrency Control](06_Concurrency_Control.md)
* Next: [Query Processing and Join Algorithms](08_Query_Processing_and_Joins.md)
* [SQL: DDL, Constraints, Indexes and Transactions](../SQL/08_DDL_Constraints_Transactions.md)

## Sources

Silberschatz, Korth and Sudarshan, *Database System Concepts* (7th ed.), ch. 14 (indexing: ordered indices, B+
trees, hashing, multiple-key access, bitmap indices, LSM trees). PostgreSQL documentation, ch. 11 (Indexes). SQLite
documentation, "The SQLite Query Optimizer Overview".
