# Processes

**Subject:** Operating Systems · **Status:** Stub · **Asked by:** service

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Process vs thread

* **Process:** a program in execution with its **own** address space; switching between processes is relatively expensive.
* **Thread:** a unit of execution **inside** a process; threads share the process's memory (heap, globals) but each has its own stack and registers — cheaper to create and switch, but shared data needs synchronisation.

### Misc

* **Context switch:** saving one task's registers/state and loading another's — pure overhead.

## Interview Questions

### Q: Process vs program?

Not answered yet.

### Q: What is in a process control block?

Not answered yet.

### Q: Process states and the transitions between them.

Not answered yet.

### Q: What do fork() and exec() do? What is a zombie and an orphan process?

Not answered yet.

### Q: What does a context switch save, and why is it pure overhead?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [Operating Systems index](README.md)
* Previous: [Kernel, System Calls and OS Structure](01_Kernel_and_System_Calls.md)
* Next: [Threads](03_Threads.md)

## Sources

Silberschatz, Galvin and Gagne, *Operating System Concepts* (10th ed.), ch. 3. Arpaci-Dusseau, *Operating Systems: Three Easy Pieces* (free online).
