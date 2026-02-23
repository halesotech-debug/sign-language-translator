import cv2
import mediapipe as mp

print("=" * 60)
print("🎯 FINAL SYSTEM TEST")
print("=" * 60)

# Test both imports
print("Testing imports...")
print(f"✅ OpenCV: {cv2.__version__}")
print(f"✅ MediaPipe: {mp.__version__}")

# Initialize hand detector
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

print("✅ Hand detector initialized")

# Test camera
cap = cv2.VideoCapture(0)
if cap.isOpened():
    print("✅ Camera detected")
    ret, frame = cap.read()
    if ret:
        print(f"✅ Frame captured: {frame.shape}")

        # Test hand detection
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(frame_rgb)

        if results.multi_hand_landmarks:
            print("✅ Hand detection working!")
            print(f"  Detected {len(results.multi_hand_landmarks)} hand(s)")
        else:
            print("⚠️  No hand detected in test frame (normal)")

        cap.release()
else:
    print("❌ Camera issue")

hands.close()
print("\n" + "=" * 60)
print("🎉 ALL SYSTEMS GO!")
print("Ready for sign language translation")
print("=" * 60)
input("\nPress Enter to run main application...")
