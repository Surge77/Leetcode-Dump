# Processes

**Subject:** Operating Systems · **Status:** Draft · **Asked by:** service

## One-Minute Answer

A **program** is a file of instructions; a **process** is a program in execution, with its own address space (code,
data, heap, stack), open files, registers and program counter. The kernel tracks each process in a **process control
block (PCB)**. A process moves between states: **new → ready → running → waiting (blocked) → ready → ... →
terminated**. On Unix, `fork()` creates a child that is a copy of the parent (same code, copied memory, different
PID), and `exec()` replaces the calling process's program with a new one; a shell runs a command with fork then
exec. A **context switch** saves one process's CPU state into its PCB and loads another's; it is pure overhead.
A **zombie** has exited but its parent has not collected its exit status with `wait()`; an **orphan** is still
running after its parent died and is adopted by `init`.

## Core Idea

```mermaid
stateDiagram-v2
    [*] --> New
    New --> Ready : admitted
    Ready --> Running : scheduler dispatch
    Running --> Ready : timer interrupt (preempted)
    Running --> Waiting : I/O or event wait
    Waiting --> Ready : I/O or event done
    Running --> Terminated : exit
    Terminated --> [*]
```

Only one process per core is **running** at a time; many can be **ready** (waiting for a CPU) or **waiting**
(blocked on I/O, a lock or a timer).

## Details

### Memory layout of a process

```text
high addresses  +------------------+
                |      stack       |  local variables, return addresses (grows down)
                |        |         |
                |        v         |
                |                  |
                |        ^         |
                |        |         |
                |       heap       |  malloc/new (grows up)
                +------------------+
                |   data / bss     |  global and static variables
                +------------------+
low addresses   |       text       |  machine code (read-only)
                +------------------+
```

### The process control block

The kernel's record for one process: PID and parent PID, state, saved registers and program counter, scheduling
information (priority, queue pointers, CPU time used), memory-management information (page table base), open file
table, signal handlers, accounting (owner, limits). On Linux it is `struct task_struct`.

### Creating processes: `fork` and `exec`

```text
pid = fork()
if pid == 0:            # child: same program, copied memory, new PID
    exec("/bin/ls")     # replace this process's program; does not return on success
else:                   # parent: pid is the child's PID
    wait(pid)           # collect the exit status, so the child does not stay a zombie
```

* `fork` returns twice: 0 in the child, the child's PID in the parent (or -1 on failure).
* Memory is not copied eagerly: **copy-on-write** shares pages read-only and copies a page only when one side
  writes to it, which makes fork-then-exec cheap.
* Windows has no `fork`; `CreateProcess` creates a process running a given program in one call.
* `exit` releases most resources but keeps the PCB with the exit status until the parent calls `wait`.

### Zombies and orphans

* **Zombie:** the child exited, the parent has not called `wait()`, so its PCB entry (PID and exit status) lingers.
  It uses no CPU or memory beyond that entry, but enough zombies exhaust PIDs. Fix the parent (call `wait`, or
  handle `SIGCHLD`).
* **Orphan:** the parent exited first. The child is re-parented to `init` (PID 1), which waits on it, so orphans do
  not become permanent zombies.

### Process vs thread, and context switches

* **Process:** a program in execution with its **own** address space; switching between processes is relatively expensive.
* **Thread:** a unit of execution **inside** a process; threads share the process's memory (heap, globals) but each has its own stack and registers — cheaper to create and switch, but shared data needs synchronisation.
* **Context switch:** saving one task's registers/state and loading another's — pure overhead.

A process switch also changes the address space (the page table base register), which invalidates TLB entries
unless the CPU tags them by address space, and leaves the caches cold; a thread switch within one process skips
that, which is why it is cheaper. Switches happen on a timer interrupt (preemption), a blocking system call, or a
higher-priority task becoming ready.

### Process types worth naming

* **CPU-bound** (long CPU bursts: video encoding) vs **I/O-bound** (short bursts between waits: a web server).
* **Foreground** vs **daemon** (background service with no terminal: `sshd`).
* **Schedulers:** the short-term scheduler picks the next ready process (milliseconds); the long-term scheduler
  (batch systems) decides which jobs enter memory; the medium-term scheduler swaps processes out and in.

## Interview Questions

### Q: Process vs program?

A program is passive: an executable file on disk. A process is active: that program loaded into memory and running,
with its own state (registers, program counter, stack, heap, open files). One program can run as many processes at
once, each with separate memory, such as several terminal windows.

*Follow-ups:* what is a PID (the kernel's numeric id for the process, unique while it exists).

### Q: What is in a process control block?

Everything the kernel needs to stop and later resume a process and to manage its resources: PID and parent, state,
saved registers and program counter, scheduling data (priority, CPU time), memory-management data (page table
pointer), the open-file table, signal handling, owner and limits.

*Follow-ups:* where is the PCB stored (in kernel memory, never accessible to the process itself).

### Q: Process states and the transitions between them.

New (being created), ready (can run, waiting for a CPU), running (executing on a CPU), waiting or blocked (needs an
event such as I/O completion), terminated. Ready to running is a dispatch by the scheduler; running to ready is a
preemption; running to waiting is a blocking call; waiting to ready is the event completing.

*Follow-ups:* can a process go from waiting straight to running (no, it must go back to ready and be scheduled).

### Q: What do fork() and exec() do? What is a zombie and an orphan process?

`fork()` creates a child process that is a copy of the caller and returns 0 to the child and the child's PID to the
parent; with copy-on-write, memory is shared until written. `exec()` replaces the current process image with a new
program, keeping the PID and open files. A zombie is a terminated child whose parent has not yet read its exit
status with `wait()`; an orphan is a running child whose parent has exited, adopted by `init`.

*Follow-ups:* how many processes does `fork(); fork(); fork();` create (8 in total, including the original: each
call doubles them).

### Q: What does a context switch save, and why is it pure overhead?

It saves the running task's registers, program counter, stack pointer and other CPU state into its PCB (or thread
control block), and loads the next task's; for a process switch it also switches the address space. No user work
happens during it, and afterwards caches and the TLB are cold, so frequent switches (a tiny round-robin quantum,
too many threads) waste CPU.

*Follow-ups:* typical cost (microseconds directly, more through cache effects).

## Gotchas

* `fork` duplicates only the calling thread in a multithreaded program, which is why forking a threaded process is
  risky.
* A zombie cannot be killed with `kill -9`; it is already dead. Kill or fix its parent.
* Copy-on-write means `fork` does not double memory use immediately.

## Where I Used It

Not used in a project yet as a standalone exercise. strata's fault-injection tests kill the database process with
`kill -9` to check that recovery works, which is a process ending without running any cleanup code.

## Related

* [Operating Systems index](README.md)
* Previous: [Kernel, System Calls and OS Structure](01_Kernel_and_System_Calls.md)
* Next: [Threads](03_Threads.md)
* [CPU Scheduling](04_CPU_Scheduling.md) decides which ready process runs next.

## Sources

Silberschatz, Galvin and Gagne, *Operating System Concepts* (10th ed.), ch. 3 (processes: process concept, PCB,
scheduling, operations on processes, zombies and orphans). Arpaci-Dusseau, *Operating Systems: Three Easy Pieces*,
ch. 4 (the process abstraction) and ch. 5 (process API: `fork`, `exec`, `wait`).
