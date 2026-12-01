# TCP Congestion Control

**Subject:** Computer Networks · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Congestion control stops senders from overwhelming the network. Each TCP sender keeps a **congestion window**
(`cwnd`) limiting how much unacknowledged data it may have in flight. In **slow start** `cwnd` starts at a few
segments and **doubles every round trip** until it reaches the **slow-start threshold** (`ssthresh`); then
**congestion avoidance** grows it by **one segment per round trip**. Loss is the congestion signal. **Three duplicate
ACKs** mean a single segment was lost while later ones still arrive, so TCP Reno halves `cwnd` and continues (**fast
retransmit and fast recovery**). A **timeout** means things are bad, so `ssthresh` becomes half of `cwnd` and `cwnd`
drops to one segment, restarting slow start. This additive-increase, multiplicative-decrease (**AIMD**) rule makes
competing flows converge to a fair share.

## Core Idea

| Round trip | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `cwnd` | 1 | 2 | 4 | 8 | 9 | 10 | 11 | 12 | 6 | 7 | 8 | 9 | 10 | 1 | 2 | 4 |
| Phase | slow start | | | avoid | | | | dup ACKs | halved | | | | timeout | slow start | | |

Starting with `ssthresh` = 8: doubling to 8, then +1 per round trip, halved to 6 after three duplicate ACKs, and back
to 1 after a timeout. The trace is computed by the code below. The sawtooth is AIMD: climb by one segment per round trip, cut in half on loss.

## Details

### A Reno trace, step by step

```python
def reno(rounds, ssthresh, events):
    """cwnd (in segments) at the start of each round trip. events: {round: "dupack" or "timeout"}."""
    cwnd, trace = 1, []
    for r in range(rounds):
        trace.append(cwnd)
        event = events.get(r)
        if event == "timeout":
            ssthresh, cwnd = max(cwnd // 2, 2), 1           # restart slow start from one segment
        elif event == "dupack":
            ssthresh = max(cwnd // 2, 2)
            cwnd = ssthresh                                  # fast recovery: continue from half
        elif cwnd < ssthresh:
            cwnd = min(cwnd * 2, ssthresh)                   # slow start: double per round trip
        else:
            cwnd += 1                                        # congestion avoidance: +1 per round trip
    return trace


trace = reno(rounds=16, ssthresh=8, events={7: "dupack", 12: "timeout"})
assert trace == [1, 2, 4, 8, 9, 10, 11, 12, 6, 7, 8, 9, 10, 1, 2, 4]
#               slow start | avoidance (+1)   | halved | +1 ...      | timeout: 1, then slow start up to ssthresh 5
```

Round 7 (`cwnd` 12) sees three duplicate ACKs: `ssthresh` and `cwnd` become 6. Round 12 (`cwnd` 10) times out:
`ssthresh` becomes 5 and `cwnd` 1, and slow start doubles back toward 5. (Real Reno sets `cwnd = ssthresh + 3` during
fast recovery to account for the three segments that left the network; the simplified trace above skips that
inflation.)

### Why AIMD is fair

Two flows sharing a link both add one segment per round trip, so the *difference* between them stays the same;
both halve on loss, so the difference halves. Repeated cycles push them toward equal shares:

```python
a, b, capacity = 30.0, 2.0, 40.0
for _ in range(200):
    if a + b > capacity:
        a, b = a / 2, b / 2                                  # both see loss and halve
    else:
        a, b = a + 1, b + 1                                  # additive increase
assert abs(a - b) < 1                                        # started 28 apart, now nearly equal
```

### Variants

| Algorithm | Idea | Where |
|---|---|---|
| Tahoe | Any loss: `cwnd` = 1, slow start | Historical |
| Reno / NewReno | Three dup ACKs: halve and fast-recover; timeout: back to 1 | The textbook model |
| CUBIC | Window grows as a cubic function of time since the last loss, so it ramps fast on high-bandwidth, long-RTT paths | Default in Linux, Windows and macOS |
| BBR | Estimates bottleneck bandwidth and minimum RTT and paces to them instead of waiting for loss | Google's servers, YouTube |

**ECN** (explicit congestion notification) lets routers mark packets instead of dropping them, so senders slow down
without losing data. **Bufferbloat**: oversized router buffers delay the loss signal, so loss-based algorithms fill the
queue and latency soars; BBR and active queue management (CoDel) address it.

## Interview Questions

### Q: Slow start, congestion avoidance and ssthresh.

Slow start begins with a small window (a few segments; 10 on modern Linux) and doubles it every round trip, adding
one segment per ACK, to find available capacity quickly. When `cwnd` reaches `ssthresh`, TCP switches to congestion
avoidance and adds roughly one segment per round trip, probing gently. `ssthresh` is set to half the window whenever
loss is detected, remembering where trouble started.

*Follow-ups:* why is it called "slow" start when it grows exponentially (compared with sending a whole window at once,
which early TCP did and which caused congestion collapse in 1986).

### Q: Fast retransmit and fast recovery: what do three duplicate ACKs mean?

A duplicate ACK means the receiver got a segment after a gap and is still waiting for the missing one. Three in a row
strongly suggest that one segment was lost while later ones arrived, so the network is still delivering. TCP resends
the missing segment immediately (fast retransmit) instead of waiting for the timer, halves the window and continues in
congestion avoidance (fast recovery), avoiding a fall back to slow start.

*Follow-ups:* why three and not one (packets can be reordered in the network; one or two duplicates are often just
reordering).

### Q: What is AIMD, and why is it fair?

Additive increase, multiplicative decrease: grow the window by a constant per round trip, cut it by a factor (half)
on congestion. Additive increase keeps the gap between two flows constant, multiplicative decrease shrinks it, so over
repeated cycles flows sharing a bottleneck converge to equal shares while keeping the link close to full.

*Follow-ups:* is TCP fair between flows with different RTTs (no; shorter-RTT flows grow faster and get more bandwidth).

### Q: Reno vs CUBIC vs BBR, in one line each.

Reno: AIMD with fast retransmit and fast recovery; halves on three duplicate ACKs, resets on timeout. CUBIC: grows the
window as a cubic function of time since the last loss, so it reclaims bandwidth quickly on fast long-distance links;
the default on Linux. BBR: models the bottleneck bandwidth and round-trip time and paces sending to match them, rather
than treating loss as the main signal.

*Follow-ups:* why can BBR be unfair to CUBIC (it does not back off on loss the same way, so it can take more than its
share in shallow buffers).

## Gotchas

* Flow control (receiver window) and congestion control (congestion window) are different; the sender uses the
  minimum.
* A timeout and three duplicate ACKs are handled differently in Reno; Tahoe treats them the same.
* On wireless links, loss often means interference rather than congestion, which loss-based algorithms misread.

## Where I Used It

Not used in a project yet.

## Related

* [Computer Networks index](README.md)
* Previous: [TCP and UDP](05_TCP_and_UDP.md)
* Next: [DNS](07_DNS.md)

## Sources

Kurose and Ross, *Computer Networking: A Top-Down Approach* (8th ed.), ch. 3.6-3.7 (principles of congestion
control, TCP congestion control, fairness, ECN). RFC 5681 (TCP congestion control), RFC 6582 (NewReno), RFC 9438
(CUBIC), Cardwell et al., "BBR: Congestion-Based Congestion Control" (ACM Queue, 2016).
