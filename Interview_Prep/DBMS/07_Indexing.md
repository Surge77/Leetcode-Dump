# Indexing

**Subject:** DBMS · **Status:** Stub · **Asked by:** both

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Indexes

* Usually a **B+ tree**: point lookups in `O(log n)`; range scans and ordered reads in `O(log n + k)` for `k` rows returned.
* **Clustered index:** the table rows are stored in index order (one per table, often the primary key). **Non-clustered:** a separate structure pointing to rows (many per table).
* Cost: extra storage and slower `INSERT`/`UPDATE`/`DELETE`. Don't index small tables or columns with very few distinct values.

### Quick theory answers (from the SQL page)

* **Index:** a sorted structure (usually a B+ tree) that makes lookups `O(log n)`; speeds reads, slows writes, costs space. Index columns used in `WHERE`, `JOIN`, `ORDER BY`.

## Interview Questions

### Q: Why is a B+ tree the default index structure, and how does it differ from a B-tree?

Not answered yet.

### Q: Clustered vs non-clustered index?

Not answered yet.

### Q: Dense vs sparse index; what is a covering index?

Not answered yet.

### Q: How does a composite index on (a, b) serve WHERE a = ?, WHERE b = ? and ORDER BY a, b?

Not answered yet.

### Q: When does a hash index beat a B+ tree, and when is an index not used at all?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Candidate: strata (LSM tree vs B-tree, Bloom filters per SSTable).

## Related

* [DBMS index](README.md)
* Previous: [Concurrency Control](06_Concurrency_Control.md)
* Next: [Query Processing and Join Algorithms](08_Query_Processing_and_Joins.md)

## Sources

Silberschatz, Korth and Sudarshan, *Database System Concepts* (7th ed.), ch. 14. PostgreSQL documentation for how a real engine does it.
