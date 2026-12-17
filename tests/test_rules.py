import numpy as np
import pytest

from minizero.agents import RandomAgent
from minizero.arena import play_game, play_match, replay
from minizero.game import COLS, FIRST, SECOND, Board, IllegalMove


def play_all(moves):
    board = Board()
    for col in moves:
        board.play(col)
    return board


def snapshot(board):
    return board.grid.copy(), board.player, list(board.moves), board.winner


# ---- basics -------------------------------------------------------------

def test_new_board_is_empty():
    board = Board()
    assert not board.grid.any()
    assert board.player == FIRST
    assert board.legal_moves() == list(range(COLS))


def test_gravity_and_turn_order():
    board = play_all([3, 3])
    assert board.grid[5, 3] == FIRST   # first piece lands on the bottom row
    assert board.grid[4, 3] == SECOND  # second stacks on top
    assert board.player == FIRST


# ---- wins ---------------------------------------------------------------

def test_horizontal_win():
    board = play_all([0, 0, 1, 1, 2, 2, 3])
    assert board.winner == FIRST and board.is_over()


def test_vertical_win():
    board = play_all([0, 1, 0, 1, 0, 1, 0])
    assert board.winner == FIRST


def test_diagonal_win_up_right():
    board = play_all([0, 1, 1, 2, 4, 2, 2, 3, 5, 3, 6, 3, 3])
    assert board.winner == FIRST


def test_diagonal_win_up_left():
    board = play_all([6, 5, 5, 4, 2, 4, 4, 3, 1, 3, 0, 3, 3])
    assert board.winner == FIRST


def test_second_player_can_win():
    board = play_all([0, 1, 0, 1, 0, 1, 2, 1])
    assert board.winner == SECOND


def test_three_in_a_row_is_not_a_win():
    board = play_all([0, 1, 0, 1, 0, 1])
    assert board.winner == 0 and not board.is_over()


def test_no_moves_after_game_over():
    board = play_all([0, 0, 1, 1, 2, 2, 3])
    assert board.legal_moves() == []
    with pytest.raises(IllegalMove):
        board.play(4)


# ---- draw ---------------------------------------------------------------

def test_full_board_with_no_four_is_a_draw():
    # Rows alternate between a pattern and its opposite; no line reaches four.
    top = np.array([1, 1, -1, -1, 1, 1, -1], dtype=np.int8)
    board = Board()
    board.grid = np.array([top if r % 2 == 0 else -top for r in range(6)], dtype=np.int8)
    assert board.legal_moves() == []
    assert board.is_over() and board.is_draw()
    assert board.winner == 0


# ---- illegal moves ------------------------------------------------------

@pytest.mark.parametrize("bad", [-1, COLS, 99, "a", 1.5, None, True])
def test_bad_columns_raise_and_leave_board_unchanged(bad):
    board = play_all([2, 3])
    before = snapshot(board)
    with pytest.raises(IllegalMove):
        board.play(bad)
    after = snapshot(board)
    assert np.array_equal(before[0], after[0]) and before[1:] == after[1:]


def test_full_column_raises_and_leaves_board_unchanged():
    board = play_all([0] * 6)  # alternating pieces fill column 0 with no win
    assert 0 not in board.legal_moves()
    before = snapshot(board)
    with pytest.raises(IllegalMove):
        board.play(0)
    after = snapshot(board)
    assert np.array_equal(before[0], after[0]) and before[1:] == after[1:]


def test_numpy_integer_columns_are_accepted():
    board = Board()
    board.play(np.int64(3))
    assert board.grid[5, 3] == FIRST


# ---- copy ---------------------------------------------------------------

def test_copy_is_independent():
    board = play_all([1, 2])
    clone = board.copy()
    clone.play(3)
    assert len(board.moves) == 2 and len(clone.moves) == 3
    assert board.grid[5, 3] == 0


# ---- arena and replay ---------------------------------------------------

def test_replay_reproduces_every_position():
    moves = [0, 1, 1, 2, 4, 2, 2, 3, 5, 3, 6, 3, 3]
    boards = list(replay(moves))
    assert len(boards) == len(moves) + 1
    assert not boards[0].grid.any()
    assert np.array_equal(boards[-1].grid, play_all(moves).grid)
    assert boards[-1].winner == FIRST


def test_play_game_is_deterministic_with_seeds():
    r1 = play_game(RandomAgent(seed=7), RandomAgent(seed=8))
    r2 = play_game(RandomAgent(seed=7), RandomAgent(seed=8))
    assert r1 == r2


def test_match_counts_add_up_and_replays_agree():
    stats, records = play_match(RandomAgent(seed=1), RandomAgent(seed=2), games=40)
    assert stats["a_wins"] + stats["b_wins"] + stats["draws"] == 40
    assert stats["first_player_wins"] + stats["second_player_wins"] + stats["draws"] == 40
    for rec in records:
        assert list(replay(rec["moves"]))[-1].winner == rec["winner"]


def test_cheating_agent_is_caught():
    class AlwaysColumnZero:
        def select_move(self, board):
            return 0

    with pytest.raises(IllegalMove):
        play_game(AlwaysColumnZero(), AlwaysColumnZero())
