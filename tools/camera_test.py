"""Camera Test Script - Test external camera connectivity and functionality.

This script helps diagnose camera issues by:
1. Testing multiple camera indices (0-5)
2. Showing camera properties and capabilities
3. Displaying live feed if camera works
4. Testing different DirectShow/Media Foundation backends on Windows
"""

import cv2
import sys
import time

def test_camera_index(index, backend=None):
    """Test a specific camera index with optional backend."""
    print(f"\n{'='*50}")
    print(f"Testing Camera Index: {index}")
    if backend:
        print(f"Backend: {backend}")
    print('='*50)
    
    try:
        # Create VideoCapture with or without backend
        if backend:
            cap = cv2.VideoCapture(index, backend)
        else:
            cap = cv2.VideoCapture(index)
        
        # Check if camera opened
        if not cap.isOpened():
            print(f"❌ Camera {index} could not be opened")
            cap.release()
            return False
        
        print(f"✅ Camera {index} opened successfully!")
        
        # Get camera properties
        width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        fps = cap.get(cv2.CAP_PROP_FPS)
        
        print(f"📐 Resolution: {int(width)}x{int(height)}")
        print(f"🎬 FPS: {fps}")
        
        # Try to read a frame
        ret, frame = cap.read()
        if ret:
            print(f"✅ Successfully captured frame: {frame.shape}")
            
            # Show live preview for 3 seconds
            print("📺 Showing live preview for 3 seconds...")
            print("   Press 'q' to quit early, or wait 3 seconds")
            
            start_time = time.time()
            while time.time() - start_time < 3:
                ret, frame = cap.read()
                if ret:
                    cv2.imshow(f'Camera {index} Test', frame)
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
                else:
                    print("⚠️ Failed to read frame during preview")
                    break
            
            cv2.destroyAllWindows()
            cap.release()
            return True
        else:
            print("❌ Failed to capture frame")
            cap.release()
            return False
            
    except Exception as e:
        print(f"❌ Error with camera {index}: {e}")
        return False

def main():
    print("🎥 CAMERA DIAGNOSTIC TOOL")
    print("🤖 Testing external camera for Dobot Tic-Tac-Toe system")
    print("\nThis will test camera indices 0-5 with different backends...")
    
    # Test basic camera indices
    working_cameras = []
    
    print("\n" + "="*60)
    print("PHASE 1: Testing Basic Camera Indices (0-5)")
    print("="*60)
    
    for i in range(6):
        if test_camera_index(i):
            working_cameras.append(i)
    
    # Test with DirectShow backend (Windows specific)
    print("\n" + "="*60)
    print("PHASE 2: Testing with DirectShow Backend (Windows)")
    print("="*60)
    
    directshow_cameras = []
    for i in range(3):
        try:
            if test_camera_index(i, cv2.CAP_DSHOW):
                directshow_cameras.append(i)
        except:
            print(f"DirectShow not available for index {i}")
    
    # Summary
    print("\n" + "="*60)
    print("📊 CAMERA TEST SUMMARY")
    print("="*60)
    
    if working_cameras:
        print(f"✅ Working cameras found at indices: {working_cameras}")
        print(f"🎯 Recommended: Use camera index {working_cameras[0]} in your config.py")
        
        if directshow_cameras:
            print(f"🔧 DirectShow compatible: {directshow_cameras}")
            print("💡 For better performance, consider using DirectShow backend")
    else:
        print("❌ No working cameras found!")
        print("\n🔍 TROUBLESHOOTING STEPS:")
        print("1. Check if camera is physically connected")
        print("2. Check if camera drivers are installed")
        print("3. Close other applications using the camera (Zoom, Teams, etc.)")
        print("4. Try different USB ports")
        print("5. Check Windows Device Manager for camera devices")
        print("6. Test camera with Windows Camera app first")
    
    print(f"\n📝 Your current config.py setting: DEFAULT_CAMERA_INDEX = 1")
    if 1 in working_cameras:
        print("✅ Your config matches a working camera!")
    else:
        if working_cameras:
            print(f"⚠️ Consider changing to index {working_cameras[0]} in config.py")
        else:
            print("❌ No cameras work - hardware/driver issue likely")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️ Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
    finally:
        cv2.destroyAllWindows()
        print("\n🏁 Camera test complete!")