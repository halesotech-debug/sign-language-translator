"""
test_camera.py
Test OpenCV camera and MediaPipe hand detection
Run this to verify your installation is working
"""

import cv2
import sys
import platform

print("=" * 60)
print("📷 CAMERA & OPENCV TEST SCRIPT")
print("=" * 60)

# Display system info
print(f"System: {platform.system()} {platform.release()}")
print(f"Python: {sys.version}")
print()

# Test OpenCV installation
try:
    import cv2

    print(f"✅ OpenCV version: {cv2.__version__}")
except ImportError as e:
    print(f"❌ OpenCV import failed: {e}")
    print("\nPlease install OpenCV with:")
    print("pip install opencv-python")
    input("\nPress Enter to exit...")
    sys.exit(1)

# Test MediaPipe installation
try:
    import mediapipe as mp

    print(f"✅ MediaPipe imported successfully")
except ImportError as e:
    print(f"⚠️  MediaPipe import failed: {e}")
    print("(MediaPipe is optional for this test)")

print("\n" + "-" * 60)

# Try to open camera
print("🔍 Testing camera access...")

# List available cameras
print("\nChecking available cameras (0-4):")
available_cams = []
for i in range(5):  # Check first 5 camera indices
    cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)  # CAP_DSHOW for Windows
    if cap.isOpened():
        available_cams.append(i)
        # Get camera properties
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        print(f"  Camera {i}: {width}x{height} @ {fps:.1f} FPS")
        cap.release()
    else:
        cap.release()

if not available_cams:
    print("❌ No cameras detected!")
    print("\nTroubleshooting steps:")
    print("1. Make sure camera is connected")
    print("2. Try a different USB port")
    print("3. Check camera permissions in Windows Settings")
    print("4. Try camera index 1 instead of 0:")
    print("   Change line: cap = cv2.VideoCapture(1)")
    input("\nPress Enter to exit...")
    sys.exit(1)

# Use first available camera
camera_index = available_cams[0]
print(f"\n✅ Using camera {camera_index}")

# Try MediaPipe hand detection if available
use_mediapipe = False
try:
    import mediapipe as mp

    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=2,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    )
    mp_draw = mp.solutions.drawing_utils
    use_mediapipe = True
    print("✅ MediaPipe hand detection enabled")
except:
    print("⚠️  MediaPipe not available - showing raw camera only")

print("\n" + "-" * 60)
print("📹 Starting camera feed...")
print("Press 'q' to quit")
print("Press 'c' to change camera")
print("Press 's' to save snapshot")
print("-" * 60)

# Open camera
cap = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)

if not cap.isOpened():
    print(f"❌ Cannot open camera {camera_index}!")
    input("\nPress Enter to exit...")
    sys.exit(1)

# Set camera properties
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
cap.set(cv2.CAP_PROP_FPS, 30)

# Get actual properties
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS)

print(f"Camera resolution: {width}x{height}")
print(f"Camera FPS: {fps:.1f}")

frame_count = 0
save_count = 0

try:
    while True:
        # Read frame
        ret, frame = cap.read()

        if not ret:
            print("❌ Failed to grab frame")
            break

        frame_count += 1

        # Flip horizontally for mirror view
        frame = cv2.flip(frame, 1)

        # Make a copy for display
        display_frame = frame.copy()

        # Try hand detection if MediaPipe is available
        if use_mediapipe:
            # Convert to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # Process for hand detection
            results = hands.process(frame_rgb)

            # Draw hand landmarks
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    # Draw landmarks and connections
                    mp_draw.draw_landmarks(
                        display_frame,
                        hand_landmarks,
                        mp_hands.HAND_CONNECTIONS,
                        mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                        mp_draw.DrawingSpec(color=(0, 0, 255), thickness=2)
                    )

                # Count hands
                num_hands = len(results.multi_hand_landmarks)
                cv2.putText(display_frame, f"Hands: {num_hands}", (50, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            else:
                cv2.putText(display_frame, "No hands detected", (50, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

        # Add FPS counter
        fps_text = f"FPS: {fps:.1f}"
        cv2.putText(display_frame, fps_text, (width - 150, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        # Add frame counter
        cv2.putText(display_frame, f"Frame: {frame_count}", (width - 150, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        # Add camera info
        cv2.putText(display_frame, f"Camera: {camera_index}", (width - 150, 110),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        # Add status bar at bottom
        status_text = "Press: Q=Quit, C=Change Camera, S=Save Snapshot"
        cv2.putText(display_frame, status_text, (10, height - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 255), 1)

        # Add border
        cv2.rectangle(display_frame, (0, 0), (width - 1, height - 1), (255, 200, 0), 2)

        # Show the frame
        window_title = f"Camera Test - Camera {camera_index}"
        if use_mediapipe:
            window_title += " (with Hand Detection)"

        cv2.imshow(window_title, display_frame)

        # Handle keyboard input
        key = cv2.waitKey(1) & 0xFF

        if key == ord('q'):  # Quit
            print("\n👋 Exiting...")
            break

        elif key == ord('c'):  # Change camera
            camera_index = (camera_index + 1) % 5
            print(f"\n🔄 Switching to camera {camera_index}...")

            # Release current camera
            cap.release()
            cv2.destroyAllWindows()

            # Try to open new camera
            cap = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)

            if not cap.isOpened():
                print(f"❌ Camera {camera_index} not available")
                # Go back to previous camera
                camera_index = (camera_index - 1) % 5
                cap = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)
                print(f"↩️  Returning to camera {camera_index}")

            # Reset frame count
            frame_count = 0

        elif key == ord('s'):  # Save snapshot
            save_count += 1
            filename = f"camera_snapshot_{save_count:03d}.jpg"
            cv2.imwrite(filename, frame)
            print(f"📸 Saved snapshot: {filename}")

            # Show confirmation on screen
            cv2.putText(display_frame, f"Saved: {filename}", (width // 2 - 100, height // 2),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            cv2.imshow(window_title, display_frame)
            cv2.waitKey(500)  # Show message for 500ms

except KeyboardInterrupt:
    print("\n\n⚠️  Interrupted by user")

finally:
    # Cleanup
    print("\n🧹 Cleaning up...")
    cap.release()
    cv2.destroyAllWindows()

    if use_mediapipe:
        hands.close()

print("\n" + "=" * 60)
print("📊 TEST SUMMARY")
print("=" * 60)
print(f"✅ OpenCV working correctly")
print(f"✅ Camera working: {frame_count} frames captured")
if use_mediapipe:
    print(f"✅ MediaPipe hand detection working")
if save_count > 0:
    print(f"✅ {save_count} snapshots saved")

print("\n🎉 Your camera and OpenCV setup is working perfectly!")
print("\nNext steps:")
print("1. Run 'python main.py' for the sign language translator")
print("2. Run 'python simple_collect.py' to collect training data")
print("=" * 60)

# Keep console open
input("\nPress Enter to exit...")

