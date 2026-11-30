# The Relational Model and Keys

**Subject:** DBMS · **Status:** Stub · **Asked by:** service

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Keys

* **Super key:** any set of columns that uniquely identifies a row.
* **Candidate key:** a minimal super key (no column can be removed).
* **Primary key:** the candidate key chosen to identify rows; unique and not `NULL`.
* **Foreign key:** references a key in another table; enforces referential integrity.

### Quick theory answers (from the SQL page)

* **Primary key vs unique key:** both are unique; a table has one primary key and it cannot be `NULL`; unique keys can be several and usually allow `NULL`.
* **Foreign key:** a column whose values must exist in another table's key — enforces referential integrity.

## Interview Questions

### Q: What is the difference between a super key, a candidate key and a primary key?

Not answered yet.

### Q: Primary key vs unique key?

Not answered yet.

### Q: What does a foreign key enforce, and what do ON DELETE CASCADE and SET NULL do?

Not answered yet.

### Q: What is a composite key, and when do you use a surrogate key instead of a natural one?

Not answered yet.

### Q: What are the basic relational algebra operations (select, project, join, union, difference)?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [DBMS index](README.md)
* Previous: [Basics and the ER Model](01_Basics_and_ER_Model.md)
* Next: [Normalization](03_Normalization.md)

## Sources

Silberschatz, Korth and Sudarshan, *Database System Concepts* (7th ed.), ch. 2 and 3. PostgreSQL documentation for how a real engine does it.
