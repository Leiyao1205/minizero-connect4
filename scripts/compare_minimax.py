"""Compare plain minimax with alpha-beta on 20 boards at depth 4.

    python scripts/compare_minimax.py
"""

import argparse
import random

from minizero.game import Board
from minizero.minimax import alphabeta_value, minimax_value


def random_boards(n, seed):
    rng = random.Random(seed)
    boards, seen = [], set()
    while len(boards) < n:
        board = Board()
        for _ in range(rng.randint(4, 14)):
            if board.is_over():
                break
            board.play(rng.choice(board.legal_moves()))
        key = board.grid.tobytes()
        if board.is_over() or key in seen:
            continue
        seen.add(key)
        boards.append(board)
    return boards


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--depth", type=int, default=4)
    parser.add_argument("--boards", type=int, default=20)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    print(f"{'board':>5} {'minimax':>9} {'alpha-beta':>11} {'match':>6} "
          f"{'minimax nodes':>14} {'ab nodes':>9}")
    total_plain = total_ab = 0
    all_match = True
    for i, board in enumerate(random_boards(args.boards, args.seed)):
        s1, n1 = minimax_value(board, args.depth)
        s2, n2 = alphabeta_value(board, args.depth)
        match = s1 == s2
        all_match &= match
        total_plain += n1
        total_ab += n2
        print(f"{i:>5} {s1:>9} {s2:>11} {'yes' if match else 'NO':>6} {n1:>14} {n2:>9}")

    print(f"\nAll scores match: {all_match}")
    print(f"Total nodes: minimax {total_plain}, alpha-beta {total_ab} "
          f"({total_ab / total_plain:.1%} of minimax)")


if __name__ == "__main__":
    main()
