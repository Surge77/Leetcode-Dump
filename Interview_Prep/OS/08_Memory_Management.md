# Memory Management

**Subject:** Operating Systems · **Status:** Draft · **Asked by:** service

## One-Minute Answer

Programs use **logical (virtual) addresses**; the **MMU** translates them to **physical addresses** on every access,
which isolates processes and lets the OS place them anywhere. Early schemes gave each process one contiguous region
(base and limit registers), placed with **first fit, best fit or worst fit**, and suffered **external
fragmentation**: enough free memory in total but no single hole big enough. **Paging** splits logical memory into
fixed-size pages and physical memory into equal frames, so any page can go in any frame: no external fragmentation,
only a little **internal fragmentation** in the last page. A **page table** maps pages to frames; the **TLB** caches
recent translations so most accesses avoid the extra memory read. **Segmentation** splits memory into variable-size
logical segments (code, stack, heap) instead.

## Core Idea

```text
logical address (32-bit, 4 KB pages)
+----------------------+--------------+
| page number (20 bits)| offset (12)  |
+----------------------+--------------+
          |                    |
          v                    |
   TLB hit? ----no---> page table in memory
          | yes                |
          v                    v
       frame number  +  offset  = physical address
```

The offset passes through unchanged; only the page number is translated.

## Details

### Translating an address

```python
PAGE_SIZE = 4096                                  # 4 KB = 2**12, so the offset is the low 12 bits
page_table = {0: 5, 1: 9, 2: 1, 3: 7}             # page -> frame for one process


def translate(logical):
    page, offset = divmod(logical, PAGE_SIZE)     # same as logical >> 12 and logical & 0xFFF
    if page not in page_table:
        raise LookupError("page fault")           # not resident: the OS must load it (see virtual memory)
    return page_table[page] * PAGE_SIZE + offset


assert translate(5000) == 9 * 4096 + 904          # page 1, offset 904 -> frame 9
assert divmod(5000, 4096) == (5000 >> 12, 5000 & 0xFFF) == (1, 904)
try:
    translate(4 * 4096)
    raise AssertionError("expected a page fault")
except LookupError:
    pass
```

### TLB and effective access time

Without a TLB every memory access costs two memory reads: one for the page-table entry, one for the data. The TLB is
a small associative cache of recent page-to-frame mappings searched in parallel.

```python
def effective_access_time(hit_ratio, tlb_ns, memory_ns):
    hit = tlb_ns + memory_ns                       # TLB gives the frame, then one memory read
    miss = tlb_ns + 2 * memory_ns                  # TLB miss: read the page table, then the data
    return hit_ratio * hit + (1 - hit_ratio) * miss


assert round(effective_access_time(0.80, 20, 100), 6) == 140    # 0.8*120 + 0.2*220
assert round(effective_access_time(0.98, 20, 100), 6) == 122    # a better hit ratio approaches 120
```

Real TLB hit ratios are above 99% because programs have locality. A process switch must flush the TLB or tag
entries with an address-space id (ASID).

### Page table size and multi-level tables

A 32-bit address space with 4 KB pages has 2^20 pages; at 4 bytes per entry that is a 4 MB page table per process,
mostly describing unused addresses. A **two-level** table splits the page number (10 + 10 bits): an outer table
points to inner page tables, and inner tables for unused regions are never allocated. 64-bit systems use four or
five levels (x86-64: 48-bit addresses, 9 + 9 + 9 + 9 bits plus a 12-bit offset), which is why TLB misses are costly.
Alternatives: **hashed** page tables and **inverted** page tables (one entry per physical frame).

```python
assert 2 ** 20 * 4 == 4 * 1024 * 1024          # one flat table for 4 GB of address space: 4 MB
assert 9 * 4 + 12 == 48                        # x86-64 four-level paging covers a 48-bit address
```

### Contiguous allocation: first, best and worst fit

```python
def place(holes, requests, choose):
    holes, placed = list(holes), []
    for size in requests:
        fits = [i for i, h in enumerate(holes) if h >= size]
        if not fits:
            placed.append(None)                    # must wait: no single hole is big enough
            continue
        i = choose(fits, holes)
        placed.append(holes[i])
        holes[i] -= size
    return placed, holes


holes = [100, 500, 200, 300, 600]                  # free blocks in KB, in address order
requests = [212, 417, 112, 426]
first = lambda fits, h: fits[0]
best = lambda fits, h: min(fits, key=lambda i: h[i])
worst = lambda fits, h: max(fits, key=lambda i: h[i])

assert place(holes, requests, first) == ([500, 600, 288, None], [100, 176, 200, 300, 183])
assert place(holes, requests, best) == ([300, 500, 200, 600], [100, 83, 88, 88, 174])
assert place(holes, requests, worst) == ([600, 500, 388, None], [100, 83, 200, 300, 276])
```

Best fit places all four here; first fit and worst fit leave the 426 KB request waiting even though 959 KB is
free in total. That is external fragmentation. **Compaction** (moving processes together) fixes it but
is expensive; paging avoids it.

### Paging vs segmentation

* **Paging:** memory split into fixed-size pages/frames → no external fragmentation, some internal fragmentation.
* **Segmentation:** variable-size logical segments (code, stack, heap) → external fragmentation.
* Segments match the program's structure and carry their own protection (code read-only), but they vary in size.
  x86 historically combined both: segments, each paged. Modern 64-bit OSes use paging almost exclusively.

## Interview Questions

### Q: Logical vs physical address, and what the MMU does.

A logical address is what the program generates; a physical address is the actual location in RAM. The MMU, a
hardware unit, translates every logical address using the current process's page table (or base and limit
registers), so each process sees its own address space starting at zero, cannot reach other processes' memory, and
can be loaded anywhere in RAM.

*Follow-ups:* when is binding done (compile time, load time, or execution time; paging binds at execution time).

### Q: Internal vs external fragmentation; first, best and worst fit.

Internal fragmentation is wasted space inside an allocated block (a 4 KB page holding 100 bytes). External
fragmentation is free memory split into holes too small to use, though their total is large. For contiguous
allocation: first fit takes the first hole big enough (fast), best fit the smallest that fits (leaves tiny unusable
holes), worst fit the largest (leaves big holes). Simulations show first and best fit beat worst fit on utilization;
first fit is usually fastest.

*Follow-ups:* which one does paging eliminate (external; internal remains, on average half a page per process).

### Q: Paging vs segmentation?

Paging uses fixed-size pages, invisible to the programmer, with no external fragmentation and simple allocation.
Segmentation uses variable-size segments that match logical units such as code and stack, with per-segment
protection and sharing, but suffers external fragmentation. Paging is what modern systems use; segmentation survives
mostly as a concept.

*Follow-ups:* what is a segment table entry (base and limit, plus protection bits).

### Q: What is a TLB, and how do you compute the effective access time?

A TLB is a small, fast associative cache in the MMU holding recent page-to-frame translations. EAT = hit ratio x
(TLB time + memory time) + miss ratio x (TLB time + 2 x memory time). With an 80% hit ratio, a 20 ns TLB and 100 ns
memory: 0.8 x 120 + 0.2 x 220 = 140 ns. Some textbooks treat TLB time as negligible, which gives 0.8 x 100 + 0.2 x 200
= 120 ns; state your assumption.

*Follow-ups:* with a two-level page table, what does a miss cost (one memory read per level, plus the data read).

### Q: Why do multi-level page tables exist?

A flat page table needs an entry for every possible page whether used or not: 4 MB per process for a 32-bit space,
and impossibly large for 64-bit. A multi-level table pages the page table itself: the outer level points to inner
tables, and inner tables for unused regions are never created, so memory used is proportional to memory mapped.

*Follow-ups:* the cost (more memory reads per TLB miss, which is why TLB hit ratios matter).

## Gotchas

* In EAT questions, say whether the TLB lookup time is counted.
* Paging has no external fragmentation, not no fragmentation.
* Page size is a trade-off: larger pages mean smaller tables and fewer TLB misses but more internal fragmentation
  (hence 2 MB "huge pages" for databases).
* Address bits: the offset width is log2 of the page size, not of memory size.

## Where I Used It

Not used in a project yet as a standalone exercise.

## Related

* [Operating Systems index](README.md)
* Previous: [Deadlocks](07_Deadlocks.md)
* Next: [Virtual Memory](09_Virtual_Memory.md)

## Sources

Silberschatz, Galvin and Gagne, *Operating System Concepts* (10th ed.), ch. 9 (main memory: address binding,
contiguous allocation and the first/best/worst-fit example, paging, the TLB and effective access time, hierarchical,
hashed and inverted page tables, segmentation). Arpaci-Dusseau, *Operating Systems: Three Easy Pieces*, ch. 18-20
(paging, TLBs, smaller tables).
