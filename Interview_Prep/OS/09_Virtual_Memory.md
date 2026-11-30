# Virtual Memory

**Subject:** Operating Systems · **Status:** Stub · **Asked by:** service

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### Memory

* **Virtual memory:** processes see a large private address space; pages are loaded on demand (page fault when missing).
* **Page replacement:** FIFO (can suffer Bélády's anomaly), LRU (good approximation of optimal), Optimal (evict the page used farthest in the future — theoretical benchmark).
* **Thrashing:** the system spends more time swapping pages than executing, because processes' working sets do not fit in memory.

## Interview Questions

### Q: What is virtual memory, and what happens on a page fault?

Not answered yet.

### Q: Count page faults for FIFO, LRU and Optimal on a reference string.

Not answered yet.

### Q: What is Belady's anomaly?

Not answered yet.

### Q: What is thrashing, and how do the working-set model and page-fault frequency fix it?

Not answered yet.

### Q: What is copy-on-write?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [Operating Systems index](README.md)
* Previous: [Memory Management](08_Memory_Management.md)
* Next: [File Systems and Disk Scheduling](10_File_Systems_and_Disk.md)

## Sources

Silberschatz, Galvin and Gagne, *Operating System Concepts* (10th ed.), ch. 10. Arpaci-Dusseau, *Operating Systems: Three Easy Pieces* (free online).
