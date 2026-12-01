# Inter-Process Communication

**Subject:** Operating Systems · **Status:** Draft · **Asked by:** both

## One-Minute Answer

Processes have separate address spaces, so they need the kernel's help to exchange data. The two families are
**shared memory** (map the same physical pages into both processes; fastest, since data is not copied through the
kernel, but you must synchronize access yourself) and **message passing** (send and receive through the kernel;
simpler and safer, at the cost of copies and system calls). Message-passing mechanisms include **pipes** (one-way
byte streams between related processes, as in `ls | grep`), **named pipes / FIFOs** (pipes with a file-system name,
for unrelated processes), **message queues** (discrete messages with types or priorities), **sockets** (two-way
communication on one machine via Unix domain sockets or across machines via TCP/UDP) and **signals** (small
asynchronous notifications such as `SIGTERM`).

## Core Idea

| Mechanism | Direction | Who can use it | Data | Typical use |
|---|---|---|---|---|
| Shared memory | Both | Processes that map the same segment | Raw bytes, no copies | High-throughput data exchange (databases' shared buffers) |
| Pipe | One-way | Parent and child (related) | Byte stream | Shell pipelines |
| Named pipe (FIFO) | One-way (open two for both ways) | Any process on the machine | Byte stream | Simple local producer/consumer |
| Message queue | Both | Any process with the key or name | Discrete messages | Decoupled local services |
| Unix domain socket | Both | Same machine | Stream or datagrams | Docker daemon, PostgreSQL local connections |
| TCP/UDP socket | Both | Any machine | Stream / datagrams | Everything networked |
| Signal | One-way | Same user or root | A signal number only | Shutdown, reload, child exited |

## Details

### Pipes and sockets in practice

A shell pipeline `cat log | grep ERROR | wc -l` creates two pipes: the shell calls `pipe()`, forks each command, and
connects one process's standard output to the next one's standard input. A pipe has a kernel buffer (64 KB by default
on Linux); a writer blocks when it is full and a reader blocks when it is empty, which gives flow control for free.

A socket pair is the two-way version, and works the same whether both ends live in one process, two processes, or
two machines:

```python
import socket

parent, child = socket.socketpair()               # a connected pair of two-way sockets
child.sendall(b"ping")
assert parent.recv(4) == b"ping"
parent.sendall(b"pong")
assert child.recv(4) == b"pong"
parent.close()
assert child.recv(4) == b""                       # the other end closed: recv returns end-of-stream
child.close()
```

### Shared memory

The kernel maps one region into both processes (`shm_open` + `mmap` on POSIX, `shmget` in System V). After setup,
reads and writes are ordinary memory accesses with no system calls, which makes it the fastest IPC. Because both
sides write the same memory, it needs synchronization: a semaphore, a mutex placed in the shared region, or a
lock-free ring buffer. PostgreSQL's shared buffers and Chrome's rendering pipeline use shared memory.

### Signals

Asynchronous notifications delivered by the kernel: `SIGINT` (Ctrl+C), `SIGTERM` (polite shutdown request, can be
handled), `SIGKILL` (cannot be caught or ignored), `SIGCHLD` (a child changed state), `SIGSEGV` (invalid memory
access), `SIGHUP` (often "reload configuration"). A handler interrupts whatever the process was doing, so it must only
do async-signal-safe work, typically setting a flag. Container orchestrators send `SIGTERM`, wait a grace period, then
send `SIGKILL`.

### Across machines

When processes are on different machines, IPC becomes networking: TCP sockets, and above them HTTP, gRPC (HTTP/2 +
protocol buffers), and message brokers such as Kafka or RabbitMQ that add durability and decoupling. RPC frameworks
make a remote call look like a local function call, but partial failure (the request or the reply may be lost) means
you need timeouts, retries and idempotency.

## Interview Questions

### Q: Shared memory vs message passing?

Shared memory maps one region into several processes; after setup, communication is plain memory access, so it is
the fastest, but the processes must coordinate access with locks or semaphores and a bug can corrupt both. Message
passing goes through the kernel (pipes, queues, sockets): each message is copied and costs system calls, but the
kernel handles synchronization and the processes stay isolated. Prefer message passing unless measurements show you
need shared memory.

*Follow-ups:* which works across machines (only message passing; distributed shared memory exists but is rare).

### Q: Pipes vs named pipes vs message queues vs sockets?

A pipe is an anonymous, one-way byte stream between related processes created with `pipe()` before `fork()`. A
named pipe (FIFO) has a path in the file system, so unrelated processes can open it. A message queue carries
discrete, possibly prioritized messages and keeps message boundaries. A socket is bidirectional and works locally
(Unix domain sockets) or over the network (TCP, UDP).

*Follow-ups:* what happens when you write to a pipe whose reader has exited (the writer gets `SIGPIPE`, or an `EPIPE`
error if the signal is ignored).

### Q: What are signals?

Small asynchronous notifications sent to a process by the kernel or another process, identified only by a number.
The process can take the default action (terminate, ignore, core dump, stop), catch it with a handler, or block it,
except for `SIGKILL` and `SIGSTOP`, which cannot be caught or ignored. They carry no data, so they are for events like
"shut down", "reload" and "your child exited".

*Follow-ups:* `kill -15` vs `kill -9` (`SIGTERM` lets the program clean up; `SIGKILL` ends it immediately with no
cleanup).

### Q: How do two processes on different machines communicate?

Over the network with sockets: TCP for a reliable ordered byte stream, UDP for datagrams. Applications usually add
a protocol on top (HTTP, gRPC, WebSockets) or use a message broker (Kafka, RabbitMQ) for asynchronous, durable
delivery. Unlike local IPC, the network can lose, delay or duplicate messages, so designs need timeouts, retries and
idempotent handlers.

*Follow-ups:* RPC vs messaging (synchronous request and reply vs asynchronous, decoupled delivery that survives the
receiver being down).

## Gotchas

* A pipe is one-way; two-way communication needs two pipes or a socket.
* Pipe reads can return fewer bytes than requested; loop until you have what you need.
* Shared memory without synchronization is a race condition across processes.
* Doing real work inside a signal handler (printing, allocating, locking) can deadlock or corrupt state.

## Where I Used It

[AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) passes work between processes through Apache Kafka: a
webhook receiver publishes events, decoupled consumers review them, and failures retry with backoff before landing in
a dead-letter topic. That is message passing across machines with durability added.

## Related

* [Operating Systems index](README.md)
* Previous: [File Systems and Disk Scheduling](10_File_Systems_and_Disk.md)
* [Computer Networks: Sockets and Network Programming](../Computer_Networks/10_Sockets.md)
* [System Design: Queues, the Outbox Pattern and Dead-Letter Queues](../System_Design/07_Queues_Outbox_DLQ.md)

## Sources

Silberschatz, Galvin and Gagne, *Operating System Concepts* (10th ed.), ch. 3.4-3.8 (interprocess communication:
shared memory, message passing, pipes, sockets, RPC). Linux man pages `pipe(7)`, `fifo(7)`, `signal(7)`,
`shm_overview(7)` and `unix(7)`. Python documentation, `socket.socketpair`.
