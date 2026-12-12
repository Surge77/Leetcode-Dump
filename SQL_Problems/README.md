# SQL Problems: Top SQL 50 in Five Dialects

LeetCode's [Top SQL 50](https://leetcode.com/studyplan/top-sql-50/) study plan, in its own section order, plus
seven classic database problems. Every note solves its problem in **MySQL, PostgreSQL, SQL Server, Oracle and
Pandas**, says what had to change between the dialects, and is checked on all five against LeetCode's examples.

The concepts behind each problem are taught in [Interview_Prep/SQL](../Interview_Prep/SQL/README.md); the Theory
column below links the page for each one.

## How to use it with the study plan

1. Solve the problem on LeetCode in the dialect your target company uses (MySQL if unsure) before opening the note.
2. Compare with the note's version, then read **Dialect Differences**: those are the questions an interviewer asks
   when you switch databases (`LIMIT` vs `TOP` vs `FETCH FIRST`, `IFNULL` vs `COALESCE`, date arithmetic).
3. Read **Traps**, then log your attempt under **My Attempts** and set the status to `Solved` once you can write
   the query cold.

## How the notes are checked

`python tools/verify/sql_check.py` builds each example's tables on every engine, runs the solution and compares
its output with LeetCode's expected result: as a set of rows unless the note says `order: required`, with
numbers compared after rounding to 5 decimals. CI ([sql-check](../.github/workflows/sql-check.yml)) runs it on
MySQL 8.0 and PostgreSQL 16 (preinstalled on GitHub's Ubuntu runner), SQL Server 2022 and Oracle Database 23ai
Free (containers), and pandas 2.2 (LeetCode's major version). Locally the engines you have running are checked
and the rest are skipped:

```
pip install --require-hashes --no-deps -r requirements-sql.txt
python tools/verify/sql_check.py 1757 --only Pandas
```

The servers run with their default settings, so MySQL rejects a `GROUP BY` that selects ungrouped columns
(`ONLY_FULL_GROUP_BY`), the way a strict production database does. `python tools/build_index.py --check` checks
the note format and this page's table; `python tools/new_note.py sql N --difficulty Easy` starts a new note from
[the template](../LeetcodeTemplates/SqlTemplate.md).

## Progress

<!-- generated:sql-progress -->

**0 of 57 written; 0 marked Solved.**

### Select

| # | Problem | Difficulty | Status | Theory |
|---|---|---|---|---|
| 1757 | [Recyclable and Low Fat Products](https://leetcode.com/problems/recyclable-and-low-fat-products/) (no note yet) | | | [09](../Interview_Prep/SQL/09_Basics_Filters_and_Set_Operators.md) |
| 584 | [Find Customer Referee](https://leetcode.com/problems/find-customer-referee/) (no note yet) | | | [09](../Interview_Prep/SQL/09_Basics_Filters_and_Set_Operators.md) |
| 595 | [Big Countries](https://leetcode.com/problems/big-countries/) (no note yet) | | | [09](../Interview_Prep/SQL/09_Basics_Filters_and_Set_Operators.md) |
| 1148 | [Article Views I](https://leetcode.com/problems/article-views-i/) (no note yet) | | | [09](../Interview_Prep/SQL/09_Basics_Filters_and_Set_Operators.md) |
| 1683 | [Invalid Tweets](https://leetcode.com/problems/invalid-tweets/) (no note yet) | | | [09](../Interview_Prep/SQL/09_Basics_Filters_and_Set_Operators.md) |

### Basic Joins

| # | Problem | Difficulty | Status | Theory |
|---|---|---|---|---|
| 1378 | [Replace Employee ID With The Unique Identifier](https://leetcode.com/problems/replace-employee-id-with-the-unique-identifier/) (no note yet) | | | [02](../Interview_Prep/SQL/02_Joins.md) |
| 1068 | [Product Sales Analysis I](https://leetcode.com/problems/product-sales-analysis-i/) (no note yet) | | | [02](../Interview_Prep/SQL/02_Joins.md) |
| 1581 | [Customer Who Visited but Did Not Make Any Transactions](https://leetcode.com/problems/customer-who-visited-but-did-not-make-any-transactions/) (no note yet) | | | [02](../Interview_Prep/SQL/02_Joins.md) |
| 197 | [Rising Temperature](https://leetcode.com/problems/rising-temperature/) (no note yet) | | | [02](../Interview_Prep/SQL/02_Joins.md) |
| 1661 | [Average Time of Process per Machine](https://leetcode.com/problems/average-time-of-process-per-machine/) (no note yet) | | | [02](../Interview_Prep/SQL/02_Joins.md) |
| 577 | [Employee Bonus](https://leetcode.com/problems/employee-bonus/) (no note yet) | | | [02](../Interview_Prep/SQL/02_Joins.md) |
| 1280 | [Students and Examinations](https://leetcode.com/problems/students-and-examinations/) (no note yet) | | | [02](../Interview_Prep/SQL/02_Joins.md) |
| 570 | [Managers with at Least 5 Direct Reports](https://leetcode.com/problems/managers-with-at-least-5-direct-reports/) (no note yet) | | | [02](../Interview_Prep/SQL/02_Joins.md) |
| 1934 | [Confirmation Rate](https://leetcode.com/problems/confirmation-rate/) (no note yet) | | | [03](../Interview_Prep/SQL/03_Aggregation.md) |

### Basic Aggregate Functions

| # | Problem | Difficulty | Status | Theory |
|---|---|---|---|---|
| 620 | [Not Boring Movies](https://leetcode.com/problems/not-boring-movies/) (no note yet) | | | [09](../Interview_Prep/SQL/09_Basics_Filters_and_Set_Operators.md) |
| 1251 | [Average Selling Price](https://leetcode.com/problems/average-selling-price/) (no note yet) | | | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 1075 | [Project Employees I](https://leetcode.com/problems/project-employees-i/) (no note yet) | | | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 1633 | [Percentage of Users Attended a Contest](https://leetcode.com/problems/percentage-of-users-attended-a-contest/) (no note yet) | | | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 1211 | [Queries Quality and Percentage](https://leetcode.com/problems/queries-quality-and-percentage/) (no note yet) | | | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 1193 | [Monthly Transactions I](https://leetcode.com/problems/monthly-transactions-i/) (no note yet) | | | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 1174 | [Immediate Food Delivery II](https://leetcode.com/problems/immediate-food-delivery-ii/) (no note yet) | | | [04](../Interview_Prep/SQL/04_Subqueries_and_EXISTS.md) |
| 550 | [Game Play Analysis IV](https://leetcode.com/problems/game-play-analysis-iv/) (no note yet) | | | [04](../Interview_Prep/SQL/04_Subqueries_and_EXISTS.md) |

### Sorting and Grouping

| # | Problem | Difficulty | Status | Theory |
|---|---|---|---|---|
| 2356 | [Number of Unique Subjects Taught by Each Teacher](https://leetcode.com/problems/number-of-unique-subjects-taught-by-each-teacher/) (no note yet) | | | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 1141 | [User Activity for the Past 30 Days I](https://leetcode.com/problems/user-activity-for-the-past-30-days-i/) (no note yet) | | | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 1070 | [Product Sales Analysis III](https://leetcode.com/problems/product-sales-analysis-iii/) (no note yet) | | | [04](../Interview_Prep/SQL/04_Subqueries_and_EXISTS.md) |
| 596 | [Classes With at Least 5 Students](https://leetcode.com/problems/classes-with-at-least-5-students/) (no note yet) | | | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 1729 | [Find Followers Count](https://leetcode.com/problems/find-followers-count/) (no note yet) | | | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 619 | [Biggest Single Number](https://leetcode.com/problems/biggest-single-number/) (no note yet) | | | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 1045 | [Customers Who Bought All Products](https://leetcode.com/problems/customers-who-bought-all-products/) (no note yet) | | | [03](../Interview_Prep/SQL/03_Aggregation.md) |

### Advanced Select and Joins

| # | Problem | Difficulty | Status | Theory |
|---|---|---|---|---|
| 1731 | [The Number of Employees Which Report to Each Employee](https://leetcode.com/problems/the-number-of-employees-which-report-to-each-employee/) (no note yet) | | | [02](../Interview_Prep/SQL/02_Joins.md) |
| 1789 | [Primary Department for Each Employee](https://leetcode.com/problems/primary-department-for-each-employee/) (no note yet) | | | [02](../Interview_Prep/SQL/02_Joins.md) |
| 610 | [Triangle Judgement](https://leetcode.com/problems/triangle-judgement/) (no note yet) | | | [09](../Interview_Prep/SQL/09_Basics_Filters_and_Set_Operators.md) |
| 180 | [Consecutive Numbers](https://leetcode.com/problems/consecutive-numbers/) (no note yet) | | | [05](../Interview_Prep/SQL/05_Window_Functions.md) |
| 1164 | [Product Price at a Given Date](https://leetcode.com/problems/product-price-at-a-given-date/) (no note yet) | | | [04](../Interview_Prep/SQL/04_Subqueries_and_EXISTS.md) |
| 1204 | [Last Person to Fit in the Bus](https://leetcode.com/problems/last-person-to-fit-in-the-bus/) (no note yet) | | | [05](../Interview_Prep/SQL/05_Window_Functions.md) |
| 1907 | [Count Salary Categories](https://leetcode.com/problems/count-salary-categories/) (no note yet) | | | [03](../Interview_Prep/SQL/03_Aggregation.md) |

### Subqueries

| # | Problem | Difficulty | Status | Theory |
|---|---|---|---|---|
| 1978 | [Employees Whose Manager Left the Company](https://leetcode.com/problems/employees-whose-manager-left-the-company/) (no note yet) | | | [04](../Interview_Prep/SQL/04_Subqueries_and_EXISTS.md) |
| 626 | [Exchange Seats](https://leetcode.com/problems/exchange-seats/) (no note yet) | | | [05](../Interview_Prep/SQL/05_Window_Functions.md) |
| 1341 | [Movie Rating](https://leetcode.com/problems/movie-rating/) (no note yet) | | | [07](../Interview_Prep/SQL/07_Classic_Problems.md) |
| 1321 | [Restaurant Growth](https://leetcode.com/problems/restaurant-growth/) (no note yet) | | | [05](../Interview_Prep/SQL/05_Window_Functions.md) |
| 602 | [Friend Requests II: Who Has the Most Friends](https://leetcode.com/problems/friend-requests-ii-who-has-the-most-friends/) (no note yet) | | | [07](../Interview_Prep/SQL/07_Classic_Problems.md) |
| 585 | [Investments in 2016](https://leetcode.com/problems/investments-in-2016/) (no note yet) | | | [04](../Interview_Prep/SQL/04_Subqueries_and_EXISTS.md) |
| 185 | [Department Top Three Salaries](https://leetcode.com/problems/department-top-three-salaries/) (no note yet) | | | [05](../Interview_Prep/SQL/05_Window_Functions.md) |

### Advanced String Functions / Regex / Clause

| # | Problem | Difficulty | Status | Theory |
|---|---|---|---|---|
| 1667 | [Fix Names in a Table](https://leetcode.com/problems/fix-names-in-a-table/) (no note yet) | | | [10](../Interview_Prep/SQL/10_Functions_and_Dialects.md) |
| 1527 | [Patients With a Condition](https://leetcode.com/problems/patients-with-a-condition/) (no note yet) | | | [10](../Interview_Prep/SQL/10_Functions_and_Dialects.md) |
| 196 | [Delete Duplicate Emails](https://leetcode.com/problems/delete-duplicate-emails/) (no note yet) | | | [07](../Interview_Prep/SQL/07_Classic_Problems.md) |
| 176 | [Second Highest Salary](https://leetcode.com/problems/second-highest-salary/) (no note yet) | | | [04](../Interview_Prep/SQL/04_Subqueries_and_EXISTS.md) |
| 1484 | [Group Sold Products By The Date](https://leetcode.com/problems/group-sold-products-by-the-date/) (no note yet) | | | [10](../Interview_Prep/SQL/10_Functions_and_Dialects.md) |
| 1327 | [List the Products Ordered in a Period](https://leetcode.com/problems/list-the-products-ordered-in-a-period/) (no note yet) | | | [10](../Interview_Prep/SQL/10_Functions_and_Dialects.md) |
| 1517 | [Find Users With Valid E-Mails](https://leetcode.com/problems/find-users-with-valid-e-mails/) (no note yet) | | | [10](../Interview_Prep/SQL/10_Functions_and_Dialects.md) |

### Classic Problems (not in the study plan)

| # | Problem | Difficulty | Status | Theory |
|---|---|---|---|---|
| 175 | [Combine Two Tables](https://leetcode.com/problems/combine-two-tables/) (no note yet) | | | [02](../Interview_Prep/SQL/02_Joins.md) |
| 181 | [Employees Earning More Than Their Managers](https://leetcode.com/problems/employees-earning-more-than-their-managers/) (no note yet) | | | [02](../Interview_Prep/SQL/02_Joins.md) |
| 183 | [Customers Who Never Order](https://leetcode.com/problems/customers-who-never-order/) (no note yet) | | | [02](../Interview_Prep/SQL/02_Joins.md) |
| 182 | [Duplicate Emails](https://leetcode.com/problems/duplicate-emails/) (no note yet) | | | [07](../Interview_Prep/SQL/07_Classic_Problems.md) |
| 184 | [Department Highest Salary](https://leetcode.com/problems/department-highest-salary/) (no note yet) | | | [07](../Interview_Prep/SQL/07_Classic_Problems.md) |
| 177 | [Nth Highest Salary](https://leetcode.com/problems/nth-highest-salary/) (no note yet) | | | [05](../Interview_Prep/SQL/05_Window_Functions.md) |
| 178 | [Rank Scores](https://leetcode.com/problems/rank-scores/) (no note yet) | | | [05](../Interview_Prep/SQL/05_Window_Functions.md) |

<!-- /generated:sql-progress -->
