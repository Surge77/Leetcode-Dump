# Interview Preparation Beyond Coding

Reference pages for the rounds of a software engineering interview loop other than algorithm problems.

| Round | What it tests | Page |
|---|---|---|
| Coding | One or two problems solved live while explaining | The notes ([INDEX.md](../INDEX.md)) and the [mock interview protocol](Mock_Interview.md) |
| Complexity | How fast is it, and can it be faster? Big-O, the master method, n log n for sorting, NP-hard | [Complexity.md](Complexity.md) |
| Machine coding / low-level design | Working, extensible code in 60 to 120 minutes | [LLD](LLD/README.md) (patterns and ten machine-coding problems), with OOP and SOLID in [OOP](OOP/README.md) |
| System design | Building blocks, trade-offs and capacity estimates | [System Design](System_Design/README.md) |
| CS fundamentals | Databases, operating systems, networks | [DBMS](DBMS/README.md), [Operating Systems](OS/README.md), [Computer Networks](Computer_Networks/README.md) |
| SQL | Writing queries on the spot | [SQL](SQL/README.md) (every query is verified on SQLite) |
| Language | Core Java in depth; why Python or Java code is fast or slow | [Core Java](Java/README.md), [Language_Internals.md](Language_Internals.md) |
| Full-stack / frontend | JavaScript, browsers, React, Next.js, auth | [Web](Web/README.md) |
| AI / LLM engineering | Prompting, tool use, RAG, agents, evaluation | [GenAI](GenAI/README.md) |
| Engineering practices | SDLC, Agile, testing, Git, CI/CD, Linux | [Software Engineering](Software_Engineering/README.md) |
| Projects | A deep dive into work you built | [Projects.md](Projects.md) |
| Behavioral | Ownership, failure, conflict and judgment | [Behavioral.md](Behavioral.md) |
| HR | Motivation, fit, logistics (relocation, bond, shifts) | [HR_Round.md](HR_Round.md) |

## CS Fundamentals

Each subject is a folder with one note per topic, all in the same layout ([the concept
template](../LeetcodeTemplates/ConceptTemplate.md)): a one-minute answer to say aloud, the core idea, details with
worked examples, interview questions with follow-ups, gotchas, where the author used it, related notes and sources.
A note's **Status** is `Stub` (outline, plus any material migrated from the old single pages), `Draft` (written in
full, not yet reviewed) or `Reviewed` (checked and rewritten in the author's own words). Each subject's README
lists its notes with their status.

Reading order, by how often fresher interviews ask each subject:

1. [DBMS](DBMS/README.md): ER model, keys, normalization, transactions, isolation, indexing, recovery.
2. [SQL](SQL/README.md): joins, aggregation, subqueries, window functions, CTEs, DDL.
3. [OOP](OOP/README.md): the four pillars, relationships, SOLID, Java specifics.
4. [Operating Systems](OS/README.md): processes, threads, scheduling, synchronization, deadlocks, memory.
5. [Computer Networks](Computer_Networks/README.md): layers, IP and subnetting, TCP/UDP, DNS, HTTP, TLS.
6. [System Design](System_Design/README.md): building blocks, consistency, queues, reliability, microservices, case studies.

Then, by the role you are interviewing for:

7. [Core Java](Java/README.md): JVM and memory, collections and HashMap internals, concurrency, streams, modern Java.
8. [LLD](LLD/README.md): design patterns and ten machine-coding problems with runnable Java solutions.
9. [Software Engineering](Software_Engineering/README.md): SDLC, Agile and Scrum, testing, Git, CI/CD and Docker, Linux.
10. [Web](Web/README.md): event loop, closures, promises, rendering performance, React, Next.js, auth, browser security.
11. [GenAI](GenAI/README.md): how LLMs work, tokens and sampling, prompting, tool use, RAG, agents, evaluation, safety.

## Infosys SP / DSE technical interview

Candidates shortlisted from the online test ([Infosys_SP_DSE](../Infosys_SP_DSE/README.md)) have a technical
interview followed by an HR round. Public candidate reports from 2025 and 2026 describe the technical round as:

* Two easy-to-medium algorithm problems solved live on a shared screen. Practice explaining them aloud with the
  [mock interview protocol](Mock_Interview.md).
* OOP concepts with code: [OOP](OOP/README.md).
* Database theory and SQL queries: [SQL](SQL/README.md) and [DBMS](DBMS/README.md).
* Operating system basics, occasionally: [Operating Systems](OS/README.md).
* Questions about your resume and projects, plus scenario questions: [Projects.md](Projects.md).

These descriptions come from unofficial guides and candidate reports, and the mix varies by interviewer and
hiring drive. Infosys's most frequently reported LeetCode problems, including SQL problems, are listed in
[COMPANIES.md](../COMPANIES.md#infosys).

## Support and operations roles

Application-support, service-desk and operations interviews (typically an HR round plus a technical or manager
round) test basic SQL and how you handle a customer's problem more than algorithms. Read the [SQL](SQL/README.md)
pages in the support reading order listed there, from [SQL Basics](SQL/09_Basics_Filters_and_Set_Operators.md) to
[Support and Troubleshooting Queries](SQL/11_Support_Troubleshooting.md) and
[Changing Data Safely](SQL/12_Safe_Changes_and_Errors.md), then the DBMS basics (keys, normalization, transactions)
and [HR_Round.md](HR_Round.md). LeetCode's Top SQL 50 has its own notes in
[SQL_Problems](../SQL_Problems/README.md), solved in five dialects and linked back to those pages.

## Live-coding habits

* Restate the problem and confirm the input and output format before writing code.
* State the brute force and its complexity first, then optimize.
* Walk through a small example and one edge case (empty input, a single element, duplicates) before calling the
  solution done.
* Use clear variable names. The interviewer reads the code as you type it.
