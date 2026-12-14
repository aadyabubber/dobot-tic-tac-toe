from game import board_initialization, cross_check_winner, find_best_move


def test_winner_rows():
    b = board_initialization()
    b[0] = ['X','X','X']
    assert cross_check_winner(b,'X')


def test_minimax_blocks_win():
    b = [
        ['O','O',' '],
        ['X','X',' '],
        [' ',' ',' ']
    ]
    mv = find_best_move(b)
    assert mv == (0,2)  # winning move for O

from game import (
    board_initialization,
    cross_check_winner,
    is_board_full,
    find_best_move,
    get_grid_indices,
    draw_board_on_frame,
    centers_to_board_indices,
)
import numpy as np
import cv2


def test_board_initialization():
    b = board_initialization()
    assert len(b) == 3
    assert all(len(row) == 3 for row in b)
    assert all(cell == ' ' for row in b for cell in row)


def test_winner_rows_cols_diagonals():
    b = board_initialization()
    # row
    b[0] = ['X', 'X', 'X']
    assert cross_check_winner(b, 'X')
    b = board_initialization()
    # column
    b[0][1] = 'O'
    b[1][1] = 'O'
    b[2][1] = 'O'
    assert cross_check_winner(b, 'O')
    b = board_initialization()
    # diagonal
    b[0][0] = 'X'
    b[1][1] = 'X'
    b[2][2] = 'X'
    assert cross_check_winner(b, 'X')


def test_is_board_full():
    b = [['X', 'O', 'X'], ['O', 'X', 'O'], ['O', 'X', 'O']]
    assert is_board_full(b)
    b[2][2] = ' '
    assert not is_board_full(b)


def test_minimax_and_best_move_block_win():
    b = board_initialization()
    # X is about to win; O should block
    b[0][0] = 'X'
    b[0][1] = 'X'
    b[1][0] = 'O'
    # best move for O is to block at (0,2)
    best = find_best_move(b)
    assert best is not None
    # ensure best move blocks X's immediate win
    b_copy = [row[:] for row in b]
    r, c = best
    b_copy[r][c] = 'O'
    assert not cross_check_winner(b_copy, 'X')


def test_grid_mapping_and_indices():
    # create a simple frame 300x300 and draw grid
    frame = np.ones((300, 300, 3), dtype=np.uint8) * 255
    x_range, y_range = draw_board_on_frame(frame)
    # center of top-left cell is at ~ (50,50)
    col, row = get_grid_indices(50, 50, x_range, y_range)
    assert (col, row) == (0, 0)


def test_centers_to_board_indices():
    frame = np.ones((300, 300, 3), dtype=np.uint8) * 255
    x_range, y_range = draw_board_on_frame(frame)
    centers = [(50, 50), (150, 150), (250, 50)]
    indices = centers_to_board_indices(centers, x_range, y_range)
    assert indices == [(0, 0), (1, 1), (0, 2)]
