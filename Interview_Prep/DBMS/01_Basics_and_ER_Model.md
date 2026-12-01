# Basics and the ER Model

**Subject:** DBMS · **Status:** Draft · **Asked by:** service

## One-Minute Answer

A DBMS is software that stores data and lets many users query and change it safely. It gives you what plain files
do not: a query language, concurrent access without corruption, crash recovery, integrity constraints and access
control. Before building tables you model the domain with an **Entity-Relationship (ER) diagram**: entities
(things, drawn as rectangles), their attributes (ovals), and relationships between them (diamonds) with a
cardinality (1:1, 1:N, M:N). The diagram then maps mechanically onto tables: one table per entity, a foreign key
for a 1:N relationship, and a junction table for M:N.

## Core Idea

```mermaid
erDiagram
    MEMBER ||--o{ LOAN : borrows
    BOOK   ||--o{ COPY : "has"
    COPY   ||--o{ LOAN : "is lent in"
    BOOK   }o--o{ AUTHOR : "written by"
```

Model what the business talks about (members, books, copies, loans), not screens or reports. Each relationship
gets a cardinality and a participation (must every copy belong to a book? yes, total participation; must every
member have a loan? no, partial).

## Details

### Why a DBMS instead of files

| Problem with files | What a DBMS provides |
|---|---|
| Same data copied in many files drifts apart | One shared schema, constraints (keys, foreign keys, `CHECK`) |
| Every program writes its own search code | A declarative query language (SQL) and an optimizer |
| Two users editing at once corrupt the file | Concurrency control (locks, MVCC) |
| A crash halfway through leaves half-written data | Transactions with atomicity and durability (write-ahead log) |
| Anyone who can open the file sees everything | Users, roles and privileges (`GRANT`) |

### Three levels of abstraction

* **Physical level**: how data is stored (pages, B+ trees, files on disk).
* **Logical level**: what data exists and how it relates (tables, columns, keys). This is the schema.
* **View level**: what one user or application sees (views that hide columns or join tables).

**Data independence** follows from the separation. *Physical* independence: you can add an index or change the
storage engine without rewriting queries. *Logical* independence: you can add a column or split a table and keep
old applications working through views. Physical independence is easy to achieve; logical is harder.

### ER building blocks

* **Entity set**: a collection of similar things (`Member`). **Attribute** kinds: simple vs composite (`name` =
  first + last), single-valued vs multivalued (`phones`, drawn as a double oval), stored vs derived (`age` from
  `date_of_birth`, dashed oval).
* **Key attribute**: underlined; identifies an entity.
* **Relationship set** with a **degree** (binary is the common case; ternary when three entities meet in one fact,
  such as supplier-part-project).
* **Cardinality**: 1:1, 1:N, M:N. **Participation**: total (double line, every entity must take part) or partial.
* **Weak entity**: has no key of its own and is identified by its owner plus a **partial key** (discriminator).
  A `Copy` numbered 1, 2, 3 within each `Book` is weak: copy 2 means nothing without the book. Drawn as a double
  rectangle with an identifying relationship (double diamond).
* **Specialization / generalization**: `Member` splits into `Student` and `Staff` (ISA hierarchy).

### Mapping an ER diagram to tables

| ER construct | Tables |
|---|---|
| Strong entity | One table; the key attribute becomes the primary key |
| Weak entity | One table whose primary key is (owner's key, partial key); the owner's key is also a foreign key, usually `ON DELETE CASCADE` |
| 1:1 relationship | Foreign key on either side (put it on the total-participation side), with `UNIQUE` |
| 1:N relationship | Foreign key on the N side (`loan.member_id → member.id`) |
| M:N relationship | A junction table whose primary key is both foreign keys (`book_author(book_id, author_id)`); relationship attributes become its columns |
| Multivalued attribute | Its own table (`member_phone(member_id, phone)`) |
| Composite attribute | Flatten into columns (`first_name`, `last_name`) |
| Specialization | One table per subclass sharing the parent's key, or one wide table with a type column |

Library example: `member(id PK, name)`, `book(isbn PK, title)`, `copy(isbn FK, copy_no, PK(isbn, copy_no))`,
`loan(id PK, member_id FK, isbn, copy_no, FK(isbn, copy_no), borrowed_on, due_on)`,
`author(id PK, name)`, `book_author(isbn FK, author_id FK, PK(isbn, author_id))`.

## Interview Questions

### Q: What is a DBMS, and why not just store data in files?

A DBMS manages a shared store of data and controls access to it. Files give you bytes; a DBMS gives you a schema
enforced on every write, a query language with an optimizer, transactions that survive crashes, safe concurrent
access and per-user permissions. With files, each program reimplements those and gets them wrong in different
ways, and copies of the same data drift apart.

*Follow-ups:* name a case where a file is fine (append-only logs, a config file read at startup); what is the
difference between a database and a DBMS (the data vs the software managing it).

### Q: What are entities, attributes and relationships? Draw an ER diagram for a library.

An entity is a thing the system tracks (member, book), an attribute is a property of it (name, ISBN), and a
relationship links entities (a member *borrows* a copy). The diagram above has Member 1:N Loan, Book 1:N Copy,
Copy 1:N Loan and Book M:N Author. Say the cardinalities out loud: a member has many loans, each loan is for one
copy.

*Follow-ups:* why is Copy separate from Book (a library owns several copies of one title, and loans attach to a
physical copy); where does the due date live (on the loan, because it describes the relationship).

### Q: What is a weak entity, and how do you map one to tables?

A weak entity cannot be identified by its own attributes, only together with its owner. Copy 2 of a book is
weak: its key is (ISBN, copy number). The table's primary key is the owner's key plus the partial key, the owner
key is a foreign key, and deleting the owner usually cascades.

*Follow-ups:* could you give Copy a surrogate id instead (yes, and many real systems do; then it is no longer weak
in the schema, but you still want `UNIQUE(isbn, copy_no)`).

### Q: How do you map 1:1, 1:N and M:N relationships to tables?

1:N puts a foreign key on the "many" side. 1:1 puts a unique foreign key on one side, preferably the side whose
participation is total. M:N needs a junction table holding both foreign keys, whose composite primary key stops
duplicate pairs; attributes of the relationship (date added, role) become columns of that table.

*Follow-ups:* why can't M:N be a foreign key on one side (one row would need a list of ids, which breaks 1NF).

### Q: What are the three levels of abstraction and data independence?

Physical (storage), logical (tables and relationships) and view (what each user sees). Data independence means
changing a lower level does not force changes above it: adding an index does not change queries (physical
independence), and adding a column does not break applications that read through views (logical independence).

*Follow-ups:* which is harder to achieve and why (logical, because applications depend on table shapes).

## Gotchas

* Putting the relationship's attributes on an entity: a loan's due date belongs to the loan, not to the member.
* Modelling M:N as a comma-separated column (`author_ids = "3,7"`). It cannot be indexed, joined or constrained.
* Confusing cardinality (how many) with participation (must it exist at all).
* A weak entity is not just "an entity with a foreign key"; it is one whose identity depends on the owner.

## Where I Used It

Not used in a project yet beyond ordinary table design. A good exercise: draw the ER diagram for
[ledger-engine](https://github.com/Surge77/ledger-engine) (accounts, transfers, entries, outbox) and check it maps
to its Flyway migrations.

## Related

* [DBMS index](README.md)
* Next: [The Relational Model and Keys](02_Relational_Model_and_Keys.md)
* [Normalization](03_Normalization.md) cleans up a schema the ER mapping got slightly wrong.

## Sources

Silberschatz, Korth and Sudarshan, *Database System Concepts* (7th ed.), ch. 1 (purpose of database systems,
data abstraction) and ch. 6 (the E-R model and reduction to relational schemas).
