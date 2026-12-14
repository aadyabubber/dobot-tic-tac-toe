"""Minimal camera test for debugging main.py camera issues.

This script replicates exactly what main.py does for camera initialization
to help identify where the problem occurs.
"""

import cv2
import config
import argparse
from detection import ObjectDetect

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
    print("🔍 DEBUGGING CAMERA ISSUE IN MAIN.PY")
    print("=" * 50)
    
    # Parse args exactly like main.py
    args = parse_args()
    print(f"📷 Camera index from config: {config.DEFAULT_CAMERA_INDEX}")
    print(f"📷 Camera index from args: {args.camera}")
    print(f"🔄 Rotate 180: {args.rotate180}")
    
    # Initialize detection exactly like main.py
    print("\n🔧 Initializing ObjectDetect...")
    try:
        detector = ObjectDetect(camera_x=160, camera_y=15, port=None)
        print("✅ ObjectDetect initialized successfully")
    except Exception as e:
        print(f"❌ ObjectDetect initialization failed: {e}")
        return
    
    # Initialize camera exactly like main.py
    print(f"\n📹 Opening camera index {args.camera}...")
    cap = cv2.VideoCapture(args.camera)
    
    if not cap.isOpened():
        print(f"❌ Cannot open camera index {args.camera}")
        print("\n🔍 TROUBLESHOOTING:")
        print("1. Check if another program is using the camera")
        print("2. Try different camera index with --camera 0 or --camera 1")
        print("3. Close any video conferencing apps")
        return
    else:
        print("✅ Camera opened successfully!")
        
        # Get camera properties
        width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        fps = cap.get(cv2.CAP_PROP_FPS)
        print(f"📐 Camera resolution: {int(width)}x{int(height)}")
        print(f"🎬 Camera FPS: {fps}")
    
    print("\n🎮 Starting camera loop (ESC to quit)...")
    frame_count = 0
    
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print('❌ Failed to read frame')
                break
            
            frame_count += 1
            
            # Apply transform exactly like main.py
            frame = detector.transform_frame(frame)
            if args.rotate180:
                frame = cv2.flip(frame, -1)
                print("🔄 Applied 180° rotation")
            
            # Show basic info every 30 frames
            if frame_count % 30 == 1:
                print(f"📷 Frame {frame_count}: {frame.shape} captured successfully")
            
            # Display the frame
            cv2.imshow('Camera Debug - Press ESC to quit', frame)
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                print("⏹️ ESC pressed - exiting")
                break
                
    except Exception as e:
        print(f"❌ Error in camera loop: {e}")
    
    finally:
        print(f"\n📊 Total frames captured: {frame_count}")
        cap.release()
        cv2.destroyAllWindows()
        print("✅ Camera released and windows closed")

if __name__ == '__main__':
    main()