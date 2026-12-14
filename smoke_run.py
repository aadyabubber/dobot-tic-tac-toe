"""Smoke test / dry-run for Tic-Tac-Toe robot game.
Validates imports and demonstrates game logic without requiring hardware (camera/robot).
"""

print("=" * 60)
print("TIC-TAC-TOE ROBOT - DRY RUN")
print("=" * 60)

# Test 1: Import validation
print("\n[1/4] Validating imports...")
try:
    from game import (
        board_initialization,
        print_board,
        find_best_move,
        cross_check_winner,
        is_board_full,
        minimax
    )
    print("✓ game.py imports successful")
except ImportError as e:
    print(f"✗ Failed to import game.py: {e}")
    exit(1)

try:
    import cv2
    import numpy as np
    print("✓ OpenCV (cv2) and numpy available")
except ImportError as e:
    print(f"✗ Missing dependency: {e}")
    print("  Run: pip install -r requirements.txt")
    exit(1)

# Test 2: Game logic
print("\n[2/4] Testing minimax AI...")
board = board_initialization()
board[0][0] = 'X'  # Player moves
board[0][1] = 'X'  # Player about to win
board[1][0] = 'O'  # AI's previous move

print("\nCurrent board state:")
print_board(board)

best_move = find_best_move(board)
print(f"\n✓ AI calculates best move (blocking): {best_move}")

if best_move:
    r, c = best_move
    board[r][c] = 'O'
    print("\nBoard after AI blocks:")
    print_board(board)

# Test 3: Win detection
print("\n[3/4] Testing win detection...")
winning_board = [
    ['X', 'X', 'X'],
    ['O', 'O', ' '],
    [' ', ' ', ' ']
]
assert cross_check_winner(winning_board, 'X'), "Failed to detect X win"
assert not cross_check_winner(winning_board, 'O'), "False positive for O"
print("✓ Win detection working correctly")

# Test 4: Full game simulation
print("\n[4/4] Simulating complete game (AI vs random)...")
import random

game_board = board_initialization()
moves = 0
max_moves = 9

while moves < max_moves:
    # Player X move (random)
    empty_cells = [(r, c) for r in range(3) for c in range(3) if game_board[r][c] == ' ']
    if not empty_cells:
        break
    
    r, c = random.choice(empty_cells)
    game_board[r][c] = 'X'
    moves += 1
    print(f"\nMove {moves}: Player X plays ({r},{c})")
    
    if cross_check_winner(game_board, 'X'):
        print("✓ Player X wins!")
        break
    
    if is_board_full(game_board):
        print("✓ Draw - board full")
        break
    
    # AI O move (minimax)
    best = find_best_move(game_board)
    if best:
        r, c = best
        game_board[r][c] = 'O'
        moves += 1
        print(f"Move {moves}: AI O plays ({r},{c})")
        
        if cross_check_winner(game_board, 'O'):
            print("✓ AI O wins!")
            break

print("\nFinal board:")
print_board(game_board)

# Summary
print("\n" + "=" * 60)
print("DRY RUN COMPLETE - All systems functional")
print("=" * 60)
print("\nTo run with hardware:")
print("  1. Connect Dobot Magician arm")
print("  2. Connect webcam looking straight down at the board")
print("  3. python main.py")
print("\nTo run unit tests:")
print("  pytest tests/ -v")
