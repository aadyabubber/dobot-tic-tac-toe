"""Direct camera test using exact same logic as main.py"""

import cv2
import config
from detection import ObjectDetect
from game import draw_board_on_frame

def test_main_camera_logic():
    print("🔍 Testing exact camera logic from main.py")
    print("=" * 50)
    
    # Use same camera index as main.py
    camera_index = config.DEFAULT_CAMERA_INDEX
    print(f"📷 Using camera index: {camera_index}")
    
    # Initialize detection like main.py
    detector = ObjectDetect(camera_x=160, camera_y=15, port=None)
    
    # Open camera exactly like main.py
    print(f'[DEBUG] Attempting to open camera index {camera_index}')
    cap = cv2.VideoCapture(camera_index)
    
    if not cap.isOpened():
        print(f'❌ Cannot open camera index {camera_index}')
        print('🔍 Try different indices:')
        for i in range(3):
            test_cap = cv2.VideoCapture(i)
            if test_cap.isOpened():
                print(f'  ✅ Index {i} works')
                test_cap.release()
            else:
                print(f'  ❌ Index {i} fails')
        return
    else:
        print(f'✅ Camera {camera_index} opened successfully!')
        width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        print(f'📐 Camera resolution: {int(width)}x{int(height)}')
        
        # Test frame capture
        ret, test_frame = cap.read()
        if ret:
            print(f'✅ Successfully captured test frame: {test_frame.shape}')
        else:
            print('❌ Failed to capture test frame')
            cap.release()
            return
    
    print('\n🎮 Starting camera display loop...')
    print('Press ESC to quit, SPACE to test color detection')
    
    frame_count = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print('❌ Failed to read frame')
                break
            
            frame_count += 1
            
            # Apply same transforms as main.py
            frame = detector.transform_frame(frame)
            if config.CAMERA_ROTATE_180:
                frame = cv2.flip(frame, -1)
                if frame_count == 1:
                    print("🔄 Applied 180° rotation")
            
            # Draw grid like main.py
            x_range, y_range = draw_board_on_frame(frame, columns=config.GRID_COLS, rows=config.GRID_ROWS)
            
            # Show frame count occasionally
            if frame_count % 30 == 1:
                print(f"📷 Frame {frame_count}: Camera working")
            
            # Display the frame - this is where the window should appear
            cv2.imshow('Tic Tac Toe - Camera Test', frame)
            key = cv2.waitKey(1) & 0xFF
            
            if key == 27:  # ESC
                print("⏹️ ESC pressed - exiting")
                break
            elif key == ord(' '):  # SPACE
                print("🔍 Testing color detection...")
                red_centers = detector.detect_color_centers(frame, 'red', min_rect_size=config.MIN_RECT_SIZE)
                blue_centers = detector.detect_color_centers(frame, 'blue', min_rect_size=config.MIN_RECT_SIZE)
                print(f"  Red centers found: {len(red_centers)}")
                print(f"  Blue centers found: {len(blue_centers)}")
                
    except Exception as e:
        print(f"❌ Error in camera loop: {e}")
    
    finally:
        print(f"\n📊 Total frames processed: {frame_count}")
        cap.release()
        cv2.destroyAllWindows()
        print("✅ Camera test complete")

if __name__ == '__main__':
    test_main_camera_logic()