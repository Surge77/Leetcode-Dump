# Built-in Functions and Dialect Differences

**Subject:** SQL · **Status:** Draft · **Asked by:** service

## One-Minute Answer

Four groups of functions cover most day-to-day queries. **String**: `UPPER`/`LOWER`, `TRIM`, `LENGTH`, `SUBSTR`,
`INSTR`, `REPLACE` and concatenation, used to clean, search and mask text. **Number**: `ROUND`, `CEIL`, `FLOOR`,
`ABS`, `MOD`. **Date**: the current date and time, adding an interval, the difference between two timestamps, and
extracting or formatting parts of a date. **NULL and conditional**: `COALESCE`, `NULLIF`, `CASE` and `CAST`. The ideas
are the same in every database but the names differ: Oracle writes `NVL`, `SYSDATE`, `||` and `TO_CHAR`; MySQL
writes `IFNULL`, `NOW()`, `CONCAT` and `DATE_FORMAT`; SQL Server writes `ISNULL`, `GETDATE()`, `+` and `FORMAT`.
`COALESCE`, `CASE` and `CAST` are standard and run everywhere, so reach for them first, and state which database
you are writing for when the answer depends on it.

## Core Idea

| Task | Oracle | MySQL | SQL Server | PostgreSQL |
|---|---|---|---|---|
| Fallback for `NULL` | `NVL(x, y)`, `COALESCE` | `IFNULL(x, y)`, `COALESCE` | `ISNULL(x, y)`, `COALESCE` | `COALESCE` |
| Concatenate | `a \|\| b`, `CONCAT(a, b)` (two arguments) | `CONCAT(a, b, ...)` | `a + b`, `CONCAT(...)` | `a \|\| b`, `CONCAT(...)` |
| Substring | `SUBSTR(s, start, len)` | `SUBSTRING(s, start, len)` | `SUBSTRING(s, start, len)` | `SUBSTRING(s FROM start FOR len)`, `SUBSTR` |
| Length in characters | `LENGTH(s)` | `CHAR_LENGTH(s)` (`LENGTH` counts bytes) | `LEN(s)` (ignores trailing spaces) | `LENGTH(s)` |
| Find a substring | `INSTR(s, sub)` | `INSTR(s, sub)`, `LOCATE(sub, s)` | `CHARINDEX(sub, s)` | `POSITION(sub IN s)` |
| Now | `SYSDATE`, `SYSTIMESTAMP` | `NOW()`, `CURDATE()` | `GETDATE()`, `SYSDATETIME()` | `NOW()`, `CURRENT_DATE` |
| Add 7 days | `d + 7`, `d + INTERVAL '7' DAY` | `DATE_ADD(d, INTERVAL 7 DAY)` | `DATEADD(day, 7, d)` | `d + INTERVAL '7 days'` |
| Days between | `d2 - d1` | `DATEDIFF(d2, d1)` | `DATEDIFF(day, d1, d2)` | `d2::date - d1::date` |
| Year of a date | `EXTRACT(YEAR FROM d)` | `YEAR(d)` | `YEAR(d)`, `DATEPART(year, d)` | `EXTRACT(YEAR FROM d)` |
| Date to text | `TO_CHAR(d, 'DD-MM-YYYY')` | `DATE_FORMAT(d, '%d-%m-%Y')` | `FORMAT(d, 'dd-MM-yyyy')` | `TO_CHAR(d, 'DD-MM-YYYY')` |
| Text to date | `TO_DATE(s, 'DD-MM-YYYY')` | `STR_TO_DATE(s, '%d-%m-%Y')` | `CONVERT(date, s, 105)` | `TO_DATE(s, 'DD-MM-YYYY')` |
| If-then | `CASE`, `DECODE` | `CASE`, `IF()` | `CASE`, `IIF()` | `CASE` |

SQLite, which runs the queries in this folder, writes `||`, `substr`, `instr`, `length`, `IFNULL` or `COALESCE`, and
does date arithmetic with `datetime()`, `julianday()` and `strftime()`. Queries that need "now" use the fixed
timestamp `'2025-03-10 18:00:00'` so their results never change; in production write `SYSDATE`, `NOW()` or
`GETDATE()` instead.

## Details

### Finding badly typed names

Data-quality checks are a common support task: names with stray spaces or a lowercase first letter.

```sql
SELECT id, '[' || name || ']' AS stored, LENGTH(name) AS len, LENGTH(TRIM(name)) AS trimmed_len
FROM customers
WHERE name <> TRIM(name) OR SUBSTR(name, 1, 1) <> UPPER(SUBSTR(name, 1, 1));
```

**Result**

| id  | stored         | len | trimmed_len |
| --- | -------------- | --- | ----------- |
| 5   | [rohan mehta ] | 12  | 11          |

The brackets make the trailing space visible. To repair the first letter, `UPPER(SUBSTR(TRIM(name), 1, 1)) ||
SUBSTR(TRIM(name), 2)`; Oracle and PostgreSQL also have `INITCAP`, which capitalises every word.

### Masking phone numbers

Share only the last four digits in tickets, emails and screenshots:

```sql
SELECT id, COALESCE('XXXXXX' || SUBSTR(phone, -4), 'no phone') AS phone_masked
FROM customers
ORDER BY id;
```

**Result**

| id  | phone_masked |
| --- | ------------ |
| 1   | XXXXXX3210   |
| 2   | XXXXXX1122   |
| 3   | XXXXXX2345   |
| 4   | no phone     |
| 5   | XXXXXX2233   |
| 6   | XXXXXX2100   |

A negative start counts from the right (Oracle and MySQL agree; SQL Server writes `RIGHT(phone, 4)`). Customer 4 has
no phone, and `'XXXXXX' || NULL` is `NULL`, so `COALESCE` supplies the fallback. Oracle is the exception: it treats
`NULL` as an empty string inside `||`, so there the same expression returns `'XXXXXX'`.

### Splitting an email address

```sql
SELECT SUBSTR(email, INSTR(email, '@') + 1) AS domain, COUNT(*) AS customers
FROM customers
WHERE email IS NOT NULL
GROUP BY domain
ORDER BY customers DESC, domain;
```

**Result**

| domain   | customers |
| -------- | --------- |
| mail.com | 4         |
| corp.in  | 1         |

`INSTR` finds the `@`, and `SUBSTR` from one past it returns the domain; `SUBSTR(email, 1, INSTR(email, '@') - 1)`
returns the user name.

### Numbers and integer division

```sql
SELECT 7 / 2 AS int_div, 7 / 2.0 AS real_div, 7 % 2 AS remainder, ROUND(7 / 2.0) AS rounded, ABS(-5) AS abs_val;
```

**Result**

| int_div | real_div | remainder | rounded | abs_val |
| ------- | -------- | --------- | ------- | ------- |
| 3       | 3.5      | 1         | 4       | 5       |

Two integers divide to an integer in SQLite, PostgreSQL and SQL Server, so `7 / 2` is 3 there; MySQL and Oracle
return 3.5. Multiply by `1.0` or `CAST` one side before dividing whenever the answer is a rate or a percentage.
Oracle writes the remainder as `MOD(7, 2)`; `CEIL` and `FLOOR` round up and down everywhere except SQL Server, which
spells the first `CEILING`.

### `COALESCE` across several columns

The first contact detail on file for each customer:

```sql
SELECT id, COALESCE(email, phone, 'no contact') AS contact
FROM customers
ORDER BY id;
```

**Result**

| id  | contact             |
| --- | ------------------- |
| 1   | aarav@mail.com      |
| 2   | priya.nair@mail.com |
| 3   | 9890012345          |
| 4   | sneha@corp.in       |
| 5   | rohan@mail.com      |
| 6   | kavya@mail.com      |

### Ticket age in hours

```sql
SELECT id, priority, opened_at,
       ROUND((julianday('2025-03-10 18:00:00') - julianday(opened_at)) * 24, 1) AS age_hours
FROM tickets
WHERE status IN ('Open', 'In Progress')
ORDER BY age_hours DESC;
```

**Result**

| id  | priority | opened_at           | age_hours |
| --- | -------- | ------------------- | --------- |
| 3   | P1       | 2025-03-06 10:00:00 | 104       |
| 2   | P1       | 2025-03-09 09:00:00 | 33        |
| 7   | P2       | 2025-03-10 08:00:00 | 10        |
| 5   | P4       | 2025-03-10 12:00:00 | 6         |

`julianday` turns a timestamp into a day count with a fraction, so the difference times 24 is hours. The same
question is `(SYSDATE - opened_at) * 24` in Oracle (for `DATE` columns), `TIMESTAMPDIFF(HOUR, opened_at, NOW())` in
MySQL and `DATEDIFF(hour, opened_at, GETDATE())` in SQL Server.

### Month-wise totals and the last seven days

```sql
SELECT strftime('%Y-%m', paid_at) AS month,
       COUNT(*) AS attempts,
       SUM(CASE WHEN status = 'SUCCESS' THEN amount ELSE 0 END) AS collected
FROM payments
GROUP BY month
ORDER BY month;
```

**Result**

| month   | attempts | collected |
| ------- | -------- | --------- |
| 2025-02 | 2        | 7600      |
| 2025-03 | 8        | 22900     |

```sql
SELECT id, strftime('%d-%m-%Y %H:%M', paid_at) AS paid, status
FROM payments
WHERE paid_at >= datetime('2025-03-10 18:00:00', '-7 days')
ORDER BY paid_at;
```

**Result**

| id  | paid             | status  |
| --- | ---------------- | ------- |
| 5   | 05-03-2025 11:30 | SUCCESS |
| 6   | 05-03-2025 11:31 | SUCCESS |
| 4   | 08-03-2025 14:05 | PENDING |
| 7   | 09-03-2025 20:45 | FAILED  |
| 10  | 10-03-2025 09:30 | PENDING |

The filter compares the raw column with a computed bound, so an index on `paid_at` can still be used. Writing
`WHERE date(paid_at) = '2025-03-05'` works but wraps the column in a function, which stops an ordinary index from
being used on a large table.

## Interview Questions

### Q: COALESCE vs NVL vs IFNULL vs ISNULL?

All return a fallback when a value is `NULL`. `COALESCE(a, b, c, ...)` is standard SQL, takes any number of
arguments and returns the first non-null one. `NVL` (Oracle), `IFNULL` (MySQL, SQLite) and `ISNULL` (SQL Server)
take exactly two. Prefer `COALESCE` because it runs everywhere.

*Follow-ups:* `NULLIF(a, b)` returns `NULL` when the two are equal, which guards a division:
`total / NULLIF(count, 0)`; Oracle's `NVL2(x, if_not_null, if_null)`.

### Q: How do you find the rows created today, or in the last seven days?

Compare the timestamp column with computed bounds: `created_at >= CURRENT_DATE` (Oracle: `TRUNC(SYSDATE)`, SQL
Server: `CAST(GETDATE() AS date)`) for today, and `created_at >= NOW() - INTERVAL 7 DAY` (Oracle: `SYSDATE - 7`, SQL Server: `DATEADD(day, -7,
GETDATE())`) for the last week. Keep the column bare so an index on it still helps.

*Follow-ups:* time zones (a server storing UTC puts a payment made at 1 a.m. in India, UTC+5:30, on the previous
day); the half-open range for a whole month (`>= '2025-03-01' AND < '2025-04-01'`).

### Q: How do you extract the domain from an email, or mask a phone number?

Domain: `SUBSTR(email, INSTR(email, '@') + 1)` (SQL Server: `SUBSTRING(email, CHARINDEX('@', email) + 1, 100)`).
Mask: `'XXXXXX' || SUBSTR(phone, -4)` or `CONCAT('XXXXXX', RIGHT(phone, 4))`. Mention why you mask: customer data
shared in tickets and chats should expose only what the reader needs.

*Follow-ups:* `REPLACE(phone, ' ', '')` to strip spaces before comparing; validating an email with `LIKE '%_@_%._%'`
or `REGEXP` (MySQL), `REGEXP_LIKE` (Oracle) or `~` (PostgreSQL).

### Q: CHAR vs VARCHAR (VARCHAR2 in Oracle)?

`CHAR(n)` is fixed length and pads shorter values with spaces; `VARCHAR(n)` (Oracle `VARCHAR2`) stores only the
characters given, up to `n`. Use `CHAR` for codes that are always the same length (a two-letter state code) and
`VARCHAR` for names and addresses.

*Follow-ups:* comparing a padded `CHAR` with a `VARCHAR`; why Oracle recommends `VARCHAR2` over `VARCHAR`
(the plain name is reserved for possible future semantics).

### Q: Why did 7 / 2 return 3?

The database divided two integers and kept an integer, as PostgreSQL, SQL Server and SQLite do. Make one operand
decimal (`7 / 2.0`, `7 * 1.0 / 2` or `CAST(7 AS DECIMAL(10, 2)) / 2`). MySQL's `/` always returns a decimal and it
has `DIV` for integer division.

*Follow-ups:* percentages written as `100 * a / b` truncating to 0; `ROUND` vs truncation (`TRUNC` in Oracle).

## Gotchas

* Oracle treats an empty string as `NULL`, so `WHERE col = ''` matches nothing there.
* In MySQL, `||` means logical OR unless `PIPES_AS_CONCAT` is set; use `CONCAT`, and remember `CONCAT` returns
  `NULL` if any argument is `NULL`.
* MySQL's `LENGTH` counts bytes, so a name typed in Devanagari reports about three times its character count; use
  `CHAR_LENGTH`.
* Dates stored as text sort correctly only in `YYYY-MM-DD` order; `DD-MM-YYYY` text sorts by day first.
* Wrapping an indexed column in a function (`UPPER(email) = ...`, `date(paid_at) = ...`) prevents an ordinary index
  from being used; transform the constant instead, or add an expression index.

## Where I Used It

Not used in a project yet as a standalone exercise.

## Related

* [SQL index](README.md)
* Previous: [SQL Basics: Command Families, Filters and Set Operators](09_Basics_Filters_and_Set_Operators.md)
* Next: [Support and Troubleshooting Queries](11_Support_Troubleshooting.md)
* [Aggregation, GROUP BY and HAVING](03_Aggregation.md) for `CASE` inside `SUM`

## Sources

SQLite documentation, "Built-In Scalar SQL Functions" and "Date And Time Functions". Oracle Database SQL Language
Reference, "Single-Row Functions" (`NVL`, `SUBSTR`, `INSTR`, `TO_CHAR`, `TO_DATE`) and "Datetime/Interval
Arithmetic". MySQL 8.0 Reference Manual, "String Functions and Operators" and "Date and Time Functions". Microsoft
Learn, "String Functions (Transact-SQL)", "DATEADD", "DATEDIFF" and "CAST and CONVERT". PostgreSQL documentation,
sections 9.4 (String Functions) and 9.9 (Date/Time Functions).
