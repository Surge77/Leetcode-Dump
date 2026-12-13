# DDL, Constraints, Indexes and Transactions

**Subject:** SQL · **Status:** Draft · **Asked by:** service

## One-Minute Answer

**DDL** (data definition) creates and changes structure: `CREATE`, `ALTER`, `DROP`, `TRUNCATE`. **DML** changes
rows: `INSERT`, `UPDATE`, `DELETE`. **Constraints** make the database reject bad data on every write: `NOT NULL`,
`UNIQUE`, `CHECK`, `PRIMARY KEY` and `FOREIGN KEY`. An **index** (`CREATE INDEX`) speeds reads on its columns at the
cost of slower writes and extra space. A **transaction** (`BEGIN ... COMMIT`, or `ROLLBACK` to undo) groups
statements so they all happen or none do, which is how a transfer debits one account and credits another safely.
`DELETE` removes chosen rows and can be rolled back; `TRUNCATE` empties the table fast; `DROP` removes the table.

## Core Idea

| Command | Removes | `WHERE`? | Rollback? | Fires row triggers? |
|---|---|---|---|---|
| `DELETE` | Chosen rows | Yes | Yes | Yes |
| `TRUNCATE` | All rows, resets storage (and identity in some databases) | No | PostgreSQL: yes, inside a transaction. MySQL, Oracle: no (implicit commit) | No |
| `DROP TABLE` | The table, its data, indexes and constraints | No | PostgreSQL: yes. MySQL, Oracle: no | No |

The schema is in [the SQL index](README.md). Each query below runs on a fresh copy of it.

## Details

### Constraints and where they are enforced

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")          # SQLite enforces foreign keys only when asked
db.executescript("""
CREATE TABLE departments (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
CREATE TABLE employees (
    id      INTEGER PRIMARY KEY,
    email   TEXT NOT NULL UNIQUE,
    salary  INTEGER NOT NULL CHECK (salary > 0),
    dept_id INTEGER REFERENCES departments(id) ON DELETE SET NULL
);
INSERT INTO departments VALUES (1, 'Engineering');
INSERT INTO employees VALUES (1, 'asha@corp.in', 150000, 1);
""")

rejected = {
    "NOT NULL": "INSERT INTO employees VALUES (2, NULL, 1000, 1)",
    "UNIQUE": "INSERT INTO employees VALUES (2, 'asha@corp.in', 1000, 1)",
    "CHECK": "INSERT INTO employees VALUES (2, 'ravi@corp.in', -5, 1)",
    "FOREIGN KEY": "INSERT INTO employees VALUES (2, 'ravi@corp.in', 1000, 99)",
    "PRIMARY KEY": "INSERT INTO employees VALUES (1, 'ravi@corp.in', 1000, 1)",
}
for name, sql in rejected.items():
    try:
        db.execute(sql)
        raise AssertionError(f"{name} was not enforced")
    except sqlite3.IntegrityError:
        pass

db.execute("DELETE FROM departments WHERE id = 1")             # ON DELETE SET NULL keeps the employee
assert db.execute("SELECT dept_id FROM employees WHERE id = 1").fetchone() == (None,)
```

`CHECK` constraints are evaluated per row; anything spanning rows (balances across accounts, "at most one active
plan per user") needs a unique partial index, an exclusion constraint, a trigger, or application logic inside a
transaction.

### A transfer as one transaction

```sql
BEGIN;
UPDATE employees SET salary = salary - 10000 WHERE id = 3;
UPDATE employees SET salary = salary + 10000 WHERE id = 2;
COMMIT;
SELECT id, name, salary FROM employees WHERE id IN (2, 3) ORDER BY id;
```

**Result**

| id  | name  | salary |
| --- | ----- | ------ |
| 2   | Ravi  | 100000 |
| 3   | Meera | 150000 |

If anything fails between `BEGIN` and `COMMIT`, `ROLLBACK` undoes both updates. Long multi-step jobs can use
`SAVEPOINT name` and `ROLLBACK TO name` to undo part of the work without abandoning the whole transaction.

### Upsert

```sql
INSERT INTO departments (id, name) VALUES (2, 'Sales and Partnerships'), (5, 'Legal')
ON CONFLICT (id) DO UPDATE SET name = excluded.name;
SELECT id, name FROM departments ORDER BY id;
```

**Result**

| id  | name                   |
| --- | ---------------------- |
| 1   | Engineering            |
| 2   | Sales and Partnerships |
| 3   | HR                     |
| 4   | Research               |
| 5   | Legal                  |

PostgreSQL and SQLite write `ON CONFLICT ... DO UPDATE` (or `DO NOTHING`); MySQL writes `INSERT ... ON DUPLICATE KEY
UPDATE`. An upsert needs a unique constraint to detect the conflict, and it is atomic, unlike a `SELECT` followed by
an `INSERT` or `UPDATE`.

### Update driven by another table

```sql
UPDATE employees
SET salary = salary + 5000
WHERE dept_id IN (SELECT id FROM departments WHERE name = 'HR');
SELECT name, salary FROM employees WHERE dept_id = 3;
```

**Result**

| name  | salary |
| ----- | ------ |
| Divya | 65000  |

PostgreSQL (and SQLite 3.33+) can also join directly in an `UPDATE`:

```postgresql
UPDATE employees e
SET salary = e.salary + 5000
FROM departments d
WHERE d.id = e.dept_id AND d.name = 'HR';
```

MySQL writes it as `UPDATE employees e JOIN departments d ON d.id = e.dept_id SET e.salary = e.salary + 5000 WHERE
d.name = 'HR'`.

### Altering structure and adding an index

```sql
ALTER TABLE employees ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1;
CREATE INDEX idx_employees_dept ON employees (dept_id);
CREATE UNIQUE INDEX idx_employees_email ON employees (email) WHERE is_active = 0;
SELECT name FROM sqlite_master WHERE type = 'index' ORDER BY name;
```

**Result**

| name                |
| ------------------- |
| idx_employees_dept  |
| idx_employees_email |

Adding a `NOT NULL` column needs a `DEFAULT` so existing rows get a value. A **partial** unique index enforces
uniqueness only for the rows it covers; a full unique index on `email` would fail here because Ravi and Ravi K share
an address. On a busy PostgreSQL table, use `CREATE INDEX CONCURRENTLY` to avoid blocking writes while it builds.

## Interview Questions

### Q: DELETE vs TRUNCATE vs DROP?

`DELETE` removes chosen rows (can have `WHERE`, fires triggers, can be rolled back in a transaction); `TRUNCATE`
removes all rows quickly and resets storage (no `WHERE`; in many databases it cannot be rolled back); `DROP` removes
the table itself. `DELETE` logs every row, so emptying a huge table with it is slow; `TRUNCATE` deallocates pages.

*Follow-ups:* does `TRUNCATE` reset an auto-increment counter (MySQL: yes; PostgreSQL: only with `RESTART
IDENTITY`); which one is DDL (`TRUNCATE` and `DROP`).

### Q: Which constraints exist (NOT NULL, UNIQUE, CHECK, PRIMARY KEY, FOREIGN KEY), and where is each enforced?

All are enforced by the database on every insert and update, whichever application writes. `NOT NULL` and `CHECK`
look at one row. `UNIQUE` and `PRIMARY KEY` are backed by an index that is checked for an existing equal value.
`FOREIGN KEY` looks up the referenced row on insert and update of the child, and checks for children when a parent
row is deleted or its key changes.

*Follow-ups:* can constraints be deferred (PostgreSQL `DEFERRABLE INITIALLY DEFERRED` checks a foreign key at
commit, useful for inserting rows that reference each other); why validate in the database as well as in code
(every writer, script and migration goes through it).

### Q: When do you CREATE INDEX, and what does it cost?

Index columns used in frequent `WHERE`, `JOIN` and `ORDER BY` clauses, and every foreign key you delete through or
join on. Each index costs disk and cache space and must be updated on every insert, on deletes, and on updates of
its columns, so a write-heavy table with many indexes slows down. Measure with `EXPLAIN` before and after.

*Follow-ups:* composite index column order ([DBMS: Indexing](../DBMS/07_Indexing.md)); creating an index without
locking writes (`CONCURRENTLY` in PostgreSQL, online DDL in MySQL).

### Q: Write a transfer between two accounts as a transaction with BEGIN, COMMIT and ROLLBACK.

`BEGIN; UPDATE accounts SET balance = balance - 100 WHERE id = 1 AND balance >= 100;` check that one row was
updated (otherwise `ROLLBACK`); `UPDATE accounts SET balance = balance + 100 WHERE id = 2; COMMIT;`. Under
concurrency, lock both rows first in a fixed order (`SELECT ... FOR UPDATE ORDER BY id`) so two opposite transfers
cannot deadlock, and retry on serialization or deadlock errors.

*Follow-ups:* make it safe to retry from a client (an idempotency key with a unique constraint, so the second
attempt is detected instead of moving money twice).

### Q: UPDATE with a join, and UPSERT (INSERT ... ON CONFLICT).

Update from another table with a subquery in `WHERE` (portable) or `UPDATE ... FROM` (PostgreSQL, SQLite 3.33+) /
`UPDATE ... JOIN` (MySQL). Upsert inserts a row or updates the existing one when a unique key collides, atomically:
`INSERT ... ON CONFLICT (key) DO UPDATE SET col = excluded.col`.

*Follow-ups:* why not `SELECT` then `INSERT` (two concurrent requests both see no row and both insert; the unique
constraint fails one, or without it you get duplicates).

## Gotchas

* SQLite ignores foreign keys unless `PRAGMA foreign_keys = ON`; MySQL's MyISAM engine ignores them entirely.
* DDL is transactional in PostgreSQL and SQLite but causes an implicit commit in MySQL and Oracle.
* `UPDATE` or `DELETE` without `WHERE` hits every row; run the `WHERE` as a `SELECT` first.
* Adding a column with a volatile default, or changing a column type, can rewrite and lock a large table.

## Where I Used It

* [ledger-engine](https://github.com/Surge77/ledger-engine) posts each transfer in one transaction after locking both
  account rows `FOR UPDATE` in ascending id order, and puts a unique constraint on `idempotency_key` so a replayed
  request is applied once.
* The Dream Monks medicine ETL (my internship) loads about 246,000 rows into Supabase/PostgreSQL with idempotent
  upserts, so a re-run updates rows instead of duplicating them.

## Related

* [SQL index](README.md)
* Previous: [Classic Interview Problems](07_Classic_Problems.md)
* Next: [SQL Basics: Command Families, Filters and Set Operators](09_Basics_Filters_and_Set_Operators.md)
* [DBMS: The Relational Model and Keys](../DBMS/02_Relational_Model_and_Keys.md)
* [DBMS: Transactions and Serializability](../DBMS/04_Transactions_and_Serializability.md)

## Sources

PostgreSQL documentation, ch. 5 (Data Definition: constraints), ch. 11 (Indexes), `INSERT` (`ON CONFLICT`), `UPDATE`
(`FROM`), `TRUNCATE` and ch. 3.4 (Transactions). SQLite documentation, "UPSERT", "UPDATE FROM" and "SQLite Foreign
Key Support". MySQL Reference Manual, "Statements That Cause an Implicit Commit".
