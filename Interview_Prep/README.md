# Interview Preparation Beyond Coding

Reference pages for the rounds of a software engineering interview loop other than algorithm problems. Each page
gives the short answer first, then the follow-up questions an interviewer is likely to ask.

| Round | What it tests | Page |
|---|---|---|
| Coding | One or two problems solved live while explaining | The notes ([INDEX.md](../INDEX.md)) and the [mock interview protocol](Mock_Interview.md) |
| Machine coding / low-level design | Working, extensible code in 60 to 120 minutes | [Low_Level_Design.md](Low_Level_Design.md), with OOP and SOLID in [OOP.md](OOP.md) |
| System design | Building blocks, trade-offs and capacity estimates | [System_Design.md](System_Design.md) |
| CS fundamentals | Databases, operating systems, networks | [DBMS_and_OS.md](DBMS_and_OS.md), [Computer_Networks.md](Computer_Networks.md) |
| SQL | Writing queries on the spot | [SQL.md](SQL.md) (every query is verified on SQLite) |
| Language | Why Python or Java code is fast or slow | [Language_Internals.md](Language_Internals.md) |
| Projects | A deep dive into work you built | [Projects.md](Projects.md) |
| Behavioral | Ownership, failure, conflict and judgement | [Behavioral.md](Behavioral.md) |

## Infosys SP / DSE technical interview

Candidates shortlisted from the online test ([Infosys_SP_DSE](../Infosys_SP_DSE/README.md)) have a technical
interview followed by an HR round. Public candidate reports from 2025 and 2026 describe the technical round as:

* Two easy-to-medium algorithm problems solved live on a shared screen. Practise them aloud from the notes still
  marked `Needs review`, using the [mock interview protocol](Mock_Interview.md).
* OOP concepts with code: [OOP.md](OOP.md).
* Database theory and SQL queries: [SQL.md](SQL.md) and [DBMS_and_OS.md](DBMS_and_OS.md).
* Operating system basics, occasionally: [DBMS_and_OS.md](DBMS_and_OS.md#operating-systems).
* Questions about your resume and projects, plus scenario questions: [Projects.md](Projects.md).

These descriptions come from unofficial guides and candidate reports, and the mix varies by interviewer and
hiring drive. Infosys's most frequently reported LeetCode problems, including SQL problems, are listed in
[COMPANIES.md](../COMPANIES.md#infosys).

## Live-coding habits

* Restate the problem and confirm the input and output format before writing code.
* State the brute force and its complexity first, then optimise.
* Walk through a small example and one edge case (empty input, a single element, duplicates) before calling the
  solution done.
* Use clear variable names. The interviewer reads the code as you type it.
