"""Agents share one interface: select_move(board) -> a legal column."""

import random


class RandomAgent:
    name = "random"

    def __init__(self, seed=None):
        self.rng = random.Random(seed)

    def select_move(self, board):
        return self.rng.choice(board.legal_moves())
