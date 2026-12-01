# Case Study: Parking Lot

**Subject:** Low-Level Design and Machine Coding · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Model a multi-floor lot with slots of different sizes. Entities: `ParkingLot` (the service and entry point), `Floor`,
`Slot` (size, occupied by which vehicle), `Vehicle` (type → required size), `Ticket` (slot, vehicle, entry time). Core
operations: **park** (find a free slot that fits, mark it, issue a ticket), **unpark** (free the slot, compute the fee
from the duration), and **availability** per size. What varies goes behind interfaces: the **fee strategy** (flat,
hourly, per vehicle type) and the **slot-allocation strategy** (first free, nearest to the entrance). Inject the clock
so fees are testable. Mention extensions: larger slots accepting smaller vehicles, per-floor locks or atomic
compare-and-set for concurrent entries, and Observer events for display boards.

## Core Idea

```mermaid
classDiagram
    ParkingLot "1" --> "*" Floor
    Floor "1" --> "*" Slot
    ParkingLot --> FeeStrategy
    ParkingLot --> Ticket : issues
    Ticket --> Slot
    Ticket --> Vehicle
    class FeeStrategy { <<interface>> }
    FeeStrategy <|.. HourlyFee
```

## Details

### Java solution

```java
import java.util.*;
import java.util.function.LongSupplier;

enum Size { SMALL, MEDIUM, LARGE }
enum VehicleType {
    BIKE(Size.SMALL), CAR(Size.MEDIUM), TRUCK(Size.LARGE);
    final Size size;
    VehicleType(Size size) { this.size = size; }
}
record Vehicle(String plate, VehicleType type) {}
final class Slot {
    final String id; final Size size; Vehicle parked;
    Slot(String id, Size size) { this.id = id; this.size = size; }
    boolean free() { return parked == null; }
}
record Ticket(String id, Slot slot, Vehicle vehicle, long entryMinute) {}
interface FeeStrategy { long fee(VehicleType type, long minutes); }
final class HourlyFee implements FeeStrategy {
    private final Map<VehicleType, Long> ratePerHour;
    HourlyFee(Map<VehicleType, Long> ratePerHour) { this.ratePerHour = ratePerHour; }
    public long fee(VehicleType t, long minutes) { return Math.max(1, (minutes + 59) / 60) * ratePerHour.get(t); }   // round up
}

final class ParkingLot {
    private final List<List<Slot>> floors;
    private final FeeStrategy fees;
    private final LongSupplier clock;                                   // injected: tests control time
    private final Map<String, Ticket> active = new HashMap<>();
    private int nextTicket = 1;

    ParkingLot(List<List<Slot>> floors, FeeStrategy fees, LongSupplier clock) { this.floors = floors; this.fees = fees; this.clock = clock; }

    synchronized Ticket park(Vehicle v) {                               // one lock: simplest correct answer
        for (List<Slot> floor : floors)
            for (Slot s : floor)
                if (s.free() && s.size == v.type().size) {
                    s.parked = v;
                    Ticket t = new Ticket("T" + nextTicket++, s, v, clock.getAsLong());
                    active.put(t.id(), t);
                    return t;
                }
        throw new IllegalStateException("no free " + v.type().size + " slot");
    }

    synchronized long unpark(String ticketId) {
        Ticket t = active.remove(ticketId);
        if (t == null) throw new IllegalArgumentException("unknown ticket " + ticketId);
        t.slot().parked = null;
        return fees.fee(t.vehicle().type(), clock.getAsLong() - t.entryMinute());
    }

    synchronized long freeSlots(Size size) {
        return floors.stream().flatMap(List::stream).filter(s -> s.size == size && s.free()).count();
    }
}

class Main {
    public static void main(String[] args) {
        long[] now = {0};
        List<List<Slot>> floors = List.of(
            List.of(new Slot("F0-1", Size.SMALL), new Slot("F0-2", Size.MEDIUM)),
            List.of(new Slot("F1-1", Size.MEDIUM), new Slot("F1-2", Size.LARGE)));
        ParkingLot lot = new ParkingLot(floors,
            new HourlyFee(Map.of(VehicleType.BIKE, 10L, VehicleType.CAR, 40L, VehicleType.TRUCK, 100L)), () -> now[0]);

        Ticket car1 = lot.park(new Vehicle("MH12AB1234", VehicleType.CAR));
        Ticket car2 = lot.park(new Vehicle("MH14XY0001", VehicleType.CAR));
        assert car1.slot().id.equals("F0-2") && car2.slot().id.equals("F1-1");   // first fit, floor by floor
        assert lot.freeSlots(Size.MEDIUM) == 0;
        try { lot.park(new Vehicle("KA01", VehicleType.CAR)); assert false; } catch (IllegalStateException expected) { }

        now[0] = 125;                                                    // 2 h 5 min later
        assert lot.unpark(car1.id()) == 120;                            // 3 started hours x 40
        assert lot.freeSlots(Size.MEDIUM) == 1;
        try { lot.unpark(car1.id()); assert false; } catch (IllegalArgumentException expected) { }   // ticket reused
    }
}
```

### Python solution (original)

Requirements: multiple floors; slot sizes (bike, car, truck); park → ticket; unpark → fee by duration; show free slots per type.

```python
import itertools
import math
from dataclasses import dataclass, field
from enum import Enum


class Size(Enum):
    BIKE = 1
    CAR = 2
    TRUCK = 3


class ParkingFull(Exception):
    pass


@dataclass
class Slot:
    floor: int
    number: int
    size: Size
    vehicle: str | None = None


@dataclass
class Ticket:
    id: int
    plate: str
    slot: Slot
    entered_at: float


class HourlyPricing:  # strategy: swap in a different pricing rule without touching ParkingLot
    RATES = {Size.BIKE: 10, Size.CAR: 20, Size.TRUCK: 40}

    def fee(self, size, hours):
        return self.RATES[size] * max(1, math.ceil(hours))


@dataclass
class ParkingLot:
    slots: list
    pricing: HourlyPricing = field(default_factory=HourlyPricing)
    tickets: dict = field(default_factory=dict)
    _ids: itertools.count = field(default_factory=lambda: itertools.count(1))

    def park(self, plate, size, now):
        slot = next((s for s in self.slots if s.vehicle is None and s.size == size), None)
        if slot is None:
            raise ParkingFull(f"no free {size.name} slot")
        slot.vehicle = plate
        ticket = Ticket(next(self._ids), plate, slot, now)
        self.tickets[ticket.id] = ticket
        return ticket

    def unpark(self, ticket_id, now):
        ticket = self.tickets.pop(ticket_id)
        ticket.slot.vehicle = None
        return self.pricing.fee(ticket.slot.size, (now - ticket.entered_at) / 3600)

    def free(self):
        return {size: sum(1 for s in self.slots if s.vehicle is None and s.size == size) for size in Size}


lot = ParkingLot([Slot(1, 1, Size.CAR), Slot(1, 2, Size.BIKE), Slot(2, 1, Size.CAR)])
t = lot.park("KA01", Size.CAR, now=0)
assert lot.free()[Size.CAR] == 1
assert lot.unpark(t.id, now=2.5 * 3600) == 60  # 3 started hours × 20
```

Extensions to discuss: a slot-finding strategy (nearest to the entrance; a min-heap per size instead of a linear scan), larger slots accepting smaller vehicles, concurrency (two cars racing for one slot → a lock per floor, or an atomic compare-and-set on the slot), and events for display boards (Observer).

## Interview Questions

### Q: What are the requirements and core entities?

Park and unpark vehicles of different types in slots of matching size across floors, issue tickets, compute fees by
duration and type, and report free slots. Entities: ParkingLot (coordinator), Floor, Slot, Vehicle with a type, Ticket,
and a FeeStrategy. Out of scope unless asked: payments, reservations, entry gates hardware.

*Follow-ups:* what would you ask first (vehicle and slot types, whether larger slots can take smaller vehicles, the
pricing model, and expected concurrency).

### Q: Walk through the park and unpark flows.

Park: look up the vehicle's required size, find a free slot with the allocation strategy, mark it occupied, create a
ticket with the entry time, store it as active, return it. Unpark: find the active ticket (error if unknown or already
used), free its slot, compute the fee from the elapsed time with the fee strategy, close the ticket and return the fee.

*Follow-ups:* how do you make slot search faster than a scan (a free-slot set or min-heap per size, keyed by distance from
the entrance).

### Q: Which parts are likely to change, and which pattern handles them?

Pricing (weekend rates, first hour free, monthly passes) behind a Strategy; slot allocation (nearest, spread across
floors, EV charging slots) behind another Strategy; vehicle creation from a type behind a Factory; displays and
notifications as Observers of slot changes. New requirements then add classes instead of editing the lot.

*Follow-ups:* how do you support "a car may use a large slot if no medium slot is free" (an allocation strategy that
tries sizes in order of preference).

### Q: How would you handle concurrency?

Two cars at different gates must not get the same slot. The simplest correct answer is one lock around park and
unpark. For more throughput, lock per floor or per size pool, or claim slots with an atomic compare-and-set on the slot's
occupant, retrying on failure. In a distributed system, the database row for the slot is the lock (a conditional update).

*Follow-ups:* what about a crash after marking the slot but before printing the ticket (persist the ticket in the same
transaction as the slot change).

## Gotchas

* Fees computed from `System.currentTimeMillis()` inside the class cannot be tested; inject a clock.
* Rounding rules (started hour vs exact minutes) must be stated, then tested.
* A god class that knows pricing, allocation, display and payments fails the "small classes" signal.

## Where I Used It

Not used in a project yet.

## Related

* [LLD index](../README.md)
* [Behavioral Patterns](../03_Behavioral_Patterns.md) for Strategy and Observer.

## Sources

Gamma, Helm, Johnson and Vlissides, *Design Patterns* (1994): Strategy, Factory Method, Observer. Brian Goetz et al.,
*Java Concurrency in Practice*, ch. 2 (locking for check-then-act races). The Python version is this repository's
original solution, kept unchanged.
