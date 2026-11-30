# CPU Scheduling

**Subject:** Operating Systems · **Status:** Stub · **Asked by:** service

## One-Minute Answer

Not written yet.

## Core Idea

Not written yet.

## Details

Material migrated from the old single page. The Draft pass folds it into the sections above and below.

### CPU scheduling

| Algorithm | Idea | Watch out for |
|---|---|---|
| FCFS | first come, first served | convoy effect (short jobs wait behind long ones) |
| SJF / SRTF | shortest job (remaining time) first | optimal average waiting time, but starvation of long jobs |
| Round Robin | fixed time quantum, cycle through ready jobs | quantum too small → too many context switches |
| Priority | highest priority first | starvation → fix with **aging** |

## Interview Questions

### Q: Define arrival, burst, completion, turnaround, waiting and response time.

Not answered yet.

### Q: Draw the Gantt chart and average waiting time for FCFS, SJF, SRTF and Round Robin on one input.

Not answered yet.

### Q: Preemptive vs non-preemptive scheduling?

Not answered yet.

### Q: What is starvation, and how does aging fix it?

Not answered yet.

### Q: How does a multilevel feedback queue work?

Not answered yet.

## Gotchas

Not written yet.

## Where I Used It

Not yet.

## Related

* [Operating Systems index](README.md)
* Previous: [Threads](03_Threads.md)
* Next: [Synchronization](05_Synchronization.md)

## Sources

Silberschatz, Galvin and Gagne, *Operating System Concepts* (10th ed.), ch. 5. Arpaci-Dusseau, *Operating Systems: Three Easy Pieces* (free online).
