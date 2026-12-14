"""Advanced camera identification - determines which is laptop vs Dobot camera."""

import cv2
import time

def identify_cameras():
    print("🔍 ADVANCED CAMERA IDENTIFICATION")
    print("=" * 60)
    
    cameras_found = []
    
    # Test cameras 0-4 thoroughly
    for i in range(5):
        print(f"\n📷 Testing Camera Index {i}:")
        print("-" * 30)
        
        cap = cv2.VideoCapture(i)
        if not cap.isOpened():
            print(f"❌ Camera {i}: Not available")
            continue
            
        # Get camera properties
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        
        # Try to capture a frame
        ret, frame = cap.read()
        if not ret:
            print(f"❌ Camera {i}: Opens but can't capture frames")
            cap.release()
            continue
            
        print(f"✅ Camera {i}: {width}x{height} @ {fps}fps")
        
        # Store camera info
        cameras_found.append({
            'index': i,
            'resolution': f"{width}x{height}",
            'fps': fps,
            'total_pixels': width * height
        })
        
        # Show preview window for 3 seconds
        window_name = f'Camera {i} Preview - Is this your DOBOT camera?'
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(window_name, 640, 480)
        
        print(f"🎥 Showing 3-second preview...")
        print(f"   Look at window: '{window_name}'")
        print("   👀 Does this show your DOBOT workspace or laptop webcam?")
        
        start_time = time.time()
        frame_count = 0
        
        while time.time() - start_time < 3:
            ret, frame = cap.read()
            if ret:
                frame_count += 1
                # Add identification text
                cv2.putText(frame, f'CAMERA INDEX {i}', (20, 40), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
                cv2.putText(frame, f'{width}x{height} @ {fps}fps', (20, 80), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
                cv2.putText(frame, 'Is this your DOBOT camera?', (20, 120), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                
                cv2.imshow(window_name, frame)
                cv2.waitKey(30)
        
        cv2.destroyWindow(window_name)
        cap.release()
        
        print(f"   📊 Captured {frame_count} frames in 3 seconds")
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 CAMERA IDENTIFICATION SUMMARY")
    print("=" * 60)
    
    if not cameras_found:
        print("❌ No working cameras found!")
        return
    
    print(f"✅ Found {len(cameras_found)} working cameras:")
    
    for cam in cameras_found:
        print(f"\n📷 Camera Index {cam['index']}:")
        print(f"   Resolution: {cam['resolution']}")
        print(f"   FPS: {cam['fps']}")
        print(f"   Total pixels: {cam['total_pixels']:,}")
        
        # Make educated guesses
        if cam['total_pixels'] >= 1920*1080:
            print("   🤔 Likely: High-res external camera")
        elif cam['resolution'] == "640x480":
            print("   🤔 Likely: Standard webcam or external camera")
        elif "1280x720" in cam['resolution']:
            print("   🤔 Likely: HD webcam")
    
    print(f"\n💡 RECOMMENDATION:")
    print("   Based on the previews you just saw:")
    print("   1. Identify which camera showed your DOBOT workspace")
    print("   2. Note that camera's index number")
    print("   3. Update config.py DEFAULT_CAMERA_INDEX to that number")
    
    # Interactive selection
    print(f"\n❓ QUESTION: Which camera index showed your DOBOT workspace?")
    try:
        dobot_index = input("Enter the camera index (0-4) for your DOBOT camera: ").strip()
        if dobot_index.isdigit() and 0 <= int(dobot_index) <= 4:
            print(f"\n✅ You identified Camera Index {dobot_index} as your DOBOT camera")
            print(f"📝 Update your config.py file:")
            print(f"   DEFAULT_CAMERA_INDEX = {dobot_index}")
            return int(dobot_index)
        else:
            print("❌ Invalid input")
    except:
        print("❌ Input error")
    
    return None

if __name__ == '__main__':
    dobot_camera = identify_cameras()
    if dobot_camera is not None:
        print(f"\n🎯 Your DOBOT camera is at index: {dobot_camera}")
    else:
        print("\n❌ Could not determine DOBOT camera index")