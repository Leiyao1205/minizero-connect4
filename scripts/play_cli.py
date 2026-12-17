"""Play Connect Four against a random agent in the terminal.

Run from the project root:  python scripts/play_cli.py
Moves are saved (0-indexed columns) to data/games/.
"""

import argparse
import json
from datetime import datetime
from pathlib import Path

from minizero.agents import RandomAgent
from minizero.game import COLS, FIRST, Board


def ask_move(board):
    legal = board.legal_moves()
    options = [c + 1 for c in legal]
    while True:
        raw = input(f"Your move, column {options} (q to quit): ").strip().lower()
        if raw in ("q", "quit"):
            return None
        if raw.isdigit() and int(raw) - 1 in legal:
            return int(raw) - 1
        print("That move isn't available. Try again.")


def save_game(board, human_symbol, result):
    out_dir = Path("data/games")
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = out_dir / f"game_{stamp}.json"
    record = {
        "human": human_symbol,
        "opponent": "random",
        "columns": COLS,
        "moves": board.moves,
        "result": result,
    }
    path.write_text(json.dumps(record, indent=2))
    return path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--second", action="store_true", help="let the agent move first")
    parser.add_argument("--seed", type=int, default=None, help="seed for the random agent")
    args = parser.parse_args()

    board = Board()
    agent = RandomAgent(seed=args.seed)
    human = -FIRST if args.second else FIRST
    human_symbol = "O" if args.second else "X"
    result = "unfinished"

    while not board.is_over():
        print("\n" + str(board) + "\n")
        if board.player == human:
            col = ask_move(board)
            if col is None:
                break
        else:
            col = agent.select_move(board)
            print(f"Agent plays column {col + 1}")
        board.play(col)
    else:
        print("\n" + str(board) + "\n")
        if board.is_draw():
            result = "draw"
            print("Draw!")
        elif board.winner == human:
            result = "human wins"
            print("You win!")
        else:
            result = "agent wins"
            print("The agent wins.")

    path = save_game(board, human_symbol, result)
    print(f"Moves saved to {path}")


if __name__ == "__main__":
    main()
