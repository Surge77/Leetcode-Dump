# Case Study: Snake and Ladder

**Subject:** Low-Level Design and Machine Coding · **Status:** Draft · **Asked by:** service

## One-Minute Answer

A classic warm-up machine-coding problem that tests clean modelling more than algorithms. Entities: a `Board` (size and
a map of **jumps**: snake heads to tails, ladder bottoms to tops, validated so no cell is both a start and an end of
different jumps and no jump touches the last cell), `Player` (name, position), a `Dice` behind an interface (so tests can
inject **deterministic rolls**, and variants can use two dice), and a `Game` that keeps players in a **queue**, takes
turns, applies the move, follows jumps (repeatedly, in case a ladder lands on another jump), enforces the **exact roll to
finish** rule, and declares the winner. Keep game rules (extra turn on a six, three sixes forfeit) as pluggable rules
rather than conditionals sprinkled through `play`.

## Core Idea

```text
turn:  player = queue.poll()
       roll   = dice.roll()
       target = position + roll
       if target > size: stay (exact roll needed)
       else: position = board.resolve(target)       // follow snakes and ladders
       if position == size: winner
       else queue.add(player)
```

## Details

### Java solution

```java
import java.util.*;

interface Dice { int roll(); }
final class ScriptedDice implements Dice {                       // deterministic for tests
    private final Iterator<Integer> rolls;
    ScriptedDice(List<Integer> rolls) { this.rolls = rolls.iterator(); }
    public int roll() { return rolls.next(); }
}
final class RandomDice implements Dice {
    private final Random rng; RandomDice(long seed) { rng = new Random(seed); }
    public int roll() { return rng.nextInt(6) + 1; }
}

final class Board {
    final int size;
    private final Map<Integer, Integer> jumps = new HashMap<>();
    Board(int size, Map<Integer, Integer> snakes, Map<Integer, Integer> ladders) {
        this.size = size;
        snakes.forEach((head, tail) -> { if (tail >= head) throw new IllegalArgumentException("snake must go down"); add(head, tail); });
        ladders.forEach((bottom, top) -> { if (top <= bottom) throw new IllegalArgumentException("ladder must go up"); add(bottom, top); });
    }
    private void add(int from, int to) {
        if (from >= size || to < 1 || to > size || jumps.containsKey(from)) throw new IllegalArgumentException("bad jump " + from + "->" + to);
        jumps.put(from, to);
    }
    int resolve(int cell) {
        int hops = 0;
        while (jumps.containsKey(cell)) {                          // a ladder may land on a snake head
            cell = jumps.get(cell);
            if (++hops > jumps.size()) throw new IllegalStateException("jump cycle");
        }
        return cell;
    }
}

final class Game {
    private final Board board; private final Dice dice;
    private final Deque<String> turnOrder = new ArrayDeque<>();
    final Map<String, Integer> positions = new LinkedHashMap<>();
    final List<String> log = new ArrayList<>();
    Game(Board board, Dice dice, List<String> players) {
        this.board = board; this.dice = dice;
        for (String p : players) { turnOrder.add(p); positions.put(p, 0); }
    }
    String play(int maxTurns) {
        for (int t = 0; t < maxTurns; t++) {
            String p = turnOrder.poll();
            int roll = dice.roll(), from = positions.get(p), target = from + roll;
            int to = target > board.size ? from : board.resolve(target);   // exact roll to finish
            positions.put(p, to);
            log.add(p + ":" + from + "->" + to);
            if (to == board.size) return p;
            turnOrder.add(p);
        }
        return null;
    }
}

class Main {
    public static void main(String[] args) {
        Board board = new Board(20, Map.of(17, 4, 14, 8), Map.of(3, 12, 9, 17));
        assert board.resolve(3) == 12 && board.resolve(9) == 4;          // ladder 9->17 lands on snake 17->4
        assert board.resolve(5) == 5;

        Game g = new Game(board, new ScriptedDice(List.of(3, 2, 6, 5, 2, 6)), List.of("asha", "ravi"));
        String winner = g.play(10);
        assert g.log.equals(List.of("asha:0->12", "ravi:0->2", "asha:12->18", "ravi:2->7", "asha:18->20"));
        assert "asha".equals(winner);

        Game exact = new Game(new Board(10, Map.of(), Map.of()), new ScriptedDice(List.of(6, 6, 4)), List.of("solo"));
        assert exact.play(3).equals("solo") && exact.log.equals(List.of("solo:0->6", "solo:6->6", "solo:6->10"));   // 6+6 overshoots

        try { new Board(20, Map.of(5, 9), Map.of()); assert false; } catch (IllegalArgumentException expected) { }
        assert new Game(board, new RandomDice(42), List.of("a", "b", "c")).play(1_000) != null;   // a random game finishes
    }
}
```

### Design notes

* **Board validation** catches impossible inputs early: snakes going up, ladders going down, jumps off the board, two
  jumps from one cell, a jump on the final cell, and cycles.
* **Dice behind an interface** makes the game testable and supports variants (two dice, a loaded die for testing).
* **Rules as strategies:** "exact roll to finish", "six gives another turn", "three sixes forfeit the turn" can each be a
  rule object consulted by the game, so variants do not edit `play`.
* **Turn order** with a queue handles any number of players; removing finished players supports "play until all but one
  finish".

## Interview Questions

### Q: What are the requirements and core entities?

A configurable board size with snakes and ladders, two or more players taking turns, a die, movement with snakes and
ladders applied, an exact roll needed to reach the last cell, and a winner. Entities: Game, Board (jumps), Player, Dice,
plus Snake and Ladder as data or a single Jump type with a start and an end.

*Follow-ups:* separate Snake and Ladder classes or one Jump (one Jump map is simpler; validation differs only by
direction).

### Q: Walk through one turn.

Take the next player from the queue, roll the die, compute the target cell; if it overshoots the last cell the player
stays; otherwise follow jumps from the target until reaching a plain cell; record the new position; if it is the last
cell, that player wins, else they go back to the end of the queue.

*Follow-ups:* how do you avoid infinite loops in jumps (validate the board for cycles, and bound the resolution loop).

### Q: Which parts are likely to change, and which pattern handles them?

Dice type (one die, two dice, crooked die for tests) as a Strategy behind `Dice`; turn rules (extra turn on six, three
sixes) as rule strategies or a Chain of Responsibility; board creation (random, from a file, predefined levels) as a
Factory or Builder; game events (player moved, bitten, climbed, won) published to Observers for a UI or log.

*Follow-ups:* how would you test it (inject scripted dice and assert the exact sequence of moves, as in the code).

## Gotchas

* Using `Random` directly in the game makes tests non-deterministic.
* Forgetting chained jumps (a ladder ending on a snake head).
* Allowing a snake on the last cell or a ladder from cell 0 creates unwinnable or trivial games.

## Where I Used It

Not used in a project yet.

## Related

* [LLD index](../README.md)
* [Behavioral Patterns](../03_Behavioral_Patterns.md) for Strategy and Chain of Responsibility.
* [Software Engineering: Testing](../../Software_Engineering/03_Testing.md) for deterministic test doubles.

## Sources

Gamma et al., *Design Patterns* (1994): Strategy, Observer, Builder. Kent Beck, *Test-Driven Development: By Example*
(testing with controlled collaborators).
