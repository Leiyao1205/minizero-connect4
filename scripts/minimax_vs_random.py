"""Depth-4 minimax vs random on 25 openings, twice per opening (sides swapped).

    python scripts/minimax_vs_random.py
"""

import argparse
import json
from pathlib import Path

from minizero.agents import RandomAgent
from minizero.arena import play_paired
from minizero.minimax import MinimaxAgent
from minizero.openings import load_or_create_openings


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--depth", type=int, default=4)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    openings = load_or_create_openings()
    stats, _ = play_paired(MinimaxAgent(depth=args.depth), RandomAgent(seed=args.seed), openings)

    print(f"Openings: {len(openings)}  |  games: {stats['games']}")
    print(f"Minimax (depth {args.depth}) wins:   {stats['a_wins']}")
    print(f"Draws:                  {stats['draws']}")
    print(f"Minimax losses:         {stats['a_losses']}")
    print(f"Minimax ms per move:    {stats['a_ms_per_move']:.1f}")
    print(f"Random ms per move:     {stats['b_ms_per_move']:.3f}")

    out = Path("benchmarks")
    out.mkdir(exist_ok=True)
    (out / "week3_minimax_vs_random.json").write_text(json.dumps(stats, indent=2))
    print("Saved to benchmarks/week3_minimax_vs_random.json")


if __name__ == "__main__":
    main()
