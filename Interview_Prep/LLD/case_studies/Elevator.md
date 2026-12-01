# Case Study: Elevator System

**Subject:** Low-Level Design and Machine Coding · **Status:** Draft · **Asked by:** product

## One-Minute Answer

Model one or more elevators serving floors. Each `Elevator` has a current floor, a **direction state** (idle, moving
up, moving down) and pending stops. Requests come from inside (a destination floor) and from hall buttons (a floor plus
a direction). A **dispatcher** assigns each hall request to the best elevator (a **strategy**: nearest idle car, or the
nearest car already moving toward the floor in the same direction). Each car serves stops with the **elevator (SCAN /
LOOK) algorithm**: keep moving in the current direction while there are stops ahead, then reverse, which avoids the
starvation that "nearest stop first" causes. Simulate time in discrete **steps** so behaviour is testable. Extensions:
capacity and weight limits, door states, maintenance mode, peak-hour strategies, and concurrency for requests arriving
while the car moves.

## Core Idea

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> MovingUp : stop above
    Idle --> MovingDown : stop below
    MovingUp --> MovingUp : more stops above
    MovingUp --> MovingDown : none above, some below
    MovingDown --> MovingUp : none below, some above
    MovingUp --> Idle : no stops left
    MovingDown --> Idle : no stops left
```

## Details

### Java solution

```java
import java.util.*;

enum Direction { UP, DOWN, IDLE }

final class Elevator {
    final String id;
    int floor;
    Direction direction = Direction.IDLE;
    private final TreeSet<Integer> stops = new TreeSet<>();
    final List<Integer> served = new ArrayList<>();

    Elevator(String id, int floor) { this.id = id; this.floor = floor; }

    void addStop(int f) { if (f != floor || direction != Direction.IDLE) stops.add(f); }
    boolean busy() { return !stops.isEmpty(); }

    void step() {                                         // one tick: move one floor or open doors
        if (stops.isEmpty()) { direction = Direction.IDLE; return; }
        if (direction == Direction.IDLE) direction = stops.first() > floor ? Direction.UP : Direction.DOWN;
        if (direction == Direction.UP && stops.ceiling(floor) == null) direction = Direction.DOWN;   // LOOK: reverse
        if (direction == Direction.DOWN && stops.floor(floor) == null) direction = Direction.UP;
        floor += direction == Direction.UP ? 1 : -1;
        if (stops.remove(floor)) served.add(floor);
        if (stops.isEmpty()) direction = Direction.IDLE;
    }

    int cost(int target, Direction wanted) {              // used by the dispatcher
        int distance = Math.abs(floor - target);
        if (direction == Direction.IDLE) return distance;
        boolean onTheWay = (direction == Direction.UP && target >= floor && wanted == Direction.UP)
                        || (direction == Direction.DOWN && target <= floor && wanted == Direction.DOWN);
        return onTheWay ? distance : distance + 100;      // penalize cars that must turn around first
    }
}

interface DispatchStrategy { Elevator choose(List<Elevator> cars, int floor, Direction wanted); }
final class LowestCost implements DispatchStrategy {
    public Elevator choose(List<Elevator> cars, int floor, Direction wanted) {
        return cars.stream().min(Comparator.comparingInt((Elevator e) -> e.cost(floor, wanted)).thenComparing(e -> e.id)).orElseThrow();
    }
}

final class ElevatorSystem {
    final List<Elevator> cars;
    private final DispatchStrategy strategy;
    ElevatorSystem(List<Elevator> cars, DispatchStrategy strategy) { this.cars = cars; this.strategy = strategy; }
    Elevator hallCall(int floor, Direction wanted) { Elevator e = strategy.choose(cars, floor, wanted); e.addStop(floor); return e; }
    void carCall(Elevator e, int floor) { e.addStop(floor); }
    void run(int ticks) { for (int i = 0; i < ticks; i++) cars.forEach(Elevator::step); }
}

class Main {
    public static void main(String[] args) {
        // LOOK ordering in a single car: going up from 5, it serves 7 and 9 before turning back for 2.
        Elevator e = new Elevator("A", 5);
        e.addStop(7); e.addStop(2); e.addStop(9);
        e.direction = Direction.UP;
        for (int i = 0; i < 20; i++) e.step();
        assert e.served.equals(List.of(7, 9, 2)) && e.direction == Direction.IDLE;

        // Dispatching: the idle car nearest to the caller is chosen.
        Elevator a = new Elevator("A", 0), b = new Elevator("B", 10);
        ElevatorSystem sys = new ElevatorSystem(List.of(a, b), new LowestCost());
        assert sys.hallCall(8, Direction.DOWN) == b;
        assert sys.hallCall(1, Direction.UP) == a;

        // A car already moving up toward the caller beats a closer car that would have to turn around.
        Elevator up = new Elevator("U", 2), down = new Elevator("D", 6);
        up.addStop(9); up.direction = Direction.UP;
        down.addStop(0); down.direction = Direction.DOWN;
        ElevatorSystem sys2 = new ElevatorSystem(List.of(up, down), new LowestCost());
        assert sys2.hallCall(5, Direction.UP) == up;

        sys.run(15);
        assert a.served.equals(List.of(1)) && b.served.equals(List.of(8)) && !a.busy() && !b.busy();
    }
}
```

### Design notes

* **Entities:** `ElevatorSystem` (facade and dispatcher owner), `Elevator` (state, stops, step), `Request` (hall or car),
  `DispatchStrategy`, plus `Door` and `Display` if asked.
* **Scheduling:** first-come-first-served makes cars zig-zag; nearest-stop-first starves far floors; SCAN/LOOK (the disk
  scheduling algorithms) serve everything in one direction before reversing.
* **State:** direction (and door open/closed, maintenance) decides which operations are valid; the State pattern fits
  if behaviour per state grows.
* **Time:** a discrete `step()` keeps the simulation deterministic; a real controller would be event-driven.
* **Concurrency:** requests arrive from many threads while cars move; guard each car's stop set (a lock or a concurrent
  sorted set) and let the dispatcher read a consistent snapshot.

## Interview Questions

### Q: What are the requirements and core entities?

Handle hall calls (floor and direction) and car calls (destination), move cars between floors, open doors at stops,
show each car's floor and direction, and assign hall calls to the best car among several. Entities: ElevatorSystem,
Elevator, Request, Direction/State, DispatchStrategy, and optionally Door, Display and Button. Clarify floors, car count,
capacity, and whether to optimize wait time or energy.

*Follow-ups:* what is out of scope (hardware control, emergency handling, unless asked).

### Q: Walk through how a car decides where to go next.

It keeps a sorted set of stops. If idle, it takes the direction of the requested stop. While moving, it continues in the
same direction as long as stops remain ahead (LOOK), stopping at each on the way; when none remain ahead, it reverses if
stops remain behind, otherwise it becomes idle. This bounds every request's wait and avoids starvation.

*Follow-ups:* why not serve the nearest stop first (requests far away can be postponed indefinitely while new nearby
ones keep arriving).

### Q: Which parts are likely to change, and which pattern handles them?

The dispatch policy (nearest car, least busy, zoning floors to cars, peak-hour modes) is a Strategy. Car behaviour that
depends on its mode (idle, moving, doors open, maintenance) suits the State pattern. Displays and logs observe car
events (Observer). Requests can be Commands queued for processing.

*Follow-ups:* how would you add a "VIP express" mode (a new dispatch strategy or a car state, without editing existing
ones).

### Q: How would you handle concurrency and failures?

Button presses arrive concurrently with car movement: each car owns its stop set guarded by a lock (or a concurrent
structure), and the dispatcher assigns under a lock or with an atomic claim so one call is not given to two cars. If a car
goes into maintenance or fails, its pending hall calls are reassigned to other cars.

*Follow-ups:* how do you test it (a deterministic simulation with injected time and scripted requests).

## Gotchas

* Adding a stop at the current floor while idle should open the doors, not enqueue a no-op trip.
* Hall calls need the direction, or a car going up picks up someone going down.
* A huge `if/else` on direction in every method signals a missing State abstraction.

## Where I Used It

Not used in a project yet.

## Related

* [LLD index](../README.md)
* [Behavioral Patterns](../03_Behavioral_Patterns.md) for State and Strategy.
* [OS: File Systems and Disk Scheduling](../../OS/10_File_Systems_and_Disk.md) for SCAN and LOOK.

## Sources

Gamma et al., *Design Patterns* (1994): State, Strategy, Observer. Silberschatz, Galvin and Gagne, *Operating System
Concepts* (10th ed.), ch. 11 (SCAN and LOOK scheduling, the same algorithms used for elevators).
