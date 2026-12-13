# Support and Troubleshooting Queries

**Subject:** SQL · **Status:** Draft · **Asked by:** service

## One-Minute Answer

In an application-support role SQL is mostly read-only investigation. Find the customer by an identifier they can
give you (phone, loan or account number), read their latest rows newest first, compare what the system recorded with
what the customer says, and explain or escalate with evidence such as a reference number and a timestamp. A handful
of query shapes cover most tickets: lookup by identifier, latest N rows, rows stuck in a status for too long,
duplicates (a double debit), missing matches (a failure with no later success), SLA breaches computed with `CASE`
and date arithmetic, and summary counts for a daily report. Changing data is the exception: run the `WHERE` as a
`SELECT` first, change inside a transaction with a guard condition, check the rows-affected count, verify, then
`COMMIT` and record what you did in the ticket.

## Core Idea

| Customer says or manager asks | Query shape | Section |
|---|---|---|
| "I paid, but it is not showing" | Lookup by phone, latest payments first | Investigating one customer |
| "My payment is stuck" | `PENDING` and older than a threshold | Stuck payments |
| "Money was debited twice" | `GROUP BY` customer, amount, day `HAVING COUNT(*) > 1` | Double debits |
| "Who still needs a call back?" | Failure with no later success (`NOT EXISTS`) | Failures never retried |
| "Which tickets breached SLA?" | `CASE` priority to SLA hours, compare with age | SLA breaches |
| "Send me today's numbers" | `GROUP BY` with conditional counts | Daily report |
| "Please correct this record" | `SELECT`, `BEGIN`, guarded `UPDATE`, verify, `COMMIT` | [Changing Data Safely](12_Safe_Changes_and_Errors.md) |

The queries use the support tables in [the SQL index](README.md) and treat `'2025-03-10 18:00:00'` as "now".

## Details

### Investigating one customer

Imran calls from 9890012345: "I paid this month's EMI but the app shows it unpaid."

```sql
SELECT p.id, p.amount, p.status, p.ref_no, p.paid_at
FROM payments p
JOIN customers c ON c.id = p.customer_id
WHERE c.phone = '9890012345'
ORDER BY p.paid_at DESC
LIMIT 5;
```

**Result**

| id  | amount | status  | ref_no  | paid_at             |
| --- | ------ | ------- | ------- | ------------------- |
| 4   | 3100   | PENDING | UTR1004 | 2025-03-08 14:05:00 |
| 9   | 3100   | SUCCESS | UTR1009 | 2025-02-08 13:00:00 |

The March payment is `PENDING`, not failed: the bank has the money and the confirmation has not arrived. Tell the
customer that, quote reference UTR1004, give the turnaround time, and raise it with the payments team. Do not ask
them to pay again: if the pending payment later succeeds, that becomes a double debit.

### Stuck payments

```sql
SELECT p.id, TRIM(c.name) AS name, p.amount, p.paid_at,
       ROUND((julianday('2025-03-10 18:00:00') - julianday(p.paid_at)) * 24) AS hours_pending
FROM payments p
JOIN customers c ON c.id = p.customer_id
WHERE p.status = 'PENDING'
  AND p.paid_at < datetime('2025-03-10 18:00:00', '-1 day')
ORDER BY p.paid_at;
```

**Result**

| id  | name       | amount | paid_at             | hours_pending |
| --- | ---------- | ------ | ------------------- | ------------- |
| 4   | Imran Khan | 3100   | 2025-03-08 14:05:00 | 52            |

Payment 10 is also pending but is only a few hours old, so the 24-hour threshold leaves it out.

### Double debits

```sql
SELECT customer_id, amount, date(paid_at) AS day, COUNT(*) AS debits,
       MIN(ref_no) AS first_ref, MAX(ref_no) AS last_ref
FROM payments
WHERE status = 'SUCCESS'
GROUP BY customer_id, amount, date(paid_at)
HAVING COUNT(*) > 1;
```

**Result**

| customer_id | amount | day        | debits | first_ref | last_ref |
| ----------- | ------ | ---------- | ------ | --------- | -------- |
| 4           | 5600   | 2025-03-05 | 2      | UTR1005   | UTR1006  |

Two successful 5,600 payments a minute apart: one is a refund case. To list every reference in one cell, use
`GROUP_CONCAT` (MySQL, SQLite), `LISTAGG` (Oracle) or `STRING_AGG` (SQL Server, PostgreSQL). Systems prevent this
with an idempotency key: a unique constraint on the client's request id, so a retried request cannot post twice.

### Failures never retried

A failed payment followed by a later success needs no action; one without needs a call.

```sql
SELECT f.id AS failed_payment, TRIM(c.name) AS name, f.amount, f.paid_at
FROM payments f
JOIN customers c ON c.id = f.customer_id
WHERE f.status = 'FAILED'
  AND NOT EXISTS (
      SELECT 1
      FROM payments s
      WHERE s.customer_id = f.customer_id
        AND s.status = 'SUCCESS'
        AND s.paid_at > f.paid_at
  );
```

**Result**

| failed_payment | name        | amount | paid_at             |
| -------------- | ----------- | ------ | ------------------- |
| 7              | rohan mehta | 2500   | 2025-03-09 20:45:00 |

Priya's failure at 09:00 on 2 March was followed by a success at 09:20, so only Rohan's remains.

### SLA breaches

Resolution targets: P1 4 hours, P2 8, P3 24, P4 48. Unresolved tickets are aged up to "now".

```sql
WITH aged AS (
    SELECT id, priority, status,
           CASE priority WHEN 'P1' THEN 4 WHEN 'P2' THEN 8 WHEN 'P3' THEN 24 ELSE 48 END AS sla_hours,
           (julianday(COALESCE(resolved_at, '2025-03-10 18:00:00')) - julianday(opened_at)) * 24 AS hours_taken
    FROM tickets
)
SELECT id, priority, status, sla_hours, ROUND(hours_taken, 1) AS hours_taken
FROM aged
WHERE hours_taken > sla_hours
ORDER BY hours_taken DESC;
```

**Result**

| id  | priority | status      | sla_hours | hours_taken |
| --- | -------- | ----------- | --------- | ----------- |
| 3   | P1       | In Progress | 4         | 104         |
| 6   | P3       | Resolved    | 24        | 103.5       |
| 2   | P1       | Open        | 4         | 33          |
| 7   | P2       | Open        | 8         | 10          |

The CTE computes each value once so the outer `WHERE` can use it; without it the whole `CASE` and the date
arithmetic would be repeated in the filter. In a real system the targets live in an SLA table joined on priority.

### Daily report

```sql
SELECT category,
       COUNT(*) AS total,
       SUM(CASE WHEN status IN ('Open', 'In Progress') THEN 1 ELSE 0 END) AS pending,
       SUM(CASE WHEN priority = 'P1' THEN 1 ELSE 0 END) AS p1
FROM tickets
GROUP BY category
ORDER BY pending DESC, category;
```

**Result**

| category  | total | pending | p1  |
| --------- | ----- | ------- | --- |
| Payment   | 3     | 2       | 2   |
| Login     | 2     | 1       | 0   |
| Statement | 2     | 1       | 0   |
| KYC       | 1     | 0       | 0   |

Workload per agent, counting unassigned tickets too (`LEFT JOIN`, then `COALESCE` for the missing name):

```sql
SELECT COALESCE(e.name, 'Unassigned') AS agent, COUNT(*) AS open_tickets
FROM tickets t
LEFT JOIN employees e ON e.id = t.assignee_id
WHERE t.status IN ('Open', 'In Progress')
GROUP BY e.name
ORDER BY open_tickets DESC, agent;
```

**Result**

| agent      | open_tickets |
| ---------- | ------------ |
| Unassigned | 2            |
| Arjun      | 1            |
| Neha       | 1            |

Customers with no successful payment this month, for the collections call list:

```sql
SELECT c.id, TRIM(c.name) AS name
FROM customers c
WHERE NOT EXISTS (
    SELECT 1
    FROM payments p
    WHERE p.customer_id = c.id
      AND p.status = 'SUCCESS'
      AND p.paid_at >= '2025-03-01' AND p.paid_at < '2025-04-01'
)
ORDER BY c.id;
```

**Result**

| id  | name        |
| --- | ----------- |
| 3   | Imran Khan  |
| 5   | rohan mehta |
| 6   | Kavya Iyer  |

## Interview Questions

### Q: A customer says the EMI was debited but the app shows it unpaid. How do you investigate?

Verify the caller, then find the customer by phone or loan number and list their latest payments, newest first. If
the payment is `PENDING`, explain that confirmation is awaited, quote the reference, give the turnaround time and
escalate to the payments team; if `FAILED`, check whether a later attempt succeeded; if there is no row at all, ask
for the bank's reference (UTR) and escalate with it. Record every step in the ticket.

*Follow-ups:* why not ask the customer to pay again (a pending payment that later succeeds becomes a double debit);
what evidence to attach (reference, amount, timestamp, screenshot of the query result with personal data masked).

### Q: How do you find duplicate payments?

Group successful payments by customer, amount and day, and keep groups with `COUNT(*) > 1`. Show the references with
`MIN`/`MAX` or a string aggregate so the payments team can act on them.

*Follow-ups:* tighten "same day" to "within five minutes" with a self join on the time difference; how an
idempotency key prevents it.

### Q: Write a query for tickets that breached their SLA.

Map priority to target hours with `CASE` (or join an SLA table), compute hours from opening to resolution, using
now for unresolved tickets via `COALESCE(resolved_at, now)`, and keep rows where hours taken exceed the target. A CTE
avoids repeating the expressions in the `WHERE`.

*Follow-ups:* business hours instead of clock hours; tickets about to breach (within the next hour).

## Gotchas

* Pending is not failed; never advise a repeat payment while a pending one may still succeed.
* Check the time zone of stored timestamps: a UTC column puts an Indian 1 a.m. payment on the previous day.
* Status values can be case-sensitive (`'SUCCESS'` vs `'Success'`); check the distinct values first with
  `SELECT DISTINCT status`.
* Mask phone, account and card numbers before pasting results into tickets, chats or emails.

## Where I Used It

* [ledger-engine](https://github.com/Surge77/ledger-engine) puts a unique constraint on `idempotency_key`, so a replayed
  transfer request is applied once: the database-side fix for the double debits found above.

## Related

* [SQL index](README.md)
* Previous: [Built-in Functions and Dialect Differences](10_Functions_and_Dialects.md)
* Next: [Changing Data Safely, Errors and Slow Queries](12_Safe_Changes_and_Errors.md)
* [Subqueries and EXISTS](04_Subqueries_and_EXISTS.md) and [Joins](02_Joins.md) for anti-joins

## Sources

SQLite documentation, "Date And Time Functions" and "Built-in Aggregate Functions". Oracle Database SQL Language
Reference, "LISTAGG"; Microsoft Learn, "STRING_AGG (Transact-SQL)"; MySQL 8.0 Reference Manual, "Aggregate Function
Descriptions" (`GROUP_CONCAT`). PostgreSQL documentation, section 9.24 (Subquery Expressions: `EXISTS`). AXELOS,
ITIL 4 Foundation, for the incident and service-level vocabulary.
