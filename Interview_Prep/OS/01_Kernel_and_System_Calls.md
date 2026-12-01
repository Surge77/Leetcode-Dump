# Kernel, System Calls and OS Structure

**Subject:** Operating Systems · **Status:** Draft · **Asked by:** service

## One-Minute Answer

An operating system manages the hardware and gives programs a safe, convenient abstraction of it: processes
instead of a raw CPU, virtual memory instead of physical RAM, files instead of disk blocks. Its core, the
**kernel**, runs in a privileged CPU mode (**kernel mode**) where it may execute any instruction and touch any
memory; applications run in **user mode** and cannot. To do anything privileged (read a file, open a socket,
create a process) a program makes a **system call**: a special trap instruction switches the CPU into kernel mode
at a fixed entry point, the kernel does the work and checks permissions, then returns to user mode. Kernel designs
range from **monolithic** (everything in kernel space: Linux) to **microkernels** (minimal kernel, services as user
processes: MINIX, QNX), with **hybrids** in between (Windows NT, macOS XNU).

## Core Idea

```mermaid
sequenceDiagram
    participant App as Application (user mode)
    participant Lib as C library (read())
    participant K as Kernel (kernel mode)
    participant D as Disk driver
    App->>Lib: read(fd, buf, n)
    Lib->>K: syscall instruction, number = SYS_read
    K->>K: check fd and permissions
    K->>D: request blocks (if not cached)
    D-->>K: interrupt: data ready
    K-->>Lib: return bytes read (switch back to user mode)
    Lib-->>App: n
```

The mode bit in the CPU is what makes protection real: a user-mode program that tries a privileged instruction
traps into the kernel instead of executing it.

## Details

### What an OS does

* **Process management:** create, schedule and terminate processes and threads.
* **Memory management:** give each process its own virtual address space and map it to physical memory.
* **File systems and storage:** files, directories, permissions, caching, scheduling disk I/O.
* **Device management:** drivers, interrupts, buffering.
* **Protection and security:** user accounts, permissions, isolation between processes.
* **Networking:** the TCP/IP stack and sockets.

### System calls

* Categories: process control (`fork`, `exec`, `exit`, `wait`), file management (`open`, `read`, `write`, `close`),
  device management (`ioctl`), information (`getpid`, `time`), communication (`pipe`, `socket`, `mmap`).
* Programs rarely call them directly; they call library wrappers (`printf` → `write`), which put the system call
  number and arguments in registers and execute the trap instruction (`syscall` on x86-64).
* A system call costs far more than a function call (mode switch, saving registers, kernel checks), which is why
  libraries buffer output and why `readv`, `io_uring` and batching exist.
* **Kernel vs user mode:** privileged instructions run only in kernel mode; system calls are the gateway.

### Interrupts, traps and exceptions

| | Source | Synchronous? | Example |
|---|---|---|---|
| Hardware interrupt | A device | No (arrives any time) | Timer tick, network packet, key press |
| Trap (software interrupt) | The program, on purpose | Yes | A system call |
| Exception / fault | The program, by accident | Yes | Division by zero, page fault, illegal instruction |

Each one transfers control to the kernel through the interrupt vector table. The **timer interrupt** is what lets
the kernel take the CPU back from a program that never makes a system call, which makes preemptive scheduling
possible.

### Kernel structures

| Design | What runs in kernel mode | Pros | Cons | Examples |
|---|---|---|---|---|
| Monolithic | Scheduler, memory, file systems, drivers, network stack | Fast (plain function calls inside the kernel) | A driver bug can crash the whole system | Linux, BSD |
| Microkernel | Only IPC, scheduling, basic memory | Isolation, reliability, restartable services | Message passing between services is slower | MINIX 3, QNX, seL4 |
| Hybrid | Microkernel-like structure with services kept in kernel space for speed | Compromise | — | Windows NT, macOS (XNU) |
| Loadable modules | A monolithic kernel that loads drivers at runtime | Flexibility | Same fault isolation as monolithic | Linux `.ko` modules |

### Booting, briefly

Power on → firmware (BIOS or UEFI) runs self-tests and finds a boot device → the bootloader (GRUB, Windows Boot
Manager) loads the kernel image into memory → the kernel initializes hardware, memory management and drivers, mounts
the root file system → it starts the first user process (`init`/`systemd` on Linux), which starts services and the
login screen.

## Interview Questions

### Q: What does an operating system do?

It manages hardware resources and provides abstractions over them: it schedules processes on the CPU, gives each a
private virtual memory, organizes storage into files, drives devices, enforces protection between users and
processes, and provides networking. Applications use all of this through system calls instead of talking to
hardware.

*Follow-ups:* resource manager vs extended machine (two classic views of the same job: sharing hardware fairly, and
presenting a nicer machine).

### Q: Kernel mode vs user mode, and how does a system call cross between them?

The CPU has a mode bit. In kernel mode every instruction and all memory are allowed; in user mode privileged
instructions (I/O, changing page tables, disabling interrupts) trap. A system call puts its number and arguments in
registers and executes a trap instruction, which switches to kernel mode and jumps to the kernel's handler; the
kernel validates the arguments, does the work, and returns with an instruction that switches back to user mode.

*Follow-ups:* why not let programs run in kernel mode for speed (one buggy or malicious program could corrupt every
other program and the kernel).

### Q: Monolithic vs microkernel vs hybrid?

A monolithic kernel runs all OS services in kernel space as one program: fast, but a faulty driver can crash
everything. A microkernel keeps only the essentials (IPC, scheduling, low-level memory) in the kernel and runs file
systems and drivers as user processes that communicate by messages: more robust, slower. Hybrids such as Windows
and macOS use a microkernel-style design but keep many services in kernel space for performance.

*Follow-ups:* is Linux a microkernel (no, monolithic with loadable modules).

### Q: Interrupts vs traps?

An interrupt is asynchronous and comes from hardware: a timer, disk or network card signalling that something
happened. A trap is synchronous and caused by the running instruction: a deliberate system call, or a fault such as
a page fault or division by zero. Both save the CPU state and enter the kernel through the interrupt vector table.

*Follow-ups:* why is the timer interrupt important (it is how the scheduler preempts a running process).

### Q: What happens when you boot a computer?

Firmware initializes and tests the hardware, then loads a bootloader from the boot device; the bootloader loads the
kernel; the kernel sets up memory management, interrupts and drivers, mounts the root file system and starts the
first user-space process, which launches the rest of the system.

*Follow-ups:* BIOS vs UEFI (UEFI is the modern firmware: GPT disks, Secure Boot, a richer boot environment).

## Gotchas

* A system call is not "a function in the kernel library"; it crosses a privilege boundary and is much more
  expensive.
* A page fault is not always an error; most are handled transparently by loading the page.
* "The OS" in interviews usually means the kernel, but shells, libraries and services are part of the OS too.

## Where I Used It

Not used in a project yet beyond ordinary system calls. strata's fault-injection tests (`kill -9`, power loss) work
at this boundary: data that `write()` handed to the kernel is not durable until `fsync()` returns.

## Related

* [Operating Systems index](README.md)
* Next: [Processes](02_Processes.md)
* [File Systems and Disk Scheduling](10_File_Systems_and_Disk.md)

## Sources

Silberschatz, Galvin and Gagne, *Operating System Concepts* (10th ed.), ch. 1 (introduction: dual-mode operation,
interrupts, timers) and ch. 2 (operating-system structures: system calls, monolithic, layered, microkernel and
hybrid designs, booting). Arpaci-Dusseau, *Operating Systems: Three Easy Pieces*, ch. 6 (limited direct execution).
