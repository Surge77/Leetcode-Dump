# Virtual Memory

**Subject:** Operating Systems · **Status:** Draft · **Asked by:** service

## One-Minute Answer

Virtual memory lets each process use an address space larger than physical RAM by keeping only the pages it
actually uses in memory and the rest on disk. With **demand paging**, a page is loaded only when touched: the access
finds the page-table entry marked invalid, the MMU raises a **page fault**, and the OS finds a free frame (evicting a
victim if needed), reads the page from disk, updates the page table and restarts the instruction. Which victim to
evict is the **page-replacement** policy: **FIFO** (oldest page; can suffer **Belady's anomaly**, where more frames
cause more faults), **LRU** (least recently used; a good approximation of optimal) and **Optimal** (evict the page
used farthest in the future; unimplementable, used as a benchmark). **Thrashing** happens when processes' working
sets do not fit in memory and the system spends its time paging instead of running.

## Core Idea

```text
access page p
   |
   v
valid bit set? --yes--> use the frame (normal access)
   | no: page fault (trap into the OS)
   v
free frame?  --no--> choose a victim (replacement policy); write it back if dirty
   |
   v
read p from disk into the frame -> mark valid -> restart the faulting instruction
```

A fault costs milliseconds against nanoseconds for a memory access, so even a tiny fault rate dominates.

## Details

### Counting page faults

```python
def faults(refs, frames, policy):
    memory, count = [], 0
    for i, page in enumerate(refs):
        if page in memory:
            if policy == "LRU":                         # a hit refreshes recency
                memory.remove(page)
                memory.append(page)
            continue
        count += 1
        if len(memory) == frames:
            if policy in ("FIFO", "LRU"):
                memory.pop(0)                           # oldest loaded (FIFO) or least recently used (LRU)
            else:                                       # OPT: evict the page needed farthest in the future
                future = refs[i + 1:]
                victim = max(memory, key=lambda p: future.index(p) if p in future else len(future))
                memory.remove(victim)
        memory.append(page)
    return count


refs = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
assert faults(refs, 3, "FIFO") == 15
assert faults(refs, 3, "LRU") == 12
assert faults(refs, 3, "OPT") == 9                      # the lower bound for any policy

belady = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
assert faults(belady, 3, "FIFO") == 9
assert faults(belady, 4, "FIFO") == 10                  # more frames, more faults: Belady's anomaly
assert faults(belady, 3, "LRU") == 10 and faults(belady, 4, "LRU") == 8   # LRU never gets worse
```

LRU and Optimal are **stack algorithms**: the pages held with `n` frames are always a subset of those held with
`n + 1`, so adding frames can never add faults. FIFO is not, which is why it shows the anomaly.

### Implementing LRU in practice

Exact LRU needs a timestamp or list update on every memory access, which hardware cannot afford. Real systems
approximate it with the **reference bit** the MMU sets on access:

* **Second chance (clock):** frames in a circle with a hand; if the frame under the hand has its reference bit set,
  clear it and move on; evict the first frame with the bit clear.
* **Enhanced second chance:** also prefer clean pages (dirty bit clear), since evicting a dirty page means writing
  it to disk first.
* Linux keeps active and inactive LRU lists and moves pages between them based on reference bits.

### The cost of a page fault

```python
def eat_ns(fault_rate, memory_ns=200, fault_service_ns=8_000_000):
    return (1 - fault_rate) * memory_ns + fault_rate * fault_service_ns


assert round(eat_ns(0.001)) == 8200                     # 1 fault per 1,000 accesses: about 40x slower
assert eat_ns(1 / 400_000) < 220                        # under 10% slowdown needs fewer than 1 in 400,000
```

### Thrashing and the working set

* **Thrashing:** the system spends more time swapping pages than executing, because processes' working sets do not
  fit in memory. CPU utilization drops, a naive scheduler adds more processes to "use the idle CPU", and things get
  worse.
* **Working-set model:** the working set is the set of pages a process referenced in its last Δ accesses. If the sum
  of working sets exceeds the frames available, suspend a process instead of letting all of them thrash.
* **Page-fault frequency:** give a process more frames when its fault rate is above an upper bound, take frames away
  below a lower bound, and suspend processes when none can be found.

### Copy-on-write and other uses

* **Copy-on-write:** after `fork`, parent and child share pages marked read-only; the first write to a page faults,
  and only then is that page copied.
* **Memory-mapped files** (`mmap`): file contents are paged in on access like any other memory.
* **Zero-fill-on-demand**, shared libraries mapped once into many processes, and lazy loading of executables all use
  the same fault mechanism.

## Interview Questions

### Q: What is virtual memory, and what happens on a page fault?

Virtual memory separates the addresses a program uses from physical memory, so each process gets a large private
address space backed partly by RAM and partly by disk. On a page fault the hardware traps to the OS, which checks
that the access is legal, finds a free frame or evicts a victim (writing it back if dirty), reads the page from disk
(the process blocks meanwhile), updates the page table, and restarts the instruction.

*Follow-ups:* what if the access is illegal (the process gets a segmentation fault and is usually killed).

### Q: Count page faults for FIFO, LRU and Optimal on a reference string.

Track the frames step by step: on a hit nothing changes (LRU refreshes recency); on a miss, count a fault and
evict by the policy's rule if memory is full. For the reference string `7 0 1 2 0 3 0 4 2 3 0 3 2 1 2 0 1 7 0 1`
with 3 frames: FIFO 15 faults, LRU 12, Optimal 9.

*Follow-ups:* why is Optimal not implementable (it needs future references); what use is it then (a lower bound to
measure real policies against).

### Q: What is Belady's anomaly?

The counter-intuitive case where giving FIFO more frames increases the number of page faults. With the reference
string `1 2 3 4 1 2 5 1 2 3 4 5`, FIFO has 9 faults with 3 frames and 10 with 4. Stack algorithms such as LRU and
Optimal cannot show it.

*Follow-ups:* why does FIFO suffer from it (the set of pages kept with more frames is not a superset of the set kept
with fewer).

### Q: What is thrashing, and how do the working-set model and page-fault frequency fix it?

Thrashing is continuous paging: processes do not have enough frames for their current working sets, so nearly
every access faults and the CPU waits on disk. The working-set model keeps a process running only if its recent set
of pages fits; otherwise it is suspended and its frames given to others. Page-fault frequency control adjusts each
process's frame allocation to keep its fault rate within bounds. Both reduce the degree of multiprogramming when
memory is overcommitted.

*Follow-ups:* the symptom on a server (very high disk I/O, near-zero useful CPU, latency spikes; on Linux, the OOM
killer may step in).

### Q: What is copy-on-write?

A technique where processes share the same physical pages, mapped read-only, until one of them writes. The write
faults, the OS copies just that page for the writer and remaps it writable. It makes `fork` fast and memory-cheap,
especially when the child immediately calls `exec`.

*Follow-ups:* where else is it used (snapshots in file systems such as ZFS and btrfs, Redis' background save via
`fork`).

## Gotchas

* A page fault is normal operation, not an error, unless the address is invalid.
* Count the first loads into empty frames as faults (compulsory misses).
* LRU on a hit must refresh the page's recency; forgetting it turns your LRU trace into FIFO.
* More RAM does not cure thrashing caused by a memory leak.

## Where I Used It

Not used in a project yet as a standalone exercise.

## Related

* [Operating Systems index](README.md)
* Previous: [Memory Management](08_Memory_Management.md)
* Next: [File Systems and Disk Scheduling](10_File_Systems_and_Disk.md)
* The same eviction policies drive caches: [System Design: Caching](../System_Design/03_Caching.md).

## Sources

Silberschatz, Galvin and Gagne, *Operating System Concepts* (10th ed.), ch. 10 (virtual memory: demand paging,
effective access time, copy-on-write, page replacement with the FIFO/OPT/LRU reference-string example, Belady's
anomaly, thrashing, working sets). Arpaci-Dusseau, *Operating Systems: Three Easy Pieces*, ch. 21-22 (swapping
mechanisms and policies). Belady, Nelson and Shedler, "An Anomaly in Space-Time Characteristics of Certain Programs
Running in a Paging Machine" (CACM, 1969).
