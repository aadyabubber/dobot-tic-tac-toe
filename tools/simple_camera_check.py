"""Quick camera fix test for DirectShow frame reading issues."""

import cv2
import time

def test_camera_reading():
    print("🔧 CAMERA READING FIX TEST")
    print("=" * 40)
    
    # Try different camera indices with DirectShow
    for cam_idx in [0, 1, 2]:
        print(f"\n📷 Testing Camera {cam_idx} with DirectShow...")
        
        cap = cv2.VideoCapture(cam_idx, cv2.CAP_DSHOW)
        if not cap.isOpened():
            print(f"❌ Camera {cam_idx} failed to open")
            continue
            
        print(f"✅ Camera {cam_idx} opened")
        
        # Set buffer size to reduce latency
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        
        # Try to read frames with retries
        success_count = 0
        for attempt in range(10):
            ret, frame = cap.read()
            if ret:
                success_count += 1
                print(f"✅ Frame {attempt + 1}: SUCCESS - {frame.shape}")
                
                # Show the frame
                cv2.imshow(f'Camera {cam_idx} Test - Is this your Dobot?', frame)
                cv2.waitKey(200)
                
                if success_count >= 5:  # Show 5 successful frames
                    print(f"✅ Camera {cam_idx} is working reliably!")
                    break
            else:
                print(f"❌ Frame {attempt + 1}: FAILED")
                time.sleep(0.1)
        
        cap.release()
        cv2.destroyAllWindows()
        
        # Ask user if this was the right camera
        if success_count >= 3:
            print(f"\nCamera {cam_idx} captured {success_count}/10 frames successfully")
            response = input(f"Was Camera {cam_idx} showing your Dobot workspace? (y/n): ").strip().lower()
            if response == 'y':
                print(f"🎯 Great! Camera {cam_idx} is your Dobot camera")
                return cam_idx
    
    print("❌ No reliable camera found")
    return None

if __name__ == '__main__':
    dobot_camera = test_camera_reading()
    if dobot_camera is not None:
        print(f"\n🔧 Update your config.py:")
        print(f"DEFAULT_CAMERA_INDEX = {dobot_camera}")
        
        # Automatically update config.py
        try:
            with open('config.py', 'r') as f:
                content = f.read()
            
            # Replace the camera index
            import re
            content = re.sub(r'DEFAULT_CAMERA_INDEX = \d+', f'DEFAULT_CAMERA_INDEX = {dobot_camera}', content)
            
            with open('config.py', 'w') as f:
                f.write(content)
                
            print(f"✅ config.py updated automatically!")
        except Exception as e:
            print(f"⚠️ Could not auto-update config.py: {e}")
    else:
        print("\n💡 Try closing other applications using the camera")