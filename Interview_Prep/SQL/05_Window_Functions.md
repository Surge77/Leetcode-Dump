# Window Functions

**Subject:** SQL · **Status:** Draft · **Asked by:** both

## One-Minute Answer

A window function computes a value for each row from a set of related rows (its window) **without collapsing**
them the way `GROUP BY` does. The syntax is `func() OVER (PARTITION BY ... ORDER BY ... frame)`: `PARTITION BY`
splits rows into independent groups, `ORDER BY` orders rows within each partition, and the frame (`ROWS BETWEEN
...`) picks which neighbouring rows an aggregate sees. Ranking: `ROW_NUMBER` gives 1, 2, 3, 4 even on ties; `RANK`
gives 1, 2, 2, 4; `DENSE_RANK` gives 1, 2, 2, 3. `LAG` and `LEAD` read the previous or next row. Running totals,
top-N per group, N-th highest, and day-over-day change are all one window function each. Window functions run
after `WHERE`/`GROUP BY`/`HAVING`, so to filter on one you wrap the query in a subquery or CTE.

## Core Idea

| Function | Two salaries tied for 4th, then the next one | Use |
|---|---|---|
| `ROW_NUMBER()` | 4, 5, then 6 | Exactly N rows per group, de-duplication |
| `RANK()` | 4, 4, then 6 | Competition ranking with gaps |
| `DENSE_RANK()` | 4, 4, then 5 | "N-th highest distinct value" |
| `SUM/AVG/COUNT(...) OVER` | — | Running totals, moving averages, group totals on every row |
| `LAG(x, k)` / `LEAD(x, k)` | — | Compare with the previous or next row |
| `FIRST_VALUE` / `LAST_VALUE` / `NTH_VALUE` | — | Values at positions in the frame |
| `NTILE(n)` | — | Split into n buckets (quartiles) |

The schema is in [the SQL index](README.md). SQLite supports window functions from 3.25.

## Details

### Ranking on ties

```sql
SELECT name, salary,
       ROW_NUMBER() OVER (ORDER BY salary DESC, id) AS row_num,
       RANK()       OVER (ORDER BY salary DESC) AS rnk,
       DENSE_RANK() OVER (ORDER BY salary DESC) AS dense
FROM employees
ORDER BY salary DESC, id;
```

**Result**

| name   | salary | row_num | rnk | dense |
| ------ | ------ | ------- | --- | ----- |
| Meera  | 160000 | 1       | 1   | 1     |
| Asha   | 150000 | 2       | 2   | 2     |
| Kiran  | 110000 | 3       | 3   | 3     |
| Ravi   | 90000  | 4       | 4   | 4     |
| Ravi K | 90000  | 5       | 4   | 4     |
| Neha   | 75000  | 6       | 6   | 5     |
| Arjun  | 75000  | 7       | 6   | 5     |
| Divya  | 60000  | 8       | 8   | 6     |
| Sam    | 50000  | 9       | 9   | 7     |

`ROW_NUMBER` breaks ties arbitrarily unless its `ORDER BY` has a tie-breaker; `id` here makes Ravi 4th and
Ravi K 5th on every run.

### N-th highest salary (here N = 3) with `DENSE_RANK`

```sql
SELECT DISTINCT salary
FROM (
    SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk
    FROM employees
) ranked
WHERE rnk = 3;
```

**Result**

| salary |
| ------ |
| 110000 |

* `DENSE_RANK` gives tied salaries the same rank and leaves **no gaps**; `RANK` would skip numbers after ties; `ROW_NUMBER` never ties.

### Top 2 earners per department (`ROW_NUMBER`)

```sql
SELECT department, name, salary
FROM (
    SELECT d.name AS department, e.name, e.salary,
           ROW_NUMBER() OVER (PARTITION BY e.dept_id ORDER BY e.salary DESC, e.id) AS rn
    FROM employees e
    JOIN departments d ON d.id = e.dept_id
) ranked
WHERE rn <= 2
ORDER BY department, salary DESC;
```

**Result**

| department  | name  | salary |
| ----------- | ----- | ------ |
| Engineering | Meera | 160000 |
| Engineering | Asha  | 150000 |
| HR          | Divya | 60000  |
| Sales       | Kiran | 110000 |
| Sales       | Neha  | 75000  |

### Running total of salaries by joining date

```sql
SELECT name, joining_date, salary,
       SUM(salary) OVER (ORDER BY joining_date) AS running_total
FROM employees
ORDER BY joining_date
LIMIT 4;
```

**Result**

| name  | joining_date | salary | running_total |
| ----- | ------------ | ------ | ------------- |
| Kiran | 2018-11-20   | 110000 | 110000        |
| Asha  | 2019-04-01   | 150000 | 260000        |
| Meera | 2020-01-10   | 160000 | 420000        |
| Ravi  | 2021-07-15   | 90000  | 510000        |

### Frames: moving average and group totals on every row

```sql
SELECT name, joining_date, salary,
       ROUND(AVG(salary) OVER (ORDER BY joining_date ROWS BETWEEN 1 PRECEDING AND CURRENT ROW)) AS moving_avg_2,
       SUM(salary) OVER (PARTITION BY dept_id) AS dept_payroll
FROM employees
WHERE dept_id = 1
ORDER BY joining_date;
```

**Result**

| name   | joining_date | salary | moving_avg_2 | dept_payroll |
| ------ | ------------ | ------ | ------------ | ------------ |
| Asha   | 2019-04-01   | 150000 | 150000       | 490000       |
| Meera  | 2020-01-10   | 160000 | 155000       | 490000       |
| Ravi   | 2021-07-15   | 90000  | 125000       | 490000       |
| Ravi K | 2024-06-01   | 90000  | 90000        | 490000       |

With an `ORDER BY` and no explicit frame, the default frame is `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`
(a running total, where rows tied on the ordering value are included together). Without `ORDER BY`, the frame is
the whole partition. Prefer `ROWS` when you mean "the previous N rows".

### `LAG` and `LEAD`: gaps between hires

```sql
SELECT name, joining_date,
       LAG(joining_date) OVER (ORDER BY joining_date) AS previous_hire,
       CAST(julianday(joining_date) - julianday(LAG(joining_date) OVER (ORDER BY joining_date)) AS INTEGER)
           AS days_since_previous
FROM employees
WHERE dept_id = 2
ORDER BY joining_date;
```

**Result**

| name  | joining_date | previous_hire | days_since_previous |
| ----- | ------------ | ------------- | ------------------- |
| Kiran | 2018-11-20   | NULL          | NULL                |
| Arjun | 2022-09-30   | 2018-11-20    | 1410                |
| Neha  | 2023-02-01   | 2022-09-30    | 124                 |

`julianday` is SQLite's way to subtract dates; PostgreSQL writes `joining_date - LAG(joining_date) OVER (...)`.

### Consecutive-day streaks (gaps and islands)

Subtract a row number from the date: consecutive days then share the same anchor value, which becomes a group key.

```sql
WITH logins(user_id, day) AS (
    VALUES (1, '2026-03-01'), (1, '2026-03-02'), (1, '2026-03-03'), (1, '2026-03-05'),
           (1, '2026-03-06'), (2, '2026-03-01'), (2, '2026-03-03')
),
marked AS (
    SELECT user_id, day,
           julianday(day) - ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY day) AS anchor
    FROM logins
)
SELECT user_id, MIN(day) AS streak_start, MAX(day) AS streak_end, COUNT(*) AS days
FROM marked
GROUP BY user_id, anchor
ORDER BY user_id, streak_start;
```

**Result**

| user_id | streak_start | streak_end | days |
| ------- | ------------ | ---------- | ---- |
| 1       | 2026-03-01   | 2026-03-03 | 3    |
| 1       | 2026-03-05   | 2026-03-06 | 2    |
| 2       | 2026-03-01   | 2026-03-01 | 1    |
| 2       | 2026-03-03   | 2026-03-03 | 1    |

User 1 logged in 3 days, missed a day, then 2 more; user 2 never logged in on consecutive days.

## Interview Questions

### Q: ROW_NUMBER vs RANK vs DENSE_RANK on ties.

All three number rows in the window's order. `ROW_NUMBER` always gives distinct numbers, breaking ties
arbitrarily. `RANK` gives tied rows the same number and then skips (1, 2, 2, 4). `DENSE_RANK` gives ties the same
number without gaps (1, 2, 2, 3). Use `ROW_NUMBER` for "exactly two rows per group", `DENSE_RANK` for "the third
highest distinct salary", and `RANK` for competition-style standings.

*Follow-ups:* how do you make `ROW_NUMBER` deterministic (add a unique tie-breaker to its `ORDER BY`).

### Q: N-th highest salary and top N per group.

Rank in a subquery or CTE, then filter on the rank outside, because `WHERE` runs before window functions:
`WHERE dr = 3` over `DENSE_RANK() OVER (ORDER BY salary DESC)` for the third highest distinct salary;
`WHERE rn <= 2` over `ROW_NUMBER() OVER (PARTITION BY dept_id ORDER BY salary DESC)` for the top two per department.

*Follow-ups:* top two per department including ties (use `DENSE_RANK` or `RANK` instead of `ROW_NUMBER`).

### Q: Running total and moving average with a frame clause.

`SUM(amount) OVER (ORDER BY day)` is a running total (default frame: from the partition's start to the current
row). `AVG(amount) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)` is a 7-row moving average. Add
`PARTITION BY` to restart per group.

*Follow-ups:* `ROWS` vs `RANGE` (`ROWS` counts physical rows; `RANGE` includes every row tied with the current
ordering value, so a running total over duplicate dates jumps by both rows at once).

### Q: LAG and LEAD: day-over-day change, and consecutive-day streaks.

`value - LAG(value) OVER (ORDER BY day)` is the change from the previous row; `LEAD` looks ahead. For streaks,
subtract `ROW_NUMBER()` from the date: within a run of consecutive days both increase by one, so the difference is
constant and becomes the group key (gaps and islands). Group by it and take `MIN`, `MAX` and `COUNT`.

*Follow-ups:* what does `LAG` return on the first row (`NULL`, or a default given as its third argument).

## Gotchas

* You cannot use a window function in `WHERE`, `GROUP BY` or `HAVING`; filter in an outer query.
* `LAST_VALUE` with the default frame returns the current row; set the frame to `ROWS BETWEEN UNBOUNDED PRECEDING
  AND UNBOUNDED FOLLOWING`.
* MySQL supports window functions only from 8.0.
* A window `ORDER BY` does not order the final output; add an outer `ORDER BY`.

## Where I Used It

Not used in a project yet as a standalone exercise.

## Related

* [SQL index](README.md)
* Previous: [Subqueries and EXISTS](04_Subqueries_and_EXISTS.md)
* Next: [CTEs and Recursive Queries](06_CTEs_and_Recursion.md)
* [Classic Interview Problems](07_Classic_Problems.md) use these patterns.

## Sources

PostgreSQL documentation, section 3.5 (Window Functions tutorial), section 4.2.8 (window function calls and frames)
and section 9.22 (Window Functions). SQLite documentation, "Window Functions".
