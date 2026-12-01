# Linux Basics for Developers

**Subject:** Software Engineering Practices · **Status:** Draft · **Asked by:** service

## One-Minute Answer

Most servers run Linux, so developers are expected to move around a shell. Everything is a **file** under one tree
rooted at `/`; you navigate with `pwd`, `ls -la`, `cd`, and manage files with `cp`, `mv`, `rm`, `mkdir`, `find`.
**Permissions** are read, write and execute for the owner, the group and others (`rwxr-xr--`, octal `754`), changed with
`chmod` and `chown`. Text tools combine through **pipes** (`|`) and **redirection** (`>`, `>>`, `2>`): `grep` searches,
`sort`/`uniq` count, `awk` and `cut` extract columns, `tail -f` follows logs. **Processes** are inspected with `ps`,
`top`/`htop` and stopped with `kill` (SIGTERM, then SIGKILL as a last resort). Networking checks use `curl`, `ss`/
`netstat`, `ping`, `dig`. `ssh` logs into remote machines, `systemctl` manages services, and environment variables plus
`PATH` decide which programs run.

## Core Idea

```text
/            root of the single file tree
├── bin, usr/bin    programs
├── etc             configuration files
├── home/asha       a user's home (~)
├── var/log         logs
├── tmp             temporary files
└── proc            the kernel's view of processes, as files

-rwxr-x---  1 asha devs  4096  app.sh
 |  |  |              owner: rwx (7)   group: r-x (5)   others: --- (0)   -> chmod 750 app.sh
```

## Details

### Permission arithmetic and a log pipeline, checked

```python
import collections
import stat


def octal(perm):
    """'rwxr-x---' -> '750'"""
    digits = []
    for i in range(0, 9, 3):
        r, w, x = perm[i:i + 3]
        digits.append(str((r == "r") * 4 + (w == "w") * 2 + (x == "x") * 1))
    return "".join(digits)


assert octal("rwxr-x---") == "750" and octal("rw-r--r--") == "644" and octal("rwx------") == "700"
assert stat.filemode(0o100755) == "-rwxr-xr-x"            # the same rule, from the standard library

log = """\
10.0.0.5 GET /api/orders 200
10.0.0.9 GET /api/orders 500
10.0.0.5 POST /api/pay 200
10.0.0.7 GET /api/orders 500
10.0.0.5 GET /health 200
"""
# Shell: grep ' 500$' access.log | awk '{print $1}' | sort | uniq -c | sort -rn
errors = [line.split()[0] for line in log.splitlines() if line.endswith(" 500")]
counts = collections.Counter(errors).most_common()
assert counts == [("10.0.0.9", 1), ("10.0.0.7", 1)]
# Shell: awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -1
assert collections.Counter(l.split()[0] for l in log.splitlines()).most_common(1) == [("10.0.0.5", 3)]
```

### Commands worth knowing

| Need | Command |
|---|---|
| Where am I, what is here | `pwd`, `ls -la`, `tree` |
| Find files | `find . -name "*.log" -mtime -1`, `locate` |
| Search inside files | `grep -rn "ERROR" /var/log/app`, `grep -i`, `grep -v` (invert) |
| Read files | `cat`, `less`, `head -n 50`, `tail -n 100`, `tail -f app.log` (follow) |
| Text processing | `wc -l`, `sort`, `uniq -c`, `cut -d, -f2`, `awk '{print $1}'`, `sed 's/old/new/g'` |
| Disk and memory | `df -h` (disk), `du -sh *` (folder sizes), `free -h` (memory) |
| Processes | `ps aux \| grep java`, `top`, `htop`, `kill PID`, `kill -9 PID`, `pkill`, `jobs`, `bg`, `fg`, `nohup` |
| Ports and network | `ss -tlnp` (listening ports), `curl -v http://localhost:8080/health`, `ping`, `dig`, `traceroute` |
| Permissions and ownership | `chmod 644 file`, `chmod +x script.sh`, `chown asha:devs file`, `sudo` |
| Archives | `tar -czf backup.tar.gz dir/`, `tar -xzf backup.tar.gz` |
| Remote | `ssh user@host`, `scp file user@host:/path`, `rsync -av` |
| Services | `systemctl status nginx`, `systemctl restart nginx`, `journalctl -u nginx -f` |
| Environment | `echo $PATH`, `export DB_URL=...`, `env`, `which java` |

### Redirection and pipes

* `cmd > out.txt` writes standard output to a file (overwrite); `>>` appends.
* `cmd 2> err.txt` redirects standard error; `cmd > all.txt 2>&1` sends both to one file.
* `cmd1 | cmd2` feeds cmd1's output into cmd2's input; each tool does one thing, and pipelines compose them.
* Exit codes: `0` means success; `cmd1 && cmd2` runs cmd2 only if cmd1 succeeded, `||` only if it failed.

### Permissions in a little more depth

* Read, write and execute mean different things for directories: read lists names, write creates and deletes entries,
  execute lets you enter (`cd`) and access files inside.
* Octal digits sum r=4, w=2, x=1: `755` is a typical program or directory, `644` a typical file, `600` a private key.
* `umask` sets default permissions for new files; `sudo` runs a command as root; avoid `chmod 777`.

## Interview Questions

### Q: What does `chmod 755` mean?

Each digit is the sum of read (4), write (2) and execute (1) for, in order, the owner, the group and everyone else. 7 =
read, write and execute for the owner; 5 = read and execute for the group; 5 = read and execute for others. It is the
usual mode for scripts and directories that others may run or enter but not modify.

*Follow-ups:* what should an SSH private key be (`600`: only the owner can read or write; SSH refuses looser keys).

### Q: How do you find which process is using port 8080 and stop it?

`ss -tlnp | grep 8080` (or `lsof -i :8080`) shows the listening process and its PID. Stop it gracefully with
`kill PID`, which sends SIGTERM so it can clean up; only if it ignores that, `kill -9 PID` (SIGKILL), which cannot be
caught. For a managed service, use `systemctl stop name` instead.

*Follow-ups:* SIGTERM vs SIGKILL (polite request that the process can handle vs immediate termination by the kernel).

### Q: How would you find the most frequent error in a large log file?

`grep "ERROR" app.log | cut -d' ' -f5- | sort | uniq -c | sort -rn | head`: keep error lines, cut the message part,
sort so duplicates are adjacent, count them, sort by count descending and show the top entries. For a live log,
`tail -f app.log | grep ERROR`.

*Follow-ups:* how to search compressed rotated logs (`zgrep`).

### Q: What are environment variables and PATH?

Key-value settings inherited by processes from their parent, used for configuration such as database URLs and feature
toggles without changing code. `PATH` is a colon-separated list of directories the shell searches, in order, for a
command name, which is why `which java` can point somewhere unexpected when several versions are installed.

*Follow-ups:* how do you make a variable persist (add the `export` to the shell profile, or set it in the service
definition or container environment).

## Gotchas

* `rm -rf` with a wrong or empty variable (`rm -rf $DIR/`) can delete far more than intended.
* `kill -9` skips cleanup: files half-written, locks not released, connections not closed.
* Windows line endings (`\r\n`) in shell scripts cause "bad interpreter" errors on Linux.
* `sudo` everything hides permission problems that will break in production.

## Where I Used It

Day to day: [ledger-engine](https://github.com/Surge77/ledger-engine)'s crash-recovery proof uses `kill -9` mid-load,
which SIGTERM-based shutdown would never test. My local and cloud automation runs on shell scripts and Git Bash.

## Related

* [Software Engineering index](README.md)
* Previous: [CI/CD, Docker and Deployment](05_CI_CD_and_Docker.md)
* [OS: Inter-Process Communication](../OS/11_IPC.md) for signals and pipes.
* [OS: File Systems and Disk Scheduling](../OS/10_File_Systems_and_Disk.md) for inodes and links.

## Sources

William Shotts, *The Linux Command Line* (2nd ed., free online): navigation, permissions, redirection, processes, text
processing. Linux man pages `chmod(1)`, `kill(1)`, `ss(8)`, `signal(7)`. GNU Coreutils manual.
