import random

from minizero.agents import RandomAgent
from minizero.arena import play_paired
from minizero.game import Board
from minizero.minimax import MinimaxAgent, alphabeta_value, evaluate, minimax_value
from minizero.openings import make_openings


def play_all(moves):
    board = Board()
    for col in moves:
        board.play(col)
    return board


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


# ---- the two hand-checked positions --------------------------------------

def test_takes_immediate_win():
    board = play_all([0, 1, 0, 1, 0, 1])      # X has three stacked in column 0, X to move
    assert MinimaxAgent(depth=4).select_move(board) == 0
    assert MinimaxAgent(depth=4, prune=False).select_move(board) == 0


def test_blocks_immediate_loss():
    board = play_all([0, 0, 1, 1, 2])         # X threatens column 3, O to move
    assert MinimaxAgent(depth=4).select_move(board) == 3
    assert MinimaxAgent(depth=4, prune=False).select_move(board) == 3


# ---- evaluation ----------------------------------------------------------

def test_empty_board_scores_zero():
    assert evaluate(Board(), 1) == 0


def test_evaluation_is_zero_sum():
    for board in random_boards(10, seed=3):
        assert evaluate(board, 1) == -evaluate(board, -1)


# ---- alpha-beta must agree with plain minimax ----------------------------

def test_alphabeta_matches_minimax_and_visits_fewer_nodes():
    total_plain = total_ab = 0
    for board in random_boards(20, seed=0):
        s1, n1 = minimax_value(board, 3)
        s2, n2 = alphabeta_value(board, 3)
        assert s1 == s2
        assert n2 <= n1
        total_plain += n1
        total_ab += n2
    assert total_ab < total_plain


def test_pruned_and_plain_agents_choose_the_same_move():
    for board in random_boards(8, seed=1):
        assert (MinimaxAgent(depth=3, prune=True).select_move(board)
                == MinimaxAgent(depth=3, prune=False).select_move(board))


def test_search_does_not_modify_the_board():
    board = play_all([3, 3, 2])
    before = (board.grid.copy(), board.player, list(board.moves))
    MinimaxAgent(depth=3).select_move(board)
    assert (board.grid == before[0]).all()
    assert board.player == before[1] and board.moves == before[2]


# ---- openings and paired matches -----------------------------------------

def test_openings_are_25_distinct_legal_boards():
    openings = make_openings()
    assert len(openings) == 25
    keys = set()
    for opening in openings:
        keys.add(play_all(opening).grid.tobytes())   # raises if any move is illegal
    assert len(keys) == 25


def test_paired_match_plays_both_sides_of_every_opening():
    openings = make_openings(n=3)
    stats, records = play_paired(MinimaxAgent(depth=2), RandomAgent(seed=0), openings)
    assert stats["games"] == 6
    assert stats["a_wins"] + stats["draws"] + stats["a_losses"] == 6
    assert sum(r["a_moved_first"] for r in records) == 3
