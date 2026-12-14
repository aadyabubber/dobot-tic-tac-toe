from __future__ import annotations
"""Tic-Tac-Toe robot main.

Clean consolidated version.
Features:
 - Human chooses color (red/blue) & who goes first
 - Per-color pickup with incremental X (config.COLOR_PICK_SOURCES)
 - Computer (O) minimax move physically placed BEFORE win/draw check
 - SPACE validates one human placement (rejects multiple / wrong color)
 - Optional 180° rotation; verbose logging; no stabilization buffer
"""

import argparse
import collections
import cv2
import config
import time

from detection import ObjectDetect
from dobot import DobotController
from game import (
    board_initialization,
    print_board,
    draw_board_on_frame,
    centers_to_board_indices,
    find_best_move,
    cross_check_winner,
    is_board_full,
)

BLOCK_CENTERS = config.BLOCK_CENTERS


def computer_pick_place(robot: DobotController, color: str, move: tuple[int, int], counts, args):
    """Physically pick & place computer block for board cell `move` prior to outcome check."""
    if move not in BLOCK_CENTERS:
        print('No mapping for move', move)
        return
    try:
        cfg = config.COLOR_PICK_SOURCES.get(color)
        if cfg is None:
            raise RuntimeError(f"No pick source configured for '{color}' in config.COLOR_PICK_SOURCES")
        ax, ay, az = cfg['approach']
        pick_z = cfg['pick'][2]
        inc = cfg.get('x_increment', 0.0)
        idx = counts[color]
        dyn_x = ax + idx * inc
        px, py = BLOCK_CENTERS[move]
        if args.verbose:
            print(f"[ROBOT PICK] color={color} idx={idx} dynX={dyn_x} -> place=({px},{py},{config.PLACE_Z})")
        
        # Execute the pick and place sequence
        robot.pick_and_lift(dyn_x, ay, az, pick_z, az)
        robot.place_and_release(px, py, config.PLACE_Z)
        counts[color] += 1
        
        # Return to home position after each move
        robot.return_to_home_position()
        
    except Exception as e:
        print('Robot pick/place error:', e)


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', default=config.DEFAULT_DOBOT_PORT)
    parser.add_argument('--camera', type=int, default=config.DEFAULT_CAMERA_INDEX)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--verbose', action='store_true')
    rot = parser.add_mutually_exclusive_group()
    rot.add_argument('--rotate180', dest='rotate180', action='store_true')
    rot.add_argument('--no-rotate180', dest='rotate180', action='store_false')
    parser.set_defaults(rotate180=config.CAMERA_ROTATE_180)
    return parser.parse_args()


def main():
    args = parse_args()

    # Initialize detection & robot
    detector = ObjectDetect(camera_x=160, camera_y=15, port=None)
    robot = DobotController(port=args.port, dry_run=args.dry_run)
    try:
        robot.connect()
        robot.return_to_home_position()  # Start at home position
    except Exception as e:
        print('Robot initialization issue (continuing dry):', e)

    board = board_initialization()
    pick_counts = collections.defaultdict(int)

    # Fully automated color detection - no input needed!
    print("🤖 FULLY AUTOMATED COLOR DETECTION")
    print("=" * 50)
    print("📋 Instructions:")
    print("1. Place your FIRST block (red or blue) on the grid")
    print("2. Press SPACE - the robot will automatically detect your color")
    print("3. Robot will automatically use the opposite color")
    print("4. Game begins automatically!")
    print("=" * 50)
    
    human_color = None  # Will be detected automatically
    comp_color = None   # Will be assigned automatically

    # Automated turn order - human always goes first for color detection
    starter = 'human'  # Always start with human for automatic color detection
    print("🎯 You will go first so the robot can detect your color choice!")

    # Remove computer opening move since human always goes first for color detection
    # (Computer opening move code removed - human must go first for auto-detection)

    # Initialize camera with DirectShow backend for reliability
    print(f'[DEBUG] Opening camera index {args.camera} with DirectShow backend...')
    cap = cv2.VideoCapture(args.camera, cv2.CAP_DSHOW)
    
    if not cap.isOpened():
        print(f'DirectShow failed, trying default backend for camera {args.camera}...')
        cap = cv2.VideoCapture(args.camera)
        
    if not cap.isOpened():
        print(f'❌ Cannot open camera index {args.camera}')
        print('💡 Try running: python tools/simple_camera_check.py')
        return
    
    # Set buffer size for better performance
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    
    # Test initial frame capture
    print('[DEBUG] Testing initial frame capture...')
    ret, test_frame = cap.read()
    if not ret:
        print('❌ Camera opens but cannot capture frames')
        print('💡 Close other applications using the camera and try again')
        cap.release()
        return
    
    print(f'✅ Camera working! Resolution: {test_frame.shape}')
    print('🎥 CAMERA WINDOW OPENING - Look for "Tic Tac Toe" window!')
    print('SPACE = commit human move; ESC = quit')

    try:
        frame_count = 0
        game_started = False  # Track if colors have been detected
        
        while True:
            ok, frame = cap.read()
            if not ok:
                print('⚠️ Failed to read frame - retrying...')
                time.sleep(0.1)
                continue
            
            frame_count += 1
            if frame_count % 30 == 1:  # Show status every 30 frames
                if not game_started:
                    print(f'📹 Waiting for your first move to detect color... (frame {frame_count})')
                else:
                    print(f'📹 Camera feed active (frame {frame_count})')

            frame = detector.transform_frame(frame)
            if args.rotate180:
                frame = cv2.flip(frame, -1)

            x_range, y_range = draw_board_on_frame(frame, columns=config.GRID_COLS, rows=config.GRID_ROWS)
            
            # Detect both colors for automatic color assignment
            red_centers = detector.detect_color_centers(frame, 'red', min_rect_size=config.MIN_RECT_SIZE)
            blue_centers = detector.detect_color_centers(frame, 'blue', min_rect_size=config.MIN_RECT_SIZE)

            # Show color detection status
            if not game_started:
                # Pre-game: Show both colors being detected
                for (cx, cy) in red_centers:
                    cv2.circle(frame, (cx, cy), 8, (0, 0, 255), -1)  # Red
                    cv2.putText(frame, 'RED', (cx-20, cy-15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
                for (cx, cy) in blue_centers:
                    cv2.circle(frame, (cx, cy), 8, (255, 0, 0), -1)  # Blue
                    cv2.putText(frame, 'BLUE', (cx-25, cy-15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
                
                # Status overlay for color detection phase
                cv2.putText(frame, 'PLACE YOUR FIRST BLOCK & PRESS SPACE', 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                cv2.putText(frame, 'Robot will auto-detect your color!', 
                           (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
            else:
                # Post-detection: Show assigned colors
                human_centers = red_centers if human_color == 'red' else blue_centers
                comp_centers = blue_centers if human_color == 'red' else red_centers
                
                # Annotate with assigned colors
                h_bgr = (0, 0, 255) if human_color == 'red' else (255, 0, 0)
                c_bgr = (255, 0, 0) if human_color == 'red' else (0, 0, 255)
                for (cx, cy) in human_centers:
                    cv2.circle(frame, (cx, cy), 8, h_bgr, -1)
                    cv2.putText(frame, 'HUMAN', (cx-25, cy-15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, h_bgr, 2)
                for (cx, cy) in comp_centers:
                    cv2.circle(frame, (cx, cy), 8, c_bgr, -1)
                    cv2.putText(frame, 'ROBOT', (cx-25, cy-15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, c_bgr, 2)

                # Add status overlay with detected colors
                cv2.putText(frame, f'Human: {human_color.upper()} | Robot: {comp_color.upper()} (AUTO)', 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            cv2.putText(frame, 'SPACE=Move | ESC=Quit', 
                       (10, frame.shape[0]-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

            cv2.imshow('🤖 DOBOT TIC-TAC-TOE - Robot Workspace', frame)
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                break
            if key == ord(' '):
                if not game_started:
                    # First SPACE press: Auto-detect human color from first move
                    print('\n🔍 Detecting your color from your first move...')
                    time.sleep(0.1)  # Small delay for stable detection
                    
                    # Re-read frame for detection
                    ok, detection_frame = cap.read()
                    if ok:
                        detection_frame = detector.transform_frame(detection_frame)
                        if args.rotate180:
                            detection_frame = cv2.flip(detection_frame, -1)
                        
                        # Check both colors
                        red_centers = detector.detect_color_centers(detection_frame, 'red', min_rect_size=config.MIN_RECT_SIZE)
                        blue_centers = detector.detect_color_centers(detection_frame, 'blue', min_rect_size=config.MIN_RECT_SIZE)
                        
                        if red_centers and not blue_centers:
                            human_color = 'red'
                            comp_color = 'blue'
                            print(f'✅ AUTO-DETECTED: You are RED, Robot is BLUE')
                            game_started = True
                            
                            # Process the human's first move that was used for detection
                            h_idx = centers_to_board_indices(red_centers, x_range, y_range)
                            human_first_move = [(r, c) for (r, c) in h_idx if 0 <= r < 3 and 0 <= c < 3 and board[r][c] == ' ']
                            
                            if human_first_move:
                                r_h, c_h = human_first_move[0]
                                board[r_h][c_h] = 'X'
                                print(f'\n👤 YOUR FIRST MOVE (using {human_color.upper()} blocks)')
                                print('Human ->', (r_h, c_h))
                                print_board(board)
                                
                                # Robot makes its first move immediately
                                ai_move = find_best_move(board)
                                if ai_move:
                                    r_ai, c_ai = ai_move
                                    board[r_ai][c_ai] = 'O'
                                    print(f'\n🤖 ROBOT\'S FIRST MOVE (using {comp_color.upper()} blocks)')
                                    print('Computer ->', ai_move)
                                    print_board(board)
                                    print(f"🎯 Robot is picking up a {comp_color.upper()} block...")
                                    
                                    # Physical robot movement
                                    computer_pick_place(robot, comp_color, ai_move, pick_counts, args)
                                    
                                    if cross_check_winner(board, 'O'):
                                        print('🤖 Robot wins on first move!')
                                        print('Press ESC to exit...')
                                    elif is_board_full(board):
                                        print('🤝 Draw!')
                                        print('Press ESC to exit...')
                                        
                                print('\n🎮 Game started! Continue placing blocks and pressing SPACE')
                            
                        elif blue_centers and not red_centers:
                            human_color = 'blue'
                            comp_color = 'red'
                            print(f'✅ AUTO-DETECTED: You are BLUE, Robot is RED')
                            game_started = True
                            
                            # Process the human's first move that was used for detection
                            h_idx = centers_to_board_indices(blue_centers, x_range, y_range)
                            human_first_move = [(r, c) for (r, c) in h_idx if 0 <= r < 3 and 0 <= c < 3 and board[r][c] == ' ']
                            
                            if human_first_move:
                                r_h, c_h = human_first_move[0]
                                board[r_h][c_h] = 'X'
                                print(f'\n👤 YOUR FIRST MOVE (using {human_color.upper()} blocks)')
                                print('Human ->', (r_h, c_h))
                                print_board(board)
                                
                                # Robot makes its first move immediately
                                ai_move = find_best_move(board)
                                if ai_move:
                                    r_ai, c_ai = ai_move
                                    board[r_ai][c_ai] = 'O'
                                    print(f'\n🤖 ROBOT\'S FIRST MOVE (using {comp_color.upper()} blocks)')
                                    print('Computer ->', ai_move)
                                    print_board(board)
                                    print(f"🎯 Robot is picking up a {comp_color.upper()} block...")
                                    
                                    # Physical robot movement
                                    computer_pick_place(robot, comp_color, ai_move, pick_counts, args)
                                    
                                    if cross_check_winner(board, 'O'):
                                        print('🤖 Robot wins on first move!')
                                        print('Press ESC to exit...')
                                    elif is_board_full(board):
                                        print('🤝 Draw!')
                                        print('Press ESC to exit...')
                                        
                                print('\n🎮 Game started! Continue placing blocks and pressing SPACE')
                        elif red_centers and blue_centers:
                            print('⚠️ Both colors detected! Please place only ONE color first.')
                            continue
                        else:
                            print('⚠️ No blocks detected! Please place your first colored block and try again.')
                            continue
                    else:
                        print('⚠️ Failed to read detection frame')
                        continue
                else:
                    # Game is running: Process moves
                    human_centers = red_centers if human_color == 'red' else blue_centers
                    comp_centers = blue_centers if human_color == 'red' else red_centers
                    
                    # Validate human move
                    if not human_centers:
                        print(f'Place a {human_color.upper()} block then press SPACE')
                        continue
                    h_idx = centers_to_board_indices(human_centers, x_range, y_range)
                    c_idx = centers_to_board_indices(comp_centers, x_range, y_range)
                    human_empty = [(r, c) for (r, c) in h_idx if 0 <= r < 3 and 0 <= c < 3 and board[r][c] == ' ']
                    comp_on_empty = [(r, c) for (r, c) in c_idx if 0 <= r < 3 and 0 <= c < 3 and board[r][c] == ' ']

                    issues = []
                    if len(human_empty) > 1:
                        issues.append('Multiple plays detected, place only one piece')
                    if comp_on_empty:
                        issues.append(f'Wrong color used: {comp_on_empty}')
                    if issues:
                        for msg in issues:
                            print('Error:', msg)
                        continue
                    if not human_empty:
                        print('No valid human placement detected')
                        continue

                    r_h, c_h = human_empty[0]
                    board[r_h][c_h] = 'X'
                    print(f'\n👤 YOUR MOVE (using {human_color.upper()} blocks)')
                    print('Human ->', (r_h, c_h))
                    print_board(board)
                    if cross_check_winner(board, 'X'):
                        print('🏆 Player wins!')
                        break
                    if is_board_full(board):
                        print('🤝 Draw!')
                        break

                    ai_move = find_best_move(board)
                    if ai_move:
                        r_ai, c_ai = ai_move
                        board[r_ai][c_ai] = 'O'
                        print(f'\n🤖 ROBOT\'S TURN (using {comp_color.upper()} blocks)')
                        print('Computer ->', ai_move)
                        print_board(board)
                        print(f"🎯 Robot is automatically picking up a {comp_color.upper()} block...")
                        # Physical placement BEFORE outcome evaluation
                        computer_pick_place(robot, comp_color, ai_move, pick_counts, args)
                    if cross_check_winner(board, 'O'):
                        print('🏆 Computer wins!')
                        break
                    if is_board_full(board):
                        print('🤝 Draw!')
                        break
    finally:
        cap.release()
        cv2.destroyAllWindows()
        try:
            robot.disconnect()
        except Exception:
            pass


if __name__ == '__main__':
    main()
