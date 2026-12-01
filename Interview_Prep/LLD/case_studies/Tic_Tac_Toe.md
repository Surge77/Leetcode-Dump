# Case Study: Tic-Tac-Toe (N x N)

**Subject:** Low-Level Design and Machine Coding · **Status:** Draft · **Asked by:** both

## One-Minute Answer

Generalize to an N x N board with two (or more) players. Entities: `Board` (cells), `Player` (name, symbol, and how it
chooses moves: human input or an AI strategy), `Game` (turn order, status: in progress, won, draw), and a `Move`. The
interesting part is checking for a win **in O(1) per move** instead of scanning the board: keep a counter per row, per
column and for the two diagonals; a player adds +1 and the other −1 to the counters of the cell they mark, and a counter
reaching ±N means that line is complete (LeetCode 348). Validate moves (inside the board, cell empty, correct turn, game
not over), detect a draw when the board is full, and keep the move list for undo and replay. Player move selection is a
**strategy** (human, random, minimax for small boards).

## Core Idea

```text
N = 3, X = +1, O = -1, after X at (0,0), (1,1), (2,2):

rows   = [ 1,  1,  1]
cols   = [ 1,  1,  1]
diag   = 3   <- |diag| == N: X wins
anti   = 1
```

Each move updates at most four counters, so the win check is O(1) regardless of N; the board itself is still needed to
reject moves on occupied cells.

## Details

### Java solution

```java
import java.util.*;

enum Status { IN_PROGRESS, WON, DRAW }
record Move(int row, int col, char symbol) {}

interface MoveStrategy { int[] next(char[][] board); }
final class FirstFreeCell implements MoveStrategy {                    // a trivial "AI" for demos and tests
    public int[] next(char[][] b) {
        for (int r = 0; r < b.length; r++) for (int c = 0; c < b.length; c++) if (b[r][c] == 0) return new int[]{r, c};
        throw new IllegalStateException("board full");
    }
}

final class TicTacToe {
    private final int n;
    private final char[][] board;
    private final int[] rows, cols;
    private int diag, anti, moves;
    private final char[] players;
    private int turn = 0;
    Status status = Status.IN_PROGRESS;
    Character winner = null;
    final Deque<Move> history = new ArrayDeque<>();

    TicTacToe(int n, char... players) {
        if (players.length != 2) throw new IllegalArgumentException("counter trick shown for two players");
        this.n = n; this.players = players; board = new char[n][n]; rows = new int[n]; cols = new int[n];
    }

    Status play(int r, int c) {
        if (status != Status.IN_PROGRESS) throw new IllegalStateException("game over");
        if (r < 0 || c < 0 || r >= n || c >= n) throw new IllegalArgumentException("outside the board");
        if (board[r][c] != 0) throw new IllegalArgumentException("cell taken");
        char symbol = players[turn];
        int delta = turn == 0 ? 1 : -1;
        board[r][c] = symbol;
        apply(r, c, delta);
        history.push(new Move(r, c, symbol));
        if (Math.abs(rows[r]) == n || Math.abs(cols[c]) == n || Math.abs(diag) == n || Math.abs(anti) == n) {
            status = Status.WON; winner = symbol;
        } else if (moves == n * n) {
            status = Status.DRAW;
        } else {
            turn = 1 - turn;
        }
        return status;
    }

    void undo() {
        Move m = history.pop();
        board[m.row()][m.col()] = 0;
        int delta = m.symbol() == players[0] ? 1 : -1;
        apply(m.row(), m.col(), -delta);
        moves -= 2;                                                     // apply() added one; remove both
        status = Status.IN_PROGRESS; winner = null;
        turn = m.symbol() == players[0] ? 0 : 1;
    }

    private void apply(int r, int c, int delta) {
        rows[r] += delta; cols[c] += delta;
        if (r == c) diag += delta;
        if (r + c == n - 1) anti += delta;
        moves++;
    }

    char[][] snapshot() { char[][] copy = new char[n][]; for (int i = 0; i < n; i++) copy[i] = board[i].clone(); return copy; }
}

class Main {
    public static void main(String[] args) {
        TicTacToe g = new TicTacToe(3, 'X', 'O');
        g.play(0, 0); g.play(0, 1); g.play(1, 1); g.play(0, 2);
        assert g.play(2, 2) == Status.WON && g.winner == 'X';           // main diagonal
        try { g.play(1, 0); assert false; } catch (IllegalStateException expected) { }

        TicTacToe anti = new TicTacToe(4, 'X', 'O');
        int[][] xs = {{0, 3}, {1, 2}, {2, 1}, {3, 0}}, os = {{0, 0}, {0, 1}, {0, 2}};
        for (int i = 0; i < 3; i++) { anti.play(xs[i][0], xs[i][1]); anti.play(os[i][0], os[i][1]); }
        assert anti.play(3, 0) == Status.WON && anti.winner == 'X';      // anti-diagonal on a 4 x 4 board

        TicTacToe draw = new TicTacToe(3, 'X', 'O');
        int[][] seq = {{0, 0}, {0, 1}, {0, 2}, {1, 1}, {1, 0}, {1, 2}, {2, 1}, {2, 0}, {2, 2}};
        Status s = null;
        for (int[] m : seq) s = draw.play(m[0], m[1]);
        assert s == Status.DRAW && draw.winner == null;

        TicTacToe u = new TicTacToe(3, 'X', 'O');
        u.play(0, 0); u.play(1, 0); u.play(0, 1); u.play(1, 1);
        assert u.play(0, 2) == Status.WON;
        u.undo();                                                        // take back the winning move
        assert u.status == Status.IN_PROGRESS && u.play(2, 2) == Status.IN_PROGRESS;   // X moved elsewhere, no win

        try { u.play(0, 0); assert false; } catch (IllegalArgumentException expected) { }
        int[] cell = new FirstFreeCell().next(u.snapshot());
        assert cell[0] == 0 && cell[1] == 2;
    }
}
```

### Design notes

* **O(1) win check** with line counters replaces scanning a row, a column and two diagonals (O(N)) or the whole board
  (O(N²)) after every move. For more than two players, keep a per-player counter per line, or check only the lines
  through the last move (O(N)).
* **Validation** in one place: bounds, occupied cell, game over, whose turn.
* **Players and strategies:** a human strategy reads input; an AI uses minimax with alpha-beta pruning (feasible for
  3 x 3; heuristics beyond that). The game does not care which.
* **Undo/replay** from the move history (Command pattern), useful for "take back" and for tests.
* **Variants:** K-in-a-row on a larger board (Gomoku) needs a check along the four directions through the last move,
  counting consecutive symbols, instead of whole-line counters.

## Interview Questions

### Q: What are the requirements and core entities?

An N x N board, two players alternating, valid move checking, win detection on any row, column or diagonal, draw
detection, and showing the board. Entities: Game, Board, Player (with a MoveStrategy), Move, and a Status. Extensions to
ask about: more players, K-in-a-row, undo, an AI opponent.

*Follow-ups:* who owns turn logic (the Game; players only choose moves).

### Q: How do you detect a win efficiently?

Keep counters for each row, each column and both diagonals. When player one marks (r, c), add +1 to `rows[r]`,
`cols[c]`, and to the diagonal or anti-diagonal if the cell lies on them; player two adds −1. If any touched counter
reaches N or −N, that player has filled the line. Each move costs O(1) time, with O(N) memory for counters.

*Follow-ups:* why can't the opponent's marks hide a line (any line containing both players' marks can never reach ±N).

### Q: Walk through one move.

Check the game is in progress, the coordinates are on the board, the cell is empty and it is this player's turn. Place
the symbol, update the four counters, record the move. If a counter reaches ±N, set the winner; else, if all N² cells are
filled, it is a draw; else pass the turn.

*Follow-ups:* how is undo implemented (pop the last move, clear the cell, subtract its contribution from the counters,
restore the turn and status).

### Q: Which parts are likely to change, and which pattern handles them?

How players choose moves (human console, network player, random bot, minimax) as a Strategy; win rules (full line vs K in
a row) as a strategy too; display (console, GUI) as an Observer of moves; undo via Commands in the move history.

*Follow-ups:* how would you make it multiplayer online (a server-side game state per match, moves as messages over
WebSockets, the server validating every move).

## Gotchas

* Scanning the whole board after every move is O(N²) per move; interviewers expect the counter trick for large N.
* Forgetting the anti-diagonal condition `r + c == n - 1`.
* Allowing moves after the game is won.
* With an odd N, the centre cell is on both diagonals; update both.

## Where I Used It

Not used in a project yet.

## Related

* [LLD index](../README.md)
* [Behavioral Patterns](../03_Behavioral_Patterns.md) for Strategy and Command.
* [Case Study: Snake and Ladder](Snake_and_Ladder.md)

## Sources

LeetCode 348 ("Design Tic-Tac-Toe") for the O(1) move check. Russell and Norvig, *Artificial Intelligence: A Modern
Approach* (4th ed.), ch. 5 (adversarial search: minimax and alpha-beta pruning). Gamma et al., *Design Patterns* (1994):
Strategy, Command, Observer.
