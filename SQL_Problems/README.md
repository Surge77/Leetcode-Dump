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

**57 of 57 written; 0 marked Solved.**

### Select

| # | Problem | Difficulty | Status | Theory |
|---|---|---|---|---|
| 1757 | [Recyclable and Low Fat Products](1757.Recyclable_and_Low_Fat_Products.md) | Easy | Needs review | [09](../Interview_Prep/SQL/09_Basics_Filters_and_Set_Operators.md) |
| 584 | [Find Customer Referee](584.Find_Customer_Referee.md) | Easy | Needs review | [09](../Interview_Prep/SQL/09_Basics_Filters_and_Set_Operators.md) |
| 595 | [Big Countries](595.Big_Countries.md) | Easy | Needs review | [09](../Interview_Prep/SQL/09_Basics_Filters_and_Set_Operators.md) |
| 1148 | [Article Views I](1148.Article_Views_I.md) | Easy | Needs review | [09](../Interview_Prep/SQL/09_Basics_Filters_and_Set_Operators.md) |
| 1683 | [Invalid Tweets](1683.Invalid_Tweets.md) | Easy | Needs review | [09](../Interview_Prep/SQL/09_Basics_Filters_and_Set_Operators.md) |

### Basic Joins

| # | Problem | Difficulty | Status | Theory |
|---|---|---|---|---|
| 1378 | [Replace Employee ID With The Unique Identifier](1378.Replace_Employee_ID_With_The_Unique_Identifier.md) | Easy | Needs review | [02](../Interview_Prep/SQL/02_Joins.md) |
| 1068 | [Product Sales Analysis I](1068.Product_Sales_Analysis_I.md) | Easy | Needs review | [02](../Interview_Prep/SQL/02_Joins.md) |
| 1581 | [Customer Who Visited but Did Not Make Any Transactions](1581.Customer_Who_Visited_but_Did_Not_Make_Any_Transactions.md) | Easy | Needs review | [02](../Interview_Prep/SQL/02_Joins.md) |
| 197 | [Rising Temperature](197.Rising_Temperature.md) | Easy | Needs review | [02](../Interview_Prep/SQL/02_Joins.md) |
| 1661 | [Average Time of Process per Machine](1661.Average_Time_of_Process_per_Machine.md) | Easy | Needs review | [02](../Interview_Prep/SQL/02_Joins.md) |
| 577 | [Employee Bonus](577.Employee_Bonus.md) | Easy | Needs review | [02](../Interview_Prep/SQL/02_Joins.md) |
| 1280 | [Students and Examinations](1280.Students_and_Examinations.md) | Easy | Needs review | [02](../Interview_Prep/SQL/02_Joins.md) |
| 570 | [Managers with at Least 5 Direct Reports](570.Managers_with_at_Least_5_Direct_Reports.md) | Medium | Needs review | [02](../Interview_Prep/SQL/02_Joins.md) |
| 1934 | [Confirmation Rate](1934.Confirmation_Rate.md) | Medium | Needs review | [03](../Interview_Prep/SQL/03_Aggregation.md) |

### Basic Aggregate Functions

| # | Problem | Difficulty | Status | Theory |
|---|---|---|---|---|
| 620 | [Not Boring Movies](620.Not_Boring_Movies.md) | Easy | Needs review | [09](../Interview_Prep/SQL/09_Basics_Filters_and_Set_Operators.md) |
| 1251 | [Average Selling Price](1251.Average_Selling_Price.md) | Easy | Needs review | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 1075 | [Project Employees I](1075.Project_Employees_I.md) | Easy | Needs review | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 1633 | [Percentage of Users Attended a Contest](1633.Percentage_of_Users_Attended_a_Contest.md) | Easy | Needs review | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 1211 | [Queries Quality and Percentage](1211.Queries_Quality_and_Percentage.md) | Easy | Needs review | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 1193 | [Monthly Transactions I](1193.Monthly_Transactions_I.md) | Medium | Needs review | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 1174 | [Immediate Food Delivery II](1174.Immediate_Food_Delivery_II.md) | Medium | Needs review | [04](../Interview_Prep/SQL/04_Subqueries_and_EXISTS.md) |
| 550 | [Game Play Analysis IV](550.Game_Play_Analysis_IV.md) | Medium | Needs review | [04](../Interview_Prep/SQL/04_Subqueries_and_EXISTS.md) |

### Sorting and Grouping

| # | Problem | Difficulty | Status | Theory |
|---|---|---|---|---|
| 2356 | [Number of Unique Subjects Taught by Each Teacher](2356.Number_of_Unique_Subjects_Taught_by_Each_Teacher.md) | Easy | Needs review | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 1141 | [User Activity for the Past 30 Days I](1141.User_Activity_for_the_Past_30_Days_I.md) | Easy | Needs review | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 1070 | [Product Sales Analysis III](1070.Product_Sales_Analysis_III.md) | Medium | Needs review | [04](../Interview_Prep/SQL/04_Subqueries_and_EXISTS.md) |
| 596 | [Classes With at Least 5 Students](596.Classes_With_at_Least_5_Students.md) | Easy | Needs review | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 1729 | [Find Followers Count](1729.Find_Followers_Count.md) | Easy | Needs review | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 619 | [Biggest Single Number](619.Biggest_Single_Number.md) | Easy | Needs review | [03](../Interview_Prep/SQL/03_Aggregation.md) |
| 1045 | [Customers Who Bought All Products](1045.Customers_Who_Bought_All_Products.md) | Medium | Needs review | [03](../Interview_Prep/SQL/03_Aggregation.md) |

### Advanced Select and Joins

| # | Problem | Difficulty | Status | Theory |
|---|---|---|---|---|
| 1731 | [The Number of Employees Which Report to Each Employee](1731.The_Number_of_Employees_Which_Report_to_Each_Employee.md) | Easy | Needs review | [02](../Interview_Prep/SQL/02_Joins.md) |
| 1789 | [Primary Department for Each Employee](1789.Primary_Department_for_Each_Employee.md) | Easy | Needs review | [02](../Interview_Prep/SQL/02_Joins.md) |
| 610 | [Triangle Judgement](610.Triangle_Judgement.md) | Easy | Needs review | [09](../Interview_Prep/SQL/09_Basics_Filters_and_Set_Operators.md) |
| 180 | [Consecutive Numbers](180.Consecutive_Numbers.md) | Medium | Needs review | [05](../Interview_Prep/SQL/05_Window_Functions.md) |
| 1164 | [Product Price at a Given Date](1164.Product_Price_at_a_Given_Date.md) | Medium | Needs review | [04](../Interview_Prep/SQL/04_Subqueries_and_EXISTS.md) |
| 1204 | [Last Person to Fit in the Bus](1204.Last_Person_to_Fit_in_the_Bus.md) | Medium | Needs review | [05](../Interview_Prep/SQL/05_Window_Functions.md) |
| 1907 | [Count Salary Categories](1907.Count_Salary_Categories.md) | Medium | Needs review | [03](../Interview_Prep/SQL/03_Aggregation.md) |

### Subqueries

| # | Problem | Difficulty | Status | Theory |
|---|---|---|---|---|
| 1978 | [Employees Whose Manager Left the Company](1978.Employees_Whose_Manager_Left_the_Company.md) | Easy | Needs review | [04](../Interview_Prep/SQL/04_Subqueries_and_EXISTS.md) |
| 626 | [Exchange Seats](626.Exchange_Seats.md) | Medium | Needs review | [05](../Interview_Prep/SQL/05_Window_Functions.md) |
| 1341 | [Movie Rating](1341.Movie_Rating.md) | Medium | Needs review | [07](../Interview_Prep/SQL/07_Classic_Problems.md) |
| 1321 | [Restaurant Growth](1321.Restaurant_Growth.md) | Medium | Needs review | [05](../Interview_Prep/SQL/05_Window_Functions.md) |
| 602 | [Friend Requests II: Who Has the Most Friends](602.Friend_Requests_II_Who_Has_the_Most_Friends.md) | Medium | Needs review | [07](../Interview_Prep/SQL/07_Classic_Problems.md) |
| 585 | [Investments in 2016](585.Investments_in_2016.md) | Medium | Needs review | [04](../Interview_Prep/SQL/04_Subqueries_and_EXISTS.md) |
| 185 | [Department Top Three Salaries](185.Department_Top_Three_Salaries.md) | Hard | Needs review | [05](../Interview_Prep/SQL/05_Window_Functions.md) |

### Advanced String Functions / Regex / Clause

| # | Problem | Difficulty | Status | Theory |
|---|---|---|---|---|
| 1667 | [Fix Names in a Table](1667.Fix_Names_in_a_Table.md) | Easy | Needs review | [10](../Interview_Prep/SQL/10_Functions_and_Dialects.md) |
| 1527 | [Patients With a Condition](1527.Patients_With_a_Condition.md) | Easy | Needs review | [10](../Interview_Prep/SQL/10_Functions_and_Dialects.md) |
| 196 | [Delete Duplicate Emails](196.Delete_Duplicate_Emails.md) | Easy | Needs review | [07](../Interview_Prep/SQL/07_Classic_Problems.md) |
| 176 | [Second Highest Salary](176.Second_Highest_Salary.md) | Medium | Needs review | [04](../Interview_Prep/SQL/04_Subqueries_and_EXISTS.md) |
| 1484 | [Group Sold Products By The Date](1484.Group_Sold_Products_By_The_Date.md) | Easy | Needs review | [10](../Interview_Prep/SQL/10_Functions_and_Dialects.md) |
| 1327 | [List the Products Ordered in a Period](1327.List_the_Products_Ordered_in_a_Period.md) | Easy | Needs review | [10](../Interview_Prep/SQL/10_Functions_and_Dialects.md) |
| 1517 | [Find Users With Valid E-Mails](1517.Find_Users_With_Valid_E_Mails.md) | Easy | Needs review | [10](../Interview_Prep/SQL/10_Functions_and_Dialects.md) |

### Classic Problems (not in the study plan)

| # | Problem | Difficulty | Status | Theory |
|---|---|---|---|---|
| 175 | [Combine Two Tables](175.Combine_Two_Tables.md) | Easy | Needs review | [02](../Interview_Prep/SQL/02_Joins.md) |
| 181 | [Employees Earning More Than Their Managers](181.Employees_Earning_More_Than_Their_Managers.md) | Easy | Needs review | [02](../Interview_Prep/SQL/02_Joins.md) |
| 183 | [Customers Who Never Order](183.Customers_Who_Never_Order.md) | Easy | Needs review | [02](../Interview_Prep/SQL/02_Joins.md) |
| 182 | [Duplicate Emails](182.Duplicate_Emails.md) | Easy | Needs review | [07](../Interview_Prep/SQL/07_Classic_Problems.md) |
| 184 | [Department Highest Salary](184.Department_Highest_Salary.md) | Medium | Needs review | [07](../Interview_Prep/SQL/07_Classic_Problems.md) |
| 177 | [Nth Highest Salary](177.Nth_Highest_Salary.md) | Medium | Needs review | [05](../Interview_Prep/SQL/05_Window_Functions.md) |
| 178 | [Rank Scores](178.Rank_Scores.md) | Medium | Needs review | [05](../Interview_Prep/SQL/05_Window_Functions.md) |

<!-- /generated:sql-progress -->
