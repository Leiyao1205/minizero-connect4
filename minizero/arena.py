"""Match runner: play games between two agents, tally results, replay move lists.

Any object with select_move(board) -> column can be an agent.
"""

from minizero.game import EMPTY, FIRST, SECOND, Board


def play_game(first, second):
    """Play one full game. `first` moves first (X, +1). Returns a result dict.

    If an agent returns an illegal column, Board.play raises IllegalMove,
    so a buggy agent fails loudly instead of silently cheating.
    """
    agents = {FIRST: first, SECOND: second}
    board = Board()
    while not board.is_over():
        col = agents[board.player].select_move(board)
        board.play(col)
    return {"moves": list(board.moves), "winner": int(board.winner)}  # +1, -1 or 0


def play_match(agent_a, agent_b, games=100):
    """Play `games` games, alternating who moves first. Scores are from A's view."""
    stats = {"games": games, "a_wins": 0, "b_wins": 0, "draws": 0,
             "first_player_wins": 0, "second_player_wins": 0}
    records = []
    for i in range(games):
        a_first = i % 2 == 0
        first, second = (agent_a, agent_b) if a_first else (agent_b, agent_a)
        result = play_game(first, second)
        winner = result["winner"]

        if winner == EMPTY:
            stats["draws"] += 1
        else:
            stats["first_player_wins" if winner == FIRST else "second_player_wins"] += 1
            a_won = (winner == FIRST) == a_first
            stats["a_wins" if a_won else "b_wins"] += 1

        records.append({**result, "a_moved_first": a_first})
    return stats, records


def replay(moves):
    """Yield a copy of the board after each move, starting from the empty board."""
    board = Board()
    yield board.copy()
    for col in moves:
        board.play(col)
        yield board.copy()
