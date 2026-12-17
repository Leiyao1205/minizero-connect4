"""Play random-vs-random games, save them, and replay any of them.

Run from the project root:
    python scripts/run_random_games.py                 # 100 games, seed 0
    python scripts/run_random_games.py --replay 3      # also print game 3 move by move
"""

import argparse
import json
from pathlib import Path

from minizero.agents import RandomAgent
from minizero.arena import play_match, replay


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--games", type=int, default=100)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--replay", type=int, default=None, help="game index to print")
    args = parser.parse_args()

    a, b = RandomAgent(seed=args.seed), RandomAgent(seed=args.seed + 1)
    stats, records = play_match(a, b, games=args.games)

    # Sanity check: replaying each saved move list must reproduce its winner.
    for i, rec in enumerate(records):
        final = list(replay(rec["moves"]))[-1]
        assert int(final.winner) == rec["winner"], f"replay mismatch in game {i}"
    print("All replays match their recorded results.")

    lengths = [len(r["moves"]) for r in records]
    print(f"Games: {stats['games']}  |  average length: {sum(lengths) / len(lengths):.1f} moves")
    print(f"First player wins:  {stats['first_player_wins']}")
    print(f"Second player wins: {stats['second_player_wins']}")
    print(f"Draws:              {stats['draws']}")

    out = Path("data/games")
    out.mkdir(parents=True, exist_ok=True)
    path = out / "random_games.json"
    path.write_text(json.dumps({"seed": args.seed, "stats": stats, "games": records}))
    print(f"Saved to {path}")

    if args.replay is not None:
        rec = records[args.replay]
        print(f"\nReplay of game {args.replay} (winner: {rec['winner']})")
        for step, board in enumerate(replay(rec["moves"])):
            print(f"\nAfter move {step}:\n{board}")


if __name__ == "__main__":
    main()
