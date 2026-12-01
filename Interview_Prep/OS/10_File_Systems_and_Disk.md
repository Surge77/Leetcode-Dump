# File Systems and Disk Scheduling

**Subject:** Operating Systems · **Status:** Draft · **Asked by:** product

## One-Minute Answer

A file system turns a disk's numbered blocks into named files and directories. On Unix each file has an **inode**
holding its metadata (size, owner, permissions, timestamps, link count) and pointers to its data blocks, but **not its
name**; a directory is a file mapping names to inode numbers. Blocks are allocated **contiguously** (fast, but
fragments), as a **linked** list (no fragmentation, slow random access) or **indexed** through the inode's pointer
array (the usual choice). A **hard link** is another name for the same inode; a **soft (symbolic) link** is a small
file containing a path. For spinning disks, **disk scheduling** orders requests to cut head movement: FCFS, SSTF,
SCAN (elevator), C-SCAN, LOOK. Writes go to the **page cache** first; only `fsync` makes them durable.

## Core Idea

```text
directory "/home/asha"          inode 1234                         data blocks
+---------------+---------+     +------------------------------+
| name          | inode   |     | size, owner, mode, times     |
| notes.txt     | 1234 ---+---> | links = 2                    |
| backup.txt    | 1234 ---+     | 12 direct pointers ----------+--> block 900, 901, ...
| link-to-notes | 5678    |     | single indirect -------------+--> block of pointers --> data
+---------------+---------+     | double, triple indirect      |
                                +------------------------------+
```

`notes.txt` and `backup.txt` are hard links: two names, one inode, `links = 2`. The data is freed only when the link
count reaches 0 and no process has the file open.

## Details

### Allocation methods

| Method | How | Pros | Cons | Used by |
|---|---|---|---|---|
| Contiguous | File occupies consecutive blocks (start, length) | Fastest sequential and random access | External fragmentation; hard to grow | CD-ROMs, extents in modern FSes |
| Linked | Each block points to the next | No fragmentation, easy growth | Random access walks the chain; a bad pointer loses the rest | FAT (pointers kept in a table) |
| Indexed | An index block (the inode) lists the data blocks | Random access, no external fragmentation | Index overhead; large files need multi-level indexes | Unix inodes, ext4 (with extents), NTFS |

With 4 KB blocks and 4-byte pointers, one indirect block holds 1,024 pointers, so a classic inode with 12 direct,
one single, one double and one triple indirect pointer addresses about 4 TB:

```python
block, ptrs = 4096, 4096 // 4
max_blocks = 12 + ptrs + ptrs ** 2 + ptrs ** 3
assert ptrs == 1024
assert max_blocks * block // 2 ** 40 == 4           # about 4 TiB per file
```

### Links

* **Hard link:** a second directory entry pointing to the same inode. Same file, same data; deleting one name leaves
  the other working. Cannot cross file systems or (usually) point to directories.
* **Soft (symbolic) link:** a separate file whose content is a path. Can point anywhere, including other file systems
  and directories, but breaks ("dangles") if the target is moved or deleted.

### Free-space management and consistency

* Free blocks are tracked with a **bitmap** (one bit per block; easy to find contiguous runs) or a free list.
* A crash in the middle of a multi-block update (allocate a block, update the inode, update the bitmap) can leave
  the file system inconsistent. Old systems ran `fsck` at boot to repair it; **journaling** file systems (ext4,
  NTFS, XFS) write the intended change to a journal first, which is the write-ahead log idea from databases. ext4's
  default journals only metadata (`data=ordered`).
* **Copy-on-write** file systems (ZFS, btrfs) never overwrite in place, which gives consistent snapshots for free.

### Durability: the page cache and `fsync`

`write()` copies data into the kernel's page cache and returns; the kernel writes dirty pages to disk later. A
power loss before that loses the data even though `write` succeeded. `fsync(fd)` blocks until the file's data and
metadata reach stable storage; creating or renaming a file also needs an `fsync` on the **directory** to make the
name durable. Databases call `fsync` on commit for exactly this reason.

### Disk scheduling

Requests for cylinders `98, 183, 37, 122, 14, 124, 65, 67`, head at 53, cylinders 0 to 199:

```python
def fcfs(head, reqs):
    return sum(abs(b - a) for a, b in zip([head] + reqs, reqs))


def sstf(head, reqs):
    pending, moved = list(reqs), 0
    while pending:
        nxt = min(pending, key=lambda r: abs(r - head))
        moved += abs(nxt - head)
        head = nxt
        pending.remove(nxt)
    return moved


def scan_down(head, reqs, low=0):                 # SCAN moving toward 0 first: go to the edge, then reverse
    return (head - low) + (max(reqs) - low)


def look_down(head, reqs):                         # LOOK: reverse at the last request instead of the edge
    return (head - min(reqs)) + (max(reqs) - min(reqs))


def cscan_up(head, reqs, high=199, low=0):         # C-SCAN moving up: to the edge, jump to 0, continue upward
    below = [r for r in reqs if r < head]
    return (high - head) + (high - low) + (max(below) - low)


reqs = [98, 183, 37, 122, 14, 124, 65, 67]
assert fcfs(53, reqs) == 640
assert sstf(53, reqs) == 236
assert scan_down(53, reqs) == 236
assert look_down(53, reqs) == 208
assert cscan_up(53, reqs) == 382                   # 146 up + 199 return jump + 37; 183 if the jump is not counted
```

* **FCFS:** fair, no starvation, long seeks.
* **SSTF:** nearest request next; much better, but requests far from the head can starve.
* **SCAN (elevator):** sweep to one end serving requests, then reverse. **LOOK** reverses at the last request.
* **C-SCAN / C-LOOK:** serve in one direction only and jump back, which gives more uniform waiting times.
* SSDs have no seek time, so Linux uses simple schedulers for them (`none` or `mq-deadline`); these algorithms
  matter mainly for hard disks and exams.

## Interview Questions

### Q: What is an inode, and what does a directory entry hold?

An inode is the on-disk record of a file's metadata (type, permissions, owner, size, timestamps, link count) and the
locations of its data blocks. It does not store the file's name. A directory entry maps a name to an inode number,
so several names can refer to one inode.

*Follow-ups:* what happens when a disk runs out of inodes but has free space (no new files can be created; many
tiny files exhaust inodes first).

### Q: Contiguous, linked and indexed allocation?

Contiguous allocation stores a file in consecutive blocks: fast access, but external fragmentation and growth
problems. Linked allocation chains blocks with pointers: no fragmentation, but random access must follow the chain.
Indexed allocation keeps all block pointers in an index block: fast random access without external fragmentation, at
the cost of the index; large files use multi-level indexes or extents.

*Follow-ups:* what is an extent (a run of contiguous blocks recorded as start plus length; ext4 uses them to shrink
metadata).

### Q: Hard link vs soft link?

A hard link is an additional directory entry for the same inode; all names are equal, and the data lives until the
last one is removed. A soft link is a separate small file storing a path to the target; it can cross file systems
and point to directories, but it breaks if the target is moved or deleted.

*Follow-ups:* what does `ls -i` show (inode numbers: hard links share one).

### Q: FCFS, SSTF, SCAN and C-SCAN disk scheduling on an example.

For head 53 and requests 98, 183, 37, 122, 14, 124, 65, 67 on cylinders 0-199: FCFS moves 640 cylinders, SSTF 236,
SCAN toward 0 also 236 (53 down to 0, then up to 183), LOOK 208, and C-SCAN moving up 382 counting the return jump
(183 without it). Always state the direction and whether the return jump counts.

*Follow-ups:* which avoids starvation (SCAN and its variants; SSTF can starve distant requests).

### Q: What do fsync and the page cache have to do with durability?

Writes land in the page cache in RAM and are flushed later, so a crash or power loss can lose data that `write()`
reported as written. `fsync` forces the file's dirty pages and metadata to the device and waits for it to confirm.
Durable systems (databases, message brokers) call it at commit points and also `fsync` the directory after creating
or renaming files.

*Follow-ups:* why not `fsync` every write (each one costs a device round trip; batching writes into one `fsync`, group
commit, recovers throughput).

## Gotchas

* The file name is not in the inode.
* Deleting a file that a process still has open frees nothing until the process closes it (a common "disk full but
  no big files" mystery).
* `rename` is atomic within one file system, which is why "write a temp file, `fsync`, rename over the original" is
  the safe way to replace a file.
* Disk-scheduling answers depend on direction and edge conventions; say yours.

## Where I Used It

strata, my storage engine, depends on these rules. Every `fsync` in it is proven load-bearing by fault-injection
tests that simulate power loss, and group commit lets one `fsync` cover a batch of writers. SSTables are immutable
files written once and never modified in place.

## Related

* [Operating Systems index](README.md)
* Previous: [Virtual Memory](09_Virtual_Memory.md)
* Next: [Inter-Process Communication](11_IPC.md)
* [DBMS: Recovery and the Write-Ahead Log](../DBMS/09_Recovery.md)

## Sources

Silberschatz, Galvin and Gagne, *Operating System Concepts* (10th ed.), ch. 11 (mass-storage structure: disk
scheduling with the 53/98-183 example), ch. 13 (file-system interface) and ch. 14 (file-system implementation:
allocation methods, free-space management, journaling). Arpaci-Dusseau, *Operating Systems: Three Easy Pieces*,
ch. 39-42 (files and directories, file-system implementation, crash consistency and journaling). Linux `fsync(2)`
man page.
