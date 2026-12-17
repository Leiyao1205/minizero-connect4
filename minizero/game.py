"""Connect Four rules: 6x7 board, gravity, turns, wins and draws."""

import numpy as np

ROWS, COLS, CONNECT = 6, 7, 4
EMPTY = 0
FIRST, SECOND = 1, -1  # first player to move is +1, second is -1
SYMBOLS = {EMPTY: ".", FIRST: "X", SECOND: "O"}


class IllegalMove(ValueError):
    """Raised when a move is not allowed. The board is left unchanged."""


class Board:
    """Row 0 is the top of the board, row 5 is the bottom. Columns are 0-6."""

    def __init__(self):
        self.grid = np.zeros((ROWS, COLS), dtype=np.int8)
        self.player = FIRST  # player to move
        self.moves = []  # move log: list of column indices
        self.winner = EMPTY  # 0 until someone connects four

    def copy(self):
        other = Board()
        other.grid = self.grid.copy()
        other.player = self.player
        other.moves = list(self.moves)
        other.winner = self.winner
        return other

    def legal_moves(self):
        if self.winner != EMPTY:
            return []
        return [c for c in range(COLS) if self.grid[0, c] == EMPTY]

    def is_over(self):
        return self.winner != EMPTY or not self.legal_moves()

    def is_draw(self):
        return self.winner == EMPTY and not self.legal_moves()

    def play(self, col):
        """Drop a piece for the player to move. Validates before changing anything."""
        if self.is_over():
            raise IllegalMove("The game is already over.")
        if isinstance(col, bool) or not isinstance(col, (int, np.integer)):
            raise IllegalMove(f"Column must be an integer, got {col!r}.")
        if not 0 <= col < COLS:
            raise IllegalMove(f"Column {col} is off the board (0-{COLS - 1}).")
        if self.grid[0, col] != EMPTY:
            raise IllegalMove(f"Column {col} is full.")

        row = max(r for r in range(ROWS) if self.grid[r, col] == EMPTY)  # gravity
        self.grid[row, col] = self.player
        self.moves.append(int(col))
        if self._connects_four(row, col):
            self.winner = self.player
        self.player = -self.player

    def _connects_four(self, row, col):
        """Check only lines through the piece that was just placed."""
        me = self.grid[row, col]
        for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
            count = 1
            for sign in (1, -1):
                r, c = row + sign * dr, col + sign * dc
                while 0 <= r < ROWS and 0 <= c < COLS and self.grid[r, c] == me:
                    count += 1
                    r, c = r + sign * dr, c + sign * dc
            if count >= CONNECT:
                return True
        return False

    def __str__(self):
        lines = [" ".join(SYMBOLS[int(v)] for v in row) for row in self.grid]
        lines.append(" ".join(str(c + 1) for c in range(COLS)))  # 1-7 for humans
        return "\n".join(lines)
