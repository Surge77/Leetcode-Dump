# Git and Code Review

**Subject:** Software Engineering Practices · **Status:** Draft · **Asked by:** both

## One-Minute Answer

Git is a distributed version control system: every clone has the full history, stored as **commits** (snapshots with
a message, an author and parent links) forming a graph; a **branch** is just a movable pointer to a commit and `HEAD`
points at the current one. Work moves through three areas: the **working tree**, the **staging area** (`git add`) and
the **repository** (`git commit`), and is shared through remotes with `fetch`, `pull` and `push`. Integrating branches
is done with **merge** (keeps history as it happened, with a merge commit) or **rebase** (replays your commits on top of
the target for a linear history, rewriting them, so never rebase commits others already pulled). Teams work on short-
lived **feature branches** and merge through **pull requests** with **code review** and CI checks, which catch bugs,
spread knowledge and keep the codebase consistent.

## Core Idea

```text
merge (--no-ff)                         rebase, then fast-forward
      A---B---C---M  main (M has two parents)       A---B---C---D'---E'  main
           \     /                                         (D, E replayed as new commits)
            D---E  feature
```

## Details

### Merge vs rebase on a real repository, checked

```python
import os
import shutil
import subprocess
import tempfile

if shutil.which("git"):
    def git(*args, cwd):
        env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",   # ignore signing etc.
               "GIT_AUTHOR_NAME": "dev", "GIT_AUTHOR_EMAIL": "dev@example.com",
               "GIT_COMMITTER_NAME": "dev", "GIT_COMMITTER_EMAIL": "dev@example.com"}
        return subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True, text=True, check=True).stdout

    def commit(repo, name):
        with open(os.path.join(repo, name), "w") as f:
            f.write(name)
        git("add", name, cwd=repo)
        git("commit", "-q", "-m", f"add {name}", cwd=repo)

    def setup(repo):
        git("init", "-q", "-b", "main", cwd=repo)
        commit(repo, "a.txt")
        git("checkout", "-q", "-b", "feature", cwd=repo)
        commit(repo, "d.txt")                                   # work on the feature branch
        git("checkout", "-q", "main", cwd=repo)
        commit(repo, "c.txt")                                   # meanwhile main moved on

    with tempfile.TemporaryDirectory() as merged, tempfile.TemporaryDirectory() as rebased:
        setup(merged)
        git("merge", "-q", "--no-ff", "-m", "merge feature", "feature", cwd=merged)
        parents = git("log", "-1", "--format=%P", cwd=merged).split()
        assert len(parents) == 2                                # a merge commit joins two histories

        setup(rebased)
        git("checkout", "-q", "feature", cwd=rebased)
        git("rebase", "-q", "main", cwd=rebased)                # replay d.txt's commit on top of main
        git("checkout", "-q", "main", cwd=rebased)
        git("merge", "-q", "--ff-only", "feature", cwd=rebased)
        merges = git("log", "--merges", "--format=%H", cwd=rebased).split()
        subjects = git("log", "--format=%s", cwd=rebased).split("\n")[:3]
        assert merges == [] and subjects == ["add d.txt", "add c.txt", "add a.txt"]   # linear history
```

### Commands that come up

| Task | Command |
|---|---|
| See what changed | `git status`, `git diff` (unstaged), `git diff --staged` |
| Stage and commit | `git add -p` (pick hunks), `git commit -m "feat(api): add refunds"` |
| Branches | `git switch -c feature/refunds`, `git branch -d`, `git log --oneline --graph` |
| Sync | `git fetch` (download), `git pull` (fetch + merge or rebase), `git push -u origin feature/refunds` |
| Undo safely | `git restore file` (discard edits), `git restore --staged file` (unstage), `git revert <sha>` (new commit that undoes one) |
| Rewrite local history | `git commit --amend`, `git reset --soft HEAD~1` (undo commit, keep changes), `git rebase` |
| Park work | `git stash`, `git stash pop` |
| Find a regression | `git bisect start`, `good`, `bad` (binary search over commits) |
| Recover "lost" commits | `git reflog` |

`git reset --hard` and force-pushing a shared branch destroy work; prefer `revert` on anything others have.

### Branching strategies

* **GitHub flow / trunk-based:** short-lived feature branches off `main`, merged by pull request after review and CI;
  `main` is always deployable; features hidden behind flags if unfinished.
* **Git flow:** long-lived `develop` and `main`, plus feature, release and hotfix branches; heavier, suits versioned
  releases.
* Keep branches small and short-lived: big, long-running branches produce painful merge conflicts.

### Merge conflicts

When both branches change the same lines, Git stops and marks the file with `<<<<<<<`, `=======` and `>>>>>>>`. Read
both sides, write the correct combined version, remove the markers, run the tests, `git add` the file and continue
the merge or rebase. Frequent small merges from `main` keep conflicts small.

### Code review

* **Why:** catch bugs and security issues, share knowledge, keep design and style consistent, and give a second
  opinion on maintainability.
* **As an author:** small, focused pull requests with a clear description (what, why, how tested), self-review first,
  CI green, screenshots for UI changes.
* **As a reviewer:** check correctness, edge cases, tests, security, naming and readability; explain *why*; separate
  blocking issues from nits; be kind and specific.
* **Automate the trivial:** formatters, linters, type checkers and tests in CI, so humans review logic.

## Interview Questions

### Q: Merge vs rebase?

Merge combines two branches by creating a merge commit with both as parents, preserving the true history but adding
merge commits. Rebase moves your branch's commits onto the tip of another branch by replaying them as new commits,
producing a linear history that is easier to read, but it rewrites history. Rebase your own local or feature branch to
update it; never rebase commits that others have based work on.

*Follow-ups:* what is a fast-forward merge (when the target has no new commits, Git just moves the branch pointer
forward; no merge commit).

### Q: git fetch vs git pull?

`fetch` downloads new commits and updates remote-tracking branches (`origin/main`) without touching your work.
`pull` is `fetch` followed by integrating the remote branch into the current one, with a merge by default or a rebase if
configured (`pull --rebase`). Fetching first lets you inspect what changed before integrating.

*Follow-ups:* what does `git pull` do when you have local commits and the remote moved (since Git 2.34 it stops and asks you to choose
when the branches have diverged and no strategy is configured: `git pull --no-rebase` merges, `git pull --rebase`
rebases, or set `pull.rebase` once; fast-forward-only pulls just move the branch).

### Q: How do you undo a commit?

If it is only local and you want to rewrite: `git commit --amend` to fix the last commit, or `git reset --soft HEAD~1` to
uncommit and keep the changes staged (`--hard` discards them). If it has been pushed and shared: `git revert <sha>`,
which adds a new commit undoing it without rewriting history. `git reflog` can recover commits after a bad reset.

*Follow-ups:* what does `git reset --hard` risk (losing uncommitted work permanently).

### Q: What do you look for in a code review?

Correctness (does it do what the ticket says, including edge cases and error handling), tests that cover the change,
security (input validation, secrets, permissions), clear design and naming, no unnecessary complexity, performance on
hot paths, and consistency with the codebase. Feedback should be specific, explain the reason, and mark blocking issues
versus suggestions.

*Follow-ups:* how big should a pull request be (small enough to review carefully in under an hour; a few hundred lines).

## Gotchas

* Force-pushing (`--force`) a shared branch overwrites teammates' commits; use `--force-with-lease` on your own branch.
* Committing secrets: rotate the secret; deleting it in a later commit leaves it in history.
* `.gitignore` does not untrack files that are already committed.
* Huge binary files bloat the repository forever; use Git LFS or external storage.

## Where I Used It

Every project of mine, including this repository, runs the pull-request workflow:
* `feature/` and `fix/` branches off `main`;
* conventional commit messages with a scope;
* CI checks and review before merging;
* `--no-ff` merges when the branch commits are meaningful.

## Related

* [Software Engineering index](README.md)
* Previous: [Software Testing](03_Testing.md)
* Next: [CI/CD, Docker and Deployment](05_CI_CD_and_Docker.md)

## Sources

Scott Chacon and Ben Straub, *Pro Git* (2nd ed.), ch. 2 (basics), ch. 3 (branching: merging and rebasing, "the perils of
rebasing") and ch. 7 (reset, reflog, bisect). Google Engineering Practices, "How to do a code review". Conventional
Commits specification 1.0.
