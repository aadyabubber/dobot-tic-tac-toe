"""Force camera window test - makes window more visible and prominent."""

import cv2
import time

def test_camera_window():
    print("🔍 TESTING CAMERA WINDOW VISIBILITY")
    print("=" * 50)
    
    # Open camera index 1 (your Dobot camera)
    print("📷 Opening camera index 1...")
    cap = cv2.VideoCapture(1)
    
    if not cap.isOpened():
        print("❌ Camera 1 failed to open")
        return
    
    print("✅ Camera 1 opened successfully!")
    
    # Set window properties to make it more visible
    window_name = 'DOBOT CAMERA TEST - LOOK FOR THIS WINDOW'
    
    # Create window with specific properties
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(window_name, 800, 600)  # Make it larger
    
    print("\n🎥 CAMERA WINDOW SHOULD NOW BE VISIBLE!")
    print("📋 Window name: 'DOBOT CAMERA TEST - LOOK FOR THIS WINDOW'")
    print("🔍 If you don't see it:")
    print("   1. Check taskbar for the window")
    print("   2. Press Alt+Tab to cycle through windows")
    print("   3. Look for any OpenCV windows")
    print("\n⌨️ Controls:")
    print("   - Press 'q' to quit")
    print("   - Press 's' to take screenshot")
    print("   - Press 'f' to toggle fullscreen")
    
    frame_count = 0
    fullscreen = False
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("❌ Failed to capture frame")
                break
            
            frame_count += 1
            
            # Add large text overlay to make it obvious
            cv2.putText(frame, 'DOBOT CAMERA FEED', (50, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 3)
            cv2.putText(frame, f'Frame: {frame_count}', (50, 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            cv2.putText(frame, 'Press Q to quit', (50, 150), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            
            # Show the frame
            cv2.imshow(window_name, frame)
            
            # Try to bring window to front every 30 frames
            if frame_count % 30 == 1:
                try:
                    cv2.setWindowProperty(window_name, cv2.WND_PROP_TOPMOST, 1)
                    cv2.setWindowProperty(window_name, cv2.WND_PROP_TOPMOST, 0)
                except:
                    pass
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("✅ Q pressed - exiting")
                break
            elif key == ord('s'):
                filename = f'dobot_camera_screenshot_{frame_count}.jpg'
                cv2.imwrite(filename, frame)
                print(f"📸 Screenshot saved: {filename}")
            elif key == ord('f'):
                if fullscreen:
                    cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_NORMAL)
                    fullscreen = False
                    print("🔲 Windowed mode")
                else:
                    cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
                    fullscreen = True
                    print("🖥️ Fullscreen mode")
                    
    except Exception as e:
        print(f"❌ Error: {e}")
    
    finally:
        print(f"\n📊 Processed {frame_count} frames")
        cap.release()
        cv2.destroyAllWindows()
        print("✅ Camera test completed")

if __name__ == '__main__':
    test_camera_window()