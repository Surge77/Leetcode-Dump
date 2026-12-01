# The Relational Model and Keys

**Subject:** DBMS · **Status:** Draft · **Asked by:** service

## One-Minute Answer

The relational model stores data as **relations** (tables): a set of tuples (rows) over named attributes
(columns), each attribute drawn from a domain. Rows have no order and no duplicates in theory. A **super key** is
any set of columns that uniquely identifies a row; a **candidate key** is a minimal super key; the **primary key**
is the candidate key you pick (unique, never `NULL`); the others become **alternate keys**, enforced with
`UNIQUE`. A **foreign key** is a column whose values must exist as a key in another table, which is how the model
expresses relationships and keeps references valid.

## Core Idea

Keys are a hierarchy: every candidate key is a super key, and the primary key is one chosen candidate key.

| Table `student(roll_no, email, name, dept_id)` | Example |
|---|---|
| Super keys | `{roll_no}`, `{email}`, `{roll_no, name}`, `{roll_no, email, name, dept_id}` ... |
| Candidate keys | `{roll_no}`, `{email}` (minimal: no column can be dropped and stay unique) |
| Primary key | `roll_no` (stable, short, never changes) |
| Alternate key | `email`, enforced with `UNIQUE` |
| Foreign key | `dept_id` references `department(id)` |

## Details

### Vocabulary

* **Relation** = table, **tuple** = row, **attribute** = column, **domain** = the set of allowed values.
* **Degree** = number of columns; **cardinality** = number of rows.
* **Schema** = the table's definition; **instance** = its rows at a moment.
* **Integrity constraints**: *domain* (type, `CHECK`), *entity integrity* (primary key is unique and not `NULL`),
  *referential integrity* (every foreign key value exists in the referenced table, or is `NULL`).

### Keys in full

* **Super key:** any set of columns that uniquely identifies a row.
* **Candidate key:** a minimal super key (no column can be removed).
* **Primary key:** the candidate key chosen to identify rows; unique and not `NULL`.
* **Alternate key:** a candidate key that was not chosen; declare it `UNIQUE NOT NULL`.
* **Composite key:** a key of two or more columns, such as `(order_id, line_no)`.
* **Foreign key:** references a key in another table; enforces referential integrity.
* **Surrogate key** (an auto-increment id or UUID with no business meaning) vs **natural key** (email, ISBN,
  PAN). Surrogates are short, stable and never change; natural keys can change (people change email) and can be
  long. Common practice: surrogate primary key plus a `UNIQUE` constraint on the natural key.

**Primary key vs unique key:** both are unique; a table has one primary key and it cannot be `NULL`; unique keys
can be several and usually allow `NULL` (PostgreSQL and MySQL allow many `NULL`s in a unique column because
`NULL` is not equal to `NULL`).

### Foreign key actions

When the referenced row is deleted or its key updated:

| Action | Effect on child rows |
|---|---|
| `RESTRICT` / `NO ACTION` (default) | The delete fails while children exist |
| `CASCADE` | Children are deleted (or updated) too |
| `SET NULL` | The child's foreign key becomes `NULL` |
| `SET DEFAULT` | The child's foreign key becomes its default |

Use `CASCADE` for parts that cannot exist alone (order lines of an order), `RESTRICT` for things that must not
vanish silently (a customer with invoices).

### Relational algebra (what SQL compiles to)

| Operation | Symbol | SQL |
|---|---|---|
| Selection (filter rows) | σ<sub>salary > 50000</sub>(Employee) | `WHERE salary > 50000` |
| Projection (pick columns) | π<sub>name</sub>(Employee) | `SELECT DISTINCT name` |
| Cartesian product | Employee × Department | `CROSS JOIN` |
| Join | Employee ⋈<sub>dept_id = id</sub> Department | `JOIN ... ON` |
| Union, difference, intersection | ∪, −, ∩ | `UNION`, `EXCEPT`, `INTERSECT` |
| Rename | ρ | `AS` |
| Division | ÷ | "students who took **all** courses": `NOT EXISTS (... NOT EXISTS ...)` |

Projection removes duplicates in algebra; SQL keeps them unless you write `DISTINCT`, because SQL works on
multisets (bags), not sets.

## Interview Questions

### Q: What is the difference between a super key, a candidate key and a primary key?

A super key is any column set that identifies a row uniquely, including ones with extra columns. A candidate key
is a super key with nothing extra: remove any column and it stops being unique. The primary key is the one
candidate key the designer chooses; it must be unique and non-null, and other tables reference it.

*Follow-ups:* can a table have several candidate keys (yes: roll number and email); how many super keys does a
table with one candidate key `{a}` and columns a, b, c have (every superset of `{a}`: 4).

### Q: Primary key vs unique key?

Both reject duplicates. A table has one primary key, it cannot hold `NULL`, and many databases cluster the table
on it. A table can have many unique keys and they usually accept `NULL`. Foreign keys normally point at the
primary key, though they may reference any unique key.

*Follow-ups:* why does a unique column accept several `NULL`s (`NULL = NULL` is unknown, not true, so they never
collide); how do you forbid that (`UNIQUE NOT NULL`, or PostgreSQL 15's `NULLS NOT DISTINCT`).

### Q: What does a foreign key enforce, and what do ON DELETE CASCADE and SET NULL do?

It enforces referential integrity: a child row cannot point at a parent that does not exist, and the parent
cannot be removed while children point at it, unless you choose an action. `CASCADE` deletes the children with
the parent; `SET NULL` keeps them but clears the reference.

*Follow-ups:* why index foreign key columns (deleting a parent must find its children, and joins use them);
what does a foreign key cost on insert (a lookup in the parent's index).

### Q: What is a composite key, and when do you use a surrogate key instead of a natural one?

A composite key is a key made of several columns, such as `(student_id, course_id)` in an enrollment table. Use a
surrogate key when the natural key is long, can change, or is personal data you do not want copied into every
child table; keep the natural key unique anyway so duplicates cannot sneak in.

*Follow-ups:* auto-increment vs UUID (ordered and compact vs globally unique without coordination; random UUIDs
fragment B+ tree indexes, time-ordered UUIDv7 does not).

### Q: What are the basic relational algebra operations?

Selection (filter rows), projection (pick columns), union, set difference and Cartesian product are the
fundamental five, plus rename. Join, intersection and division are derived from them. Every SQL query is
translated into a tree of these operators, which is what the optimizer rearranges.

*Follow-ups:* express a natural join with the basics (product, then select on equal columns, then project).

## Gotchas

* "A primary key is automatically indexed, so foreign keys are too": false in PostgreSQL. Foreign key columns are
  not indexed unless you create the index.
* A candidate key is minimal, not "smallest". `{a, b}` can be a candidate key even if `{c}` alone is one too.
* `NULL` in a foreign key is allowed; it means "no reference", not a broken one.

## Where I Used It

[ledger-engine](https://github.com/Surge77/ledger-engine): a unique constraint on `idempotency_key` is an alternate
key doing real work. A replayed transfer hits the constraint and returns the first result instead of moving money
twice.

## Related

* [DBMS index](README.md)
* Previous: [Basics and the ER Model](01_Basics_and_ER_Model.md)
* Next: [Normalization](03_Normalization.md)
* [SQL: DDL, Constraints, Indexes and Transactions](../SQL/08_DDL_Constraints_Transactions.md)

## Sources

Silberschatz, Korth and Sudarshan, *Database System Concepts* (7th ed.), ch. 2 (relational model, keys, relational
algebra) and ch. 4.4 (integrity constraints). PostgreSQL documentation, "Constraints" (Data Definition chapter).
