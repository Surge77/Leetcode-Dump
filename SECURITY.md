# Security Policy

## Supported versions

Only the `master` branch is maintained. There are no released versions.

## Scope

The repository contains study notes and local command-line tooling; nothing is deployed except the static site
on GitHub Pages. Two tools execute code you give them:

* `tools/review.py check` runs your solution file against a note's checks.
* `tools/judge/judge.py` runs your program against the mock tests.

Both run the code in a separate process with a time limit, but not in a sandbox. Only run solution files you
wrote or trust.

## Reporting a vulnerability

Report vulnerabilities privately through GitHub: open the repository's **Security** tab and choose
**Report a vulnerability**. Do not open a public issue for a security problem.

Please include the affected file or command, the steps to reproduce, and the impact. You can expect an
acknowledgement within seven days.
