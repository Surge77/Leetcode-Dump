# CPU Scheduling

**Subject:** Operating Systems · **Status:** Draft · **Asked by:** service

## One-Minute Answer

The CPU scheduler picks which ready process runs next. **FCFS** runs them in arrival order (simple, but short jobs
wait behind long ones: the convoy effect). **SJF** runs the shortest next burst first and minimizes average waiting
time; its preemptive form **SRTF** switches whenever a shorter job arrives; both can starve long jobs and need burst
estimates. **Round Robin** gives each process a fixed time quantum in turn: good response time, with a quantum too
small wasting time on context switches and too large degenerating into FCFS. **Priority** scheduling runs the
highest priority first and fixes starvation with **aging**. Interviews ask you to draw the Gantt chart and compute
**waiting time = turnaround − burst** and **turnaround = completion − arrival**.

## Core Idea

| Algorithm | Idea | Watch out for |
|---|---|---|
| FCFS | first come, first served | convoy effect (short jobs wait behind long ones) |
| SJF / SRTF | shortest job (remaining time) first | optimal average waiting time, but starvation of long jobs |
| Round Robin | fixed time quantum, cycle through ready jobs | quantum too small → too many context switches |
| Priority | highest priority first | starvation → fix with **aging** |

Definitions for each process: **turnaround time** = completion − arrival; **waiting time** = turnaround − burst
(time spent in the ready queue); **response time** = first run − arrival.

## Details

### One input, four algorithms

| Process | Arrival | Burst |
|---|---|---|
| P1 | 0 | 8 |
| P2 | 1 | 4 |
| P3 | 2 | 9 |
| P4 | 3 | 5 |

```text
FCFS   | P1 0-8 | P2 8-12 | P3 12-21 | P4 21-26 |                           avg wait 8.75
SJF    | P1 0-8 | P2 8-12 | P4 12-17 | P3 17-26 |                           avg wait 7.75
SRTF   | P1 0-1 | P2 1-5 | P4 5-10 | P1 10-17 | P3 17-26 |                  avg wait 6.5
RR q=4 | P1 0-4 | P2 4-8 | P3 8-12 | P4 12-16 | P1 16-20 | P3 20-24 | P4 24-25 | P3 25-26 |   avg wait 11.75
```

SRTF: at t=1 P2 (4) is shorter than P1's remaining 7, so P1 is preempted; P4 (5) then beats P1's 7; P3 (9) goes
last. The numbers come from this simulator:

```python
from collections import deque

P = {"P1": (0, 8), "P2": (1, 4), "P3": (2, 9), "P4": (3, 5)}          # name: (arrival, burst)


def fcfs(p):
    t, done = 0, {}
    for n, (a, b) in sorted(p.items(), key=lambda kv: kv[1][0]):
        t = max(t, a) + b
        done[n] = t
    return done


def sjf(p, preemptive=False):
    rem, t, done = {n: b for n, (a, b) in p.items()}, 0, {}
    while rem:
        ready = [n for n in rem if p[n][0] <= t]
        if not ready:
            t += 1
            continue
        n = min(ready, key=lambda k: (rem[k], p[k][0]))
        step = 1 if preemptive else rem[n]                              # SRTF re-decides every time unit
        rem[n] -= step
        t += step
        if rem[n] == 0:
            del rem[n]
            done[n] = t
    return done


def round_robin(p, q):
    order = sorted(p, key=lambda n: p[n][0])
    rem, t, done, queue, i = {n: p[n][1] for n in p}, 0, {}, deque(), 0
    while len(done) < len(p):
        while i < len(order) and p[order[i]][0] <= t:
            queue.append(order[i])
            i += 1
        if not queue:
            t = p[order[i]][0]
            continue
        n = queue.popleft()
        run = min(q, rem[n])
        t += run
        rem[n] -= run
        while i < len(order) and p[order[i]][0] <= t:                     # arrivals join before the preempted job
            queue.append(order[i])
            i += 1
        if rem[n]:
            queue.append(n)
        else:
            done[n] = t
    return done


def avg_wait(p, done):
    return sum(done[n] - p[n][0] - p[n][1] for n in p) / len(p)


assert avg_wait(P, fcfs(P)) == 8.75
assert avg_wait(P, sjf(P)) == 7.75
assert avg_wait(P, sjf(P, preemptive=True)) == 6.5                      # SRTF: the minimum of the four
assert avg_wait(P, round_robin(P, 4)) == 11.75
assert sjf(P, preemptive=True) == {"P2": 5, "P4": 10, "P1": 17, "P3": 26}
```

Round Robin has the worst average waiting time here but the best worst-case **response** time: every process
starts within 12 time units. That is the trade-off it makes for interactive systems.

### Other algorithms and criteria

* **Priority:** each process has a priority; preemptive or not. Starvation of low priorities is fixed by **aging**
  (raise a process's priority the longer it waits).
* **Multilevel queue:** separate queues (system, interactive, batch) with their own algorithms and fixed priority
  between queues.
* **Multilevel feedback queue (MLFQ):** new jobs start in the top queue with a short quantum; a job that uses its
  whole quantum drops a level (it looks CPU-bound), a job that blocks early stays up (it looks interactive), and a
  periodic boost moves everyone back to the top to prevent starvation. It approximates SJF without knowing burst
  lengths.
* **Linux CFS** (2007-2023) tracked each task's weighted "virtual runtime" in a red-black tree and ran the smallest;
  Linux 6.6 replaced it with **EEVDF**, which also accounts for latency.
* **Criteria:** CPU utilization and throughput (maximize), turnaround, waiting and response time (minimize),
  fairness.
* **Predicting burst length** for SJF: exponential averaging, `next = alpha * last_actual + (1 - alpha) * last_guess`.

## Interview Questions

### Q: Define arrival, burst, completion, turnaround, waiting and response time.

Arrival: when the process enters the ready queue. Burst: CPU time it needs. Completion: when it finishes.
Turnaround: completion minus arrival, the total time in the system. Waiting: turnaround minus burst, the time spent
ready but not running. Response: the first time it runs minus arrival, what an interactive user feels.

*Follow-ups:* which metric does SJF optimize (average waiting time, and so average turnaround).

### Q: Draw the Gantt chart and average waiting time for FCFS, SJF, SRTF and Round Robin on one input.

For arrivals (0, 1, 2, 3) and bursts (8, 4, 9, 5): FCFS runs P1, P2, P3, P4 with waits 0, 7, 10, 18, average 8.75.
SJF (non-preemptive) runs P1, then P2, P4, P3, average 7.75. SRTF preempts P1 at t=1 for P2 and gives average 6.5.
Round Robin with quantum 4 gives 11.75. Show the work: write the chart with times, then completion, turnaround and
waiting for each process.

*Follow-ups:* what changes with quantum 2 (more switches, better response time).

### Q: Preemptive vs non-preemptive scheduling?

Non-preemptive: once a process gets the CPU it keeps it until it blocks or finishes (FCFS, SJF). Preemptive: the
scheduler can take the CPU away, on a timer interrupt or when a higher-priority or shorter job arrives (SRTF, Round
Robin, preemptive priority). Preemption gives responsiveness and fairness but costs context switches and needs
synchronization of shared kernel data.

*Follow-ups:* which do modern general-purpose OSes use (preemptive).

### Q: What is starvation, and how does aging fix it?

Starvation is a ready process waiting indefinitely because others keep being chosen first: long jobs under SJF or
SRTF, low-priority jobs under priority scheduling. Aging gradually raises the priority of waiting processes, so any
process eventually becomes the highest priority and runs.

*Follow-ups:* starvation vs deadlock (in starvation the system makes progress but one process does not; in deadlock
a set of processes make no progress at all).

### Q: How does a multilevel feedback queue work?

Several queues with decreasing priority and increasing quanta. New processes enter the top. Using a full quantum
demotes a process (CPU-bound behaviour); giving up the CPU early keeps it high (interactive behaviour). The scheduler
always runs the highest non-empty queue, and a periodic priority boost lifts everything back to the top so demoted
jobs cannot starve and jobs that change behaviour are re-evaluated.

*Follow-ups:* how can a process game it (yield just before its quantum ends to stay on top; fixed by accounting
total CPU used per level rather than per quantum).

## Gotchas

* Waiting time is not completion time; subtract the arrival and the burst.
* In Round Robin, decide and state whether a newly arrived process joins the queue before or after the process that
  was just preempted; textbooks put arrivals first, as above.
* SJF is optimal only for average waiting time, and only if burst lengths are known.
* Priority numbers: in some books a lower number means higher priority. Say which convention you use.

## Where I Used It

Not used in a project yet as a standalone exercise.

## Related

* [Operating Systems index](README.md)
* Previous: [Threads](03_Threads.md)
* Next: [Synchronization](05_Synchronization.md)
* [Processes](02_Processes.md) for the ready and waiting states.

## Sources

Silberschatz, Galvin and Gagne, *Operating System Concepts* (10th ed.), ch. 5 (CPU scheduling: criteria, FCFS, SJF,
SRTF, RR, priority, multilevel queues, the Linux scheduler; the four-process example follows its SRTF example).
Arpaci-Dusseau, *Operating Systems: Three Easy Pieces*, ch. 7 (scheduling) and ch. 8 (MLFQ).
