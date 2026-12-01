# Case Study: Movie Ticket Booking

**Subject:** Low-Level Design and Machine Coding · **Status:** Draft · **Asked by:** product

## One-Minute Answer

The core of a BookMyShow-style system is **seat inventory per show** and preventing **double booking** when many users
pick seats at once. Entities: `Movie`, `Theatre`, `Screen` (seat layout), `Show` (movie + screen + time), `Seat` (row,
number, category, price), `Booking`. The flow is **hold → pay → confirm**: selecting seats places a **temporary hold**
with an expiry (say 5 minutes) so others cannot take them during payment; a successful payment converts the hold to a
confirmed booking; a failed payment or a timeout **releases** the seats. Holding must be **atomic** for all requested seats
(all or nothing), done with a lock per show, an atomic `putIfAbsent` per seat with rollback, or in a database with a
unique constraint or conditional update. Pricing per seat category and payment providers are strategies.

## Core Idea

```mermaid
stateDiagram-v2
    [*] --> Available
    Available --> Held : hold(seats) by user, expires in 5 min
    Held --> Booked : payment succeeded before expiry
    Held --> Available : payment failed / cancelled / hold expired
    Booked --> Available : cancellation (refund policy)
```

## Details

### Java solution

```java
import java.util.*;
import java.util.function.LongSupplier;

enum SeatStatus { AVAILABLE, HELD, BOOKED }
record Seat(String id, String category, long pricePaise) {}
record Hold(String id, String user, Set<String> seats, long expiresAt) {}

final class Show {
    final String id;
    final Map<String, Seat> seats = new LinkedHashMap<>();
    private final Map<String, SeatStatus> status = new HashMap<>();
    private final Map<String, String> heldBy = new HashMap<>();             // seat -> hold id
    private final Map<String, Hold> holds = new HashMap<>();
    private final LongSupplier clock;
    private int nextHold = 1;

    Show(String id, List<Seat> layout, LongSupplier clock) {
        this.id = id; this.clock = clock;
        for (Seat s : layout) { seats.put(s.id(), s); status.put(s.id(), SeatStatus.AVAILABLE); }
    }

    synchronized Hold hold(String user, Set<String> wanted, long holdSeconds) {   // all or nothing, under one lock
        expireHolds();
        for (String seat : wanted)
            if (status.get(seat) != SeatStatus.AVAILABLE) throw new IllegalStateException("seat " + seat + " not available");
        Hold h = new Hold("H" + nextHold++, user, Set.copyOf(wanted), clock.getAsLong() + holdSeconds);
        for (String seat : wanted) { status.put(seat, SeatStatus.HELD); heldBy.put(seat, h.id()); }
        holds.put(h.id(), h);
        return h;
    }

    synchronized long confirm(String holdId, boolean paymentOk) {
        expireHolds();
        Hold h = holds.remove(holdId);
        if (h == null) throw new IllegalStateException("hold expired or unknown");
        for (String seat : h.seats()) {
            status.put(seat, paymentOk ? SeatStatus.BOOKED : SeatStatus.AVAILABLE);
            heldBy.remove(seat);
        }
        if (!paymentOk) return 0;
        return h.seats().stream().mapToLong(s -> seats.get(s).pricePaise()).sum();
    }

    synchronized SeatStatus status(String seat) { expireHolds(); return status.get(seat); }

    private void expireHolds() {
        long now = clock.getAsLong();
        holds.values().removeIf(h -> {
            if (h.expiresAt() > now) return false;
            h.seats().forEach(s -> { status.put(s, SeatStatus.AVAILABLE); heldBy.remove(s); });
            return true;
        });
    }
}

class Main {
    public static void main(String[] args) throws Exception {
        long[] now = {0};
        List<Seat> layout = List.of(new Seat("A1", "gold", 300_00), new Seat("A2", "gold", 300_00), new Seat("B1", "silver", 180_00));
        Show show = new Show("S1", layout, () -> now[0]);

        Hold asha = show.hold("asha", Set.of("A1", "A2"), 300);
        try { show.hold("ravi", Set.of("A2", "B1"), 300); assert false; } catch (IllegalStateException expected) { }
        assert show.status("B1") == SeatStatus.AVAILABLE;            // all-or-nothing: B1 was not taken by the failed hold

        assert show.confirm(asha.id(), true) == 600_00;
        assert show.status("A1") == SeatStatus.BOOKED;

        Hold ravi = show.hold("ravi", Set.of("B1"), 300);
        now[0] = 301;                                                  // ravi took too long to pay
        assert show.status("B1") == SeatStatus.AVAILABLE;
        try { show.confirm(ravi.id(), true); assert false; } catch (IllegalStateException expected) { }

        // Many users race for the same seat: exactly one hold succeeds.
        Show premiere = new Show("S2", List.of(new Seat("C1", "gold", 300_00)), () -> 0);
        List<Thread> users = new ArrayList<>();
        List<String> winners = Collections.synchronizedList(new ArrayList<>());
        for (int i = 0; i < 20; i++) {
            String user = "user" + i;
            users.add(new Thread(() -> {
                try { premiere.hold(user, Set.of("C1"), 300); winners.add(user); } catch (IllegalStateException lost) { }
            }));
        }
        for (Thread t : users) t.start();
        for (Thread t : users) t.join();
        assert winners.size() == 1;
    }
}
```

### Design notes

* **Entities:** City → Theatre → Screen (seat layout) → Show (time, prices) → ShowSeat (status per show) → Booking and
  Payment. Seat status belongs to the *show*, not the physical seat.
* **Holds:** a temporary, expiring reservation separates "chosen" from "paid", so payment latency does not cause double
  booking or permanently locked seats.
* **Atomicity:** a lock per show (as above) is simplest; at scale, a database transaction with `UPDATE show_seats SET
  status = 'HELD', hold_id = ? WHERE show_id = ? AND seat_id IN (...) AND status = 'AVAILABLE'` and a check that the
  updated row count equals the number of seats, or a Redis `SET seat NX EX 300` per seat with rollback on partial failure.
* **Expiry:** lazy (checked on access, as here) plus a background sweeper; or Redis key expiry.
* **Variations:** pricing by category, time and demand (Strategy), payment providers (Strategy plus Adapter),
  notifications on confirmation (Observer), idempotent payment callbacks.

## Interview Questions

### Q: What are the requirements and core entities?

Browse movies and shows by city and time, view a show's seat map, select seats, pay, receive a booking, and cancel within
policy. Entities: Movie, Theatre, Screen, Show, Seat and per-show seat status, Hold, Booking, Payment, User. The crucial
non-functional requirement is that two users can never book the same seat.

*Follow-ups:* where does seat status live (per show: the same physical seat is free for the 6 pm show and booked for 9 pm).

### Q: Walk through booking seats.

The user selects seats; the system atomically checks they are all available and marks them held with an expiry under the
user's hold id, or fails without holding any. The user pays; on success the held seats become booked and a booking record
is created; on failure or cancellation they return to available. If the hold expires before payment, a sweeper or the
next access releases the seats and a late confirmation is rejected.

*Follow-ups:* what if payment succeeds but the hold just expired (refund automatically, or extend the hold while payment is
in flight; never book seats someone else now holds).

### Q: Which parts are likely to change, and which pattern handles them?

Pricing (weekday, weekend, premium seats, surge) as a Strategy; payment gateways behind an interface (Strategy and Adapter
for vendor SDKs); confirmation emails and SMS as Observers of booking events; seat status transitions as a small state
machine.

*Follow-ups:* how would you add "convenience fee" (a pricing decorator around the base pricing strategy).

### Q: How do you prevent double booking under concurrency?

Make the check-and-hold atomic: a lock per show in a single process; in a database, a conditional update that only
changes rows still available and verifies the count, or a unique constraint on (show, seat) in a holds table; in Redis,
`SET NX` with expiry per seat and release of partial holds. Choose holds with timeouts so abandoned carts free seats.

*Follow-ups:* optimistic vs pessimistic locking here (optimistic version checks suit low contention; a hot premiere
favours short pessimistic holds).

## Gotchas

* Check-then-set without atomicity double-books under load.
* Holding seats without expiry leaves them locked forever when users abandon payment.
* Partial holds (2 of 3 seats) confuse users; all or nothing.
* Payment callbacks arrive more than once; make confirmation idempotent.

## Where I Used It

Not used in a project yet. [ledger-engine](https://github.com/Surge77/ledger-engine) solves the same
check-and-update-atomically problem for money: row locks, idempotency keys and transactions.

## Related

* [LLD index](../README.md)
* [DBMS: Concurrency Control](../../DBMS/06_Concurrency_Control.md)
* [System Design: Reliability](../../System_Design/08_Reliability_and_Rate_Limiting.md) for idempotency.

## Sources

Gamma et al., *Design Patterns* (1994): Strategy, Observer, State. Brian Goetz et al., *Java Concurrency in Practice*,
ch. 2 (compound actions and locking). Redis documentation, "SET" (`NX` and `EX` options, distributed locks).
