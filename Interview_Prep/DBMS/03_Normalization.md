# Normalization

**Subject:** DBMS · **Status:** Draft · **Asked by:** service

## One-Minute Answer

Normalization splits tables so that each fact is stored once, guided by **functional dependencies** (FDs):
`X → Y` means rows that agree on `X` always agree on `Y`. 1NF: atomic values, no repeating groups. 2NF: no
non-key column depends on only *part* of a composite key. 3NF: no non-key column depends on another non-key
column (no transitive dependency). BCNF: for every non-trivial FD `X → Y`, `X` is a super key. Each step removes a
kind of redundancy and the insert, update and delete anomalies it causes. You stop at 3NF or BCNF in practice, and
denormalize on purpose only for read performance.

## Core Idea

Redundancy is the symptom; a dependency on something other than the whole key is the cause.

| Form | Rule | Fixes |
|---|---|---|
| **1NF** | Every column holds atomic values; no repeating groups | `phones = "98…, 99…"` in one cell |
| **2NF** | 1NF + no **partial** dependency (non-key columns depend on the *whole* composite key) | `(student, course) → student_name` |
| **3NF** | 2NF + no **transitive** dependency (non-key → non-key) | `emp → dept_id → dept_name` |
| **BCNF** | For every dependency `X → Y`, `X` is a super key | rare edge cases 3NF allows |

*Why normalise:* removes redundancy and update/insert/delete anomalies. *Why denormalise sometimes:* fewer joins for read-heavy reporting.

## Details

### Anomalies, on one bad table

`enrollment(student_id, student_name, course_id, course_title, grade)`, key `(student_id, course_id)`:

* **Update anomaly:** a student's name is repeated per course; renaming them in one row leaves the others stale.
* **Insert anomaly:** you cannot record a new course until someone enrolls in it (no key value for the student).
* **Delete anomaly:** deleting the last enrollment in a course deletes the course's title too.

The FDs `student_id → student_name` and `course_id → course_title` are partial dependencies on the key, so the
table is not in 2NF. Decompose into `student(student_id, student_name)`, `course(course_id, course_title)` and
`enrollment(student_id, course_id, grade)`.

### Attribute closure and candidate keys

The closure `X+` is every attribute determined by `X`: start with `X`, and while some FD `L → R` has `L ⊆ X+`,
add `R`. `X` is a super key iff `X+` contains every attribute; a candidate key is a minimal one. Attributes that
never appear on a right-hand side must be in every key, which prunes the search.

```python
from itertools import combinations


def closure(attrs, fds):
    result = set(attrs)
    changed = True
    while changed:
        changed = False
        for lhs, rhs in fds:
            if set(lhs) <= result and not set(rhs) <= result:
                result |= set(rhs)
                changed = True
    return result


def candidate_keys(attributes, fds):
    keys = []
    for size in range(1, len(attributes) + 1):
        for combo in combinations(sorted(attributes), size):
            if closure(combo, fds) == set(attributes) and not any(set(k) <= set(combo) for k in keys):
                keys.append(combo)
    return ["".join(k) for k in keys]


# R(A, B, C, D) with AB -> C, C -> D, D -> A
fds = [("AB", "C"), ("C", "D"), ("D", "A")]
assert closure("AB", fds) == set("ABCD")
assert closure("C", fds) == set("ACD")          # C alone never reaches B
assert candidate_keys("ABCD", fds) == ["AB", "BC", "BD"]

# R(A, B, C, D, E) with A -> B, B -> C, CD -> E: A and D appear on no right-hand side, so both are in every key
fds2 = [("A", "B"), ("B", "C"), ("CD", "E")]
assert candidate_keys("ABCDE", fds2) == ["AD"]
```

### Finding the normal form of a relation

Take `R(A, B, C, D)` with `AB → C`, `C → D`, `D → A` (keys AB, BC, BD from the code above). Every attribute is
part of some key, so every attribute is **prime**.

* 2NF and 3NF ask about non-prime attributes only. There are none, so R is in **3NF**.
* BCNF: `C → D` has a left side `C` that is not a super key (`C+ = ACD`). R is **not in BCNF**.

The procedure: find the keys, mark prime attributes, then check each FD against the definitions from 2NF up.

### Decomposition: lossless and dependency-preserving

Splitting `R` into `R1` and `R2` is **lossless** iff the common attributes are a key of `R1` or of `R2`:
`R1 ∩ R2 → R1` or `R1 ∩ R2 → R2`. Otherwise joining the pieces back produces spurious rows.

It is **dependency-preserving** if every FD can be checked inside one piece, without a join.

* A 3NF decomposition (the synthesis algorithm: one table per FD of a minimal cover, plus a key table) is always
  lossless **and** dependency-preserving.
* BCNF decomposition is always lossless but may lose a dependency. For R above, splitting on `C → D` gives
  `R1(C, D, A)` and `R2(B, C)`; `AB → C` now spans two tables and can only be enforced with a join. That trade-off
  is why many designs stop at 3NF.

### Beyond BCNF

* **4NF:** no non-trivial **multivalued dependency** `X ↠ Y` unless `X` is a super key. Example:
  `(teacher, subject, hobby)` where subjects and hobbies are independent lists; split into two tables.
* **5NF:** no join dependency that is not implied by keys. Rarely asked beyond the definition.

## Interview Questions

### Q: What is a functional dependency, and how do you compute an attribute closure?

`X → Y` says that any two rows with the same `X` values have the same `Y` values: `roll_no → name`. To compute
`X+`, start from `X` and repeatedly add the right side of any FD whose left side is already inside the set, until
nothing changes. If the closure covers every attribute, `X` is a super key.

*Follow-ups:* what are Armstrong's axioms (reflexivity, augmentation, transitivity; union and decomposition
follow); what is a minimal cover (single attributes on the right, no extraneous left attributes, no redundant FD).

### Q: Given R(A, B, C, D) and its dependencies, find the candidate keys.

With `AB → C`, `C → D`, `D → A`: B appears on no right side, so it is in every key. `B+ = B`, not enough. Try B
with one more attribute: `AB+ = ABCD`, `BC+ = ABCD`, `BD+ = ABCD`. All three are keys and none contains another,
so the candidate keys are AB, BC and BD.

*Follow-ups:* what is the highest normal form (3NF: every attribute is prime; not BCNF because of `C → D`).

### Q: Explain 1NF, 2NF, 3NF and BCNF with one example table each.

1NF breaks `phones = "98.., 99.."` into one row per phone. 2NF fixes `(student, course) → student_name` by moving
the name to a student table. 3NF fixes `emp_id → dept_id → dept_name` by moving the department name to a
department table. BCNF fixes a case like `(student, subject) → teacher` with `teacher → subject`, where a non-key
attribute determines part of the key.

*Follow-ups:* is every BCNF table in 3NF (yes); is every 3NF table in BCNF (no, see above).

### Q: What are insert, update and delete anomalies?

Problems caused by storing one fact in many rows, or two facts in one row. Update: changing a fact in one place
leaves copies stale. Insert: you cannot record one fact without inventing another (a course with no students).
Delete: removing one fact destroys another (the last student leaves and the course title vanishes).

*Follow-ups:* which normal form removes which anomaly (2NF and 3NF remove the ones caused by partial and
transitive dependencies).

### Q: What is a lossless and dependency-preserving decomposition?

Lossless: joining the pieces gives back exactly the original rows, guaranteed when the shared columns form a key
of one piece. Dependency-preserving: every FD can still be checked in a single table. 3NF synthesis gives both;
BCNF guarantees only losslessness.

*Follow-ups:* show a lossy split (`(emp, dept, manager)` into `(emp, manager)` and `(dept, manager)` when a manager
runs two departments: the join pairs employees with the wrong department).

### Q: When would you denormalize on purpose?

When reads dominate and joins are the bottleneck: reporting tables, a cached `order_total` column, a read model
for a dashboard. You accept duplicated data and pay with extra write logic or a refresh job to keep copies in
step, and you measure before doing it.

*Follow-ups:* how do you keep a denormalized column correct (same transaction, trigger, or an event consumer
that rebuilds it).

## Gotchas

* 2NF only matters for composite keys. A table with a single-column key that is in 1NF is automatically in 2NF.
* "Prime attribute" means part of **any** candidate key, not just the primary key.
* Normalization is about FDs, which come from business rules, not from the sample rows you happen to see.
* A JSON column is not automatically a 1NF violation if the database treats it as one value you never query
  inside; it becomes one when you start filtering on its contents.

## Where I Used It

Not yet as an explicit exercise. Worth doing: list the FDs of
[DevTrends](https://github.com/Surge77/DevTrends)' 15 PostgreSQL tables and check which ones are deliberately
denormalized for its read-heavy dashboards.

## Related

* [DBMS index](README.md)
* Previous: [The Relational Model and Keys](02_Relational_Model_and_Keys.md)
* Next: [Transactions and Serializability](04_Transactions_and_Serializability.md)

## Sources

Silberschatz, Korth and Sudarshan, *Database System Concepts* (7th ed.), ch. 7 (relational database design:
functional dependencies, closure, BCNF and 3NF decomposition, multivalued dependencies and 4NF).
