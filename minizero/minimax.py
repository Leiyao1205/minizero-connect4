"""Depth-limited minimax with optional alpha-beta pruning.

How an UNFINISHED board is scored (evaluate):
  Every group of four squares in a line (a "window") that holds pieces from only one
  player is a possible future four-in-a-row. Windows with more of your pieces are
  worth more, and the same windows for the opponent count against you:
      3 of mine + 1 empty: +5      2 of mine + 2 empty: +2
      3 of theirs + 1 empty: -5    2 of theirs + 2 empty: -2
  Windows holding both colours can never become a win, so they score 0. Finally,
  each piece in the centre column is worth +3 (-3 for the opponent), because centre
  pieces belong to more windows. The score is always from `me`'s point of view, so
  evaluate(board, me) == -evaluate(board, -me).

FINISHED boards are scored exactly: a win is +/-(WIN + depth left), a draw is 0.
Adding the depth left makes a faster win score higher and a faster loss score lower.
"""

from minizero.game import COLS

INF = float("inf")
WIN = 1000

# Centre column first. Order never changes a minimax score, but it makes pruning work better.
MOVE_ORDER = sorted(range(COLS), key=lambda c: abs(c - COLS // 2))


class SearchStats:
    def __init__(self):
        self.nodes = 0


def ordered_moves(board):
    legal = set(board.legal_moves())
    return [c for c in MOVE_ORDER if c in legal]


def evaluate(board, me):
    """Heuristic score of an unfinished board from player `me`'s point of view."""
    g = (board.grid * me).tolist()          # +1 = my piece, -1 = opponent, 0 = empty
    rows, cols = len(g), len(g[0])
    score = 3 * sum(g[r][cols // 2] for r in range(rows))
    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
        for r in range(rows):
            for c in range(cols):
                end_r, end_c = r + 3 * dr, c + 3 * dc
                if not (0 <= end_r < rows and 0 <= end_c < cols):
                    continue
                window = [g[r + i * dr][c + i * dc] for i in range(4)]
                mine, theirs = window.count(1), window.count(-1)
                if mine and theirs:
                    continue
                if mine == 3:
                    score += 5
                elif mine == 2:
                    score += 2
                elif theirs == 3:
                    score -= 5
                elif theirs == 2:
                    score -= 2
    return score


def _search(board, depth, alpha, beta, maximizing, me, stats, prune):
    stats.nodes += 1
    if board.is_over():
        winner = int(board.winner)
        if winner == 0:
            return 0
        return (WIN + depth) if winner == me else -(WIN + depth)
    if depth == 0:
        return evaluate(board, me)

    if maximizing:
        best = -INF
        for col in ordered_moves(board):
            child = board.copy()
            child.play(col)
            best = max(best, _search(child, depth - 1, alpha, beta, False, me, stats, prune))
            alpha = max(alpha, best)
            if prune and alpha >= beta:     # alpha-beta: the opponent will never allow this line
                break
        return best

    best = INF
    for col in ordered_moves(board):
        child = board.copy()
        child.play(col)
        best = min(best, _search(child, depth - 1, alpha, beta, True, me, stats, prune))
        beta = min(beta, best)
        if prune and alpha >= beta:
            break
    return best


def minimax_value(board, depth):
    """Plain minimax. Returns (score for the player to move, nodes visited)."""
    stats = SearchStats()
    score = _search(board, depth, -INF, INF, True, int(board.player), stats, prune=False)
    return score, stats.nodes


def alphabeta_value(board, depth):
    """Minimax with alpha-beta pruning. Returns (score for the player to move, nodes visited)."""
    stats = SearchStats()
    score = _search(board, depth, -INF, INF, True, int(board.player), stats, prune=True)
    return score, stats.nodes


class MinimaxAgent:
    """Picks the move with the best minimax score. Ties go to the move nearest the centre."""

    def __init__(self, depth=4, prune=True):
        self.depth = depth
        self.prune = prune
        self.last_nodes = 0

    def select_move(self, board):
        me = int(board.player)
        stats = SearchStats()
        best_score, best_col = -INF, None
        for col in ordered_moves(board):
            child = board.copy()
            child.play(col)
            alpha = best_score if self.prune else -INF
            score = _search(child, self.depth - 1, alpha, INF, False, me, stats, self.prune)
            if score > best_score:
                best_score, best_col = score, col
        self.last_nodes = stats.nodes
        return best_col
