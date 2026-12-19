"""A fixed set of distinct legal openings, so every agent is tested on the same starts.

Each opening is a list of columns played from the empty board (4 plies by default),
so the first player is to move again afterwards. Distinct means the resulting
boards differ, not just the move orders.
"""

import json
import random
from pathlib import Path

from minizero.game import Board


def make_openings(n=25, plies=4, seed=0):
    rng = random.Random(seed)
    seen, openings = set(), []
    while len(openings) < n:
        board, moves = Board(), []
        for _ in range(plies):
            col = rng.choice(board.legal_moves())
            board.play(col)
            moves.append(col)
        key = board.grid.tobytes()
        if key in seen:
            continue
        seen.add(key)
        openings.append(moves)
    return openings


def save_openings(openings, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(openings))


def load_openings(path):
    return json.loads(Path(path).read_text())


def load_or_create_openings(path="benchmarks/openings.json"):
    """Create the file on first use; afterwards always reuse the same openings."""
    path = Path(path)
    if not path.exists():
        save_openings(make_openings(), path)
    return load_openings(path)
