"""Game logic for Tic-Tac-Toe with minimax and utility helpers."""
from __future__ import annotations

import math


def board_initialization():
    return [[' ' for _ in range(3)] for _ in range(3)]


def print_board(board):
    for r in range(3):
        print(' | '.join(board[r]))
        if r < 2:
            print('-' * 9)


def is_board_full(board):
    return all(cell != ' ' for row in board for cell in row)


def cross_check_winner(board, sym):
    # rows & cols
    for i in range(3):
        if all(board[i][c] == sym for c in range(3)): return True
        if all(board[r][i] == sym for r in range(3)): return True
    # diagonals
    if all(board[i][i] == sym for i in range(3)): return True
    if all(board[i][2 - i] == sym for i in range(3)): return True
    return False


def score(board, depth):
    if cross_check_winner(board, 'O'):  # computer
        return 10 - depth
    if cross_check_winner(board, 'X'):  # human
        return depth - 10
    return 0


def minimax(board, depth, maximizing):
    s = score(board, depth)
    if s != 0 or is_board_full(board):
        return s
    if maximizing:
        best = -math.inf
        for r in range(3):
            for c in range(3):
                if board[r][c] == ' ':
                    board[r][c] = 'O'
                    best = max(best, minimax(board, depth + 1, False))
                    board[r][c] = ' '
        return best
    else:
        best = math.inf
        for r in range(3):
            for c in range(3):
                if board[r][c] == ' ':
                    board[r][c] = 'X'
                    best = min(best, minimax(board, depth + 1, True))
                    board[r][c] = ' '
        return best


def find_best_move(board):
    best_val = -math.inf
    best_move = None
    for r in range(3):
        for c in range(3):
            if board[r][c] == ' ':
                board[r][c] = 'O'
                move_val = minimax(board, 0, False)
                board[r][c] = ' '
                if move_val > best_val:
                    best_val = move_val
                    best_move = (r, c)
    return best_move


def draw_board_on_frame(frame, columns=3, rows=3):
    # returns pixel ranges for columns and rows (simple equal slicing)
    h, w = frame.shape[:2]
    x_step = w // columns
    y_step = h // rows
    x_range = [(i * x_step, (i + 1) * x_step) for i in range(columns)]
    y_range = [(j * y_step, (j + 1) * y_step) for j in range(rows)]
    # draw lines
    import cv2
    for i in range(1, columns):
        cv2.line(frame, (i * x_step, 0), (i * x_step, h), (200, 200, 200), 1)
    for j in range(1, rows):
        cv2.line(frame, (0, j * y_step), (w, j * y_step), (200, 200, 200), 1)
    return x_range, y_range


def centers_to_board_indices(centers, x_range, y_range):
    indices = []
    for (cx, cy) in centers:
        col = next((i for i, (xs, xe) in enumerate(x_range) if xs <= cx < xe), None)
        row = next((j for j, (ys, ye) in enumerate(y_range) if ys <= cy < ye), None)
        if row is not None and col is not None:
            indices.append((row, col))
    return indices

"""game.py

Tic-Tac-Toe game logic for the robot project.
Provides:
- board initialization and printing
- move generation and board checks
- minimax algorithm for AI (player 'O')
- helpers to draw a visual grid on an OpenCV frame and map pixel coords -> grid indices

API highlights:
- board_initialization() -> list[list[str]]
- print_board(board)
- get_available_moves(board) -> list[tuple[int,int]]
- is_board_full(board) -> bool
- cross_check_winner(board, player) -> bool
- minimax(board, depth, is_maximizing) -> int
- find_best_move(board) -> tuple[int,int] | None
- draw_board_on_frame(frame, columns=3, rows=3) -> (x_range, y_range)
- get_grid_indices(x, y, x_range, y_range) -> (col_index, row_index)

"""
from typing import List, Tuple, Optional
import cv2
import numpy as np

# Default grid size
COLUMNS = 3
ROWS = 3
EMPTY_SYMBOL = ' '


def board_initialization(columns: int = COLUMNS, rows: int = ROWS) -> List[List[str]]:
    """Return a fresh empty board (rows x columns) filled with EMPTY_SYMBOL."""
    return [[EMPTY_SYMBOL for _ in range(columns)] for _ in range(rows)]


def print_board(board: List[List[str]]) -> None:
    for r, row in enumerate(board):
        print(' | '.join(row))
        if r < len(board) - 1:
            print('-' * (len(row) * 4 - 3))


def get_available_moves(board: List[List[str]]) -> List[Tuple[int, int]]:
    return [(r, c) for r in range(len(board)) for c in range(len(board[0])) if board[r][c] == EMPTY_SYMBOL]


def is_board_full(board: List[List[str]], empty_symbol: str = EMPTY_SYMBOL) -> bool:
    if not board:
        return True
    return all(cell != empty_symbol for row in board for cell in row)


def cross_check_winner(board: List[List[str]], player: str) -> bool:
    rows = len(board)
    cols = len(board[0]) if rows > 0 else 0

    # check rows and columns
    for i in range(rows):
        if all(board[i][j] == player for j in range(cols)):
            return True
    for j in range(cols):
        if all(board[i][j] == player for i in range(rows)):
            return True

    # diagonals
    if all(board[i][i] == player for i in range(min(rows, cols))):
        return True
    if all(board[i][cols - 1 - i] == player for i in range(min(rows, cols))):
        return True

    return False


def minimax(board: List[List[str]], depth: int, is_maximizing: bool) -> int:
    if cross_check_winner(board, 'O'):
        return 1
    if cross_check_winner(board, 'X'):
        return -1
    if is_board_full(board):
        return 0

    if is_maximizing:
        best = -999
        for (r, c) in get_available_moves(board):
            board[r][c] = 'O'
            val = minimax(board, depth + 1, False)
            board[r][c] = EMPTY_SYMBOL
            best = max(best, val)
        return best
    else:
        best = 999
        for (r, c) in get_available_moves(board):
            board[r][c] = 'X'
            val = minimax(board, depth + 1, True)
            board[r][c] = EMPTY_SYMBOL
            best = min(best, val)
        return best


def find_best_move(board: List[List[str]]) -> Optional[Tuple[int, int]]:
    best_val = float('-inf')
    best_move: Optional[Tuple[int, int]] = None
    for (r, c) in get_available_moves(board):
        board[r][c] = 'O'
        move_val = minimax(board, 0, False)
        board[r][c] = EMPTY_SYMBOL
        if move_val > best_val:
            best_val = move_val
            best_move = (r, c)
    return best_move


# ----- helpers for OpenCV frame grid drawing and mapping -----
def draw_board_on_frame(frame: np.ndarray, columns: int = COLUMNS, rows: int = ROWS) -> Tuple[List[int], List[int]]:
    height, width = frame.shape[:2]
    width_cell = width // columns
    height_cell = height // rows
    x_range = [i * width_cell for i in range(columns + 1)]
    y_range = [i * height_cell for i in range(rows + 1)]

    # draw horizontal and vertical lines
    for i in range(1, rows):
        cv2.line(frame, (0, i * height_cell), (width, i * height_cell), (0, 0, 0), 3)
    for j in range(1, columns):
        cv2.line(frame, (j * width_cell, 0), (j * width_cell, height), (0, 0, 0), 3)

    return x_range, y_range


def get_grid_indices(x: int, y: int, x_range: List[int], y_range: List[int]) -> Tuple[int, int]:
    # find column index (0-based) and row index (0-based)
    # x_range/y_range are lists of grid lines (including 0 and width)
    col = next((i for i, val in enumerate(x_range) if val > x), len(x_range) - 1) - 1
    row = next((i for i, val in enumerate(y_range) if val > y), len(y_range) - 1) - 1
    # clamp
    col = max(0, min(col, len(x_range) - 2))
    row = max(0, min(row, len(y_range) - 2))
    return col, row


def centers_to_board_indices(centers: List[Tuple[int, int]], x_range: List[int], y_range: List[int]) -> List[Tuple[int, int]]:
    results: List[Tuple[int, int]] = []
    for (cx, cy) in centers:
        col, row = get_grid_indices(cx, cy, x_range, y_range)
        results.append((row, col))  # return as (board_row, board_col) to match board indexing
    return results


if __name__ == '__main__':
    # quick self-test for minimax and winner detection
    b = board_initialization()
    b[0][0] = 'X'
    b[0][1] = 'X'
    b[1][0] = 'O'
    print('Board:')
    print_board(b)
    print('Available moves:', get_available_moves(b))
    print('Is full?', is_board_full(b))
    print('Winner X?', cross_check_winner(b, 'X'))
    print('Best move for O:', find_best_move(b))
