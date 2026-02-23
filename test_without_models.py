import cv2
import mediapipe as mp
import numpy as np

print("Sign Language Translator - Camera Test")
print("=" * 50)

# Initialize MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)
mp_draw = mp.solutions.drawing_utils

# Open camera
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Cannot open camera!")
    exit()

print("✅ Camera opened successfully")
print("Show your hand gestures to the camera")
print("Press 'q' to quit")

# Store last few predictions for smoothing
predictions = []
max_predictions = 5

# Mock predictions for demo
MOCK_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
MOCK_WORDS = ["HELLO", "THANK", "YOU", "PLEASE", "YES", "NO", "HELP"]

mode = "alphabet"  # or "words"
current_prediction = "Show hand"
confidence = 0.0

while True:
    success, img = cap.read()
    if not success:
        continue

    # Flip for mirror effect
    img = cv2.flip(img, 1)

    # Convert to RGB
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    # Draw hand landmarks
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)

        # Mock prediction when hand is detected
        import random

        if random.random() > 0.8:  # 20% chance to "predict"
            if mode == "alphabet":
                current_prediction = random.choice(MOCK_ALPHABET)
            else:
                current_prediction = random.choice(MOCK_WORDS)
            confidence = random.uniform(0.7, 0.95)

    # Draw UI
    h, w, _ = img.shape

    # Mode indicator
    cv2.putText(img, f"MODE: {mode.upper()}", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

    # Prediction
    cv2.putText(img, f"Gesture: {current_prediction}", (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    # Confidence
    cv2.putText(img, f"Confidence: {confidence:.1%}", (20, 120),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 200, 0), 2)

    # Instructions
    cv2.putText(img, "Press: A=Alphabet, W=Words, Q=Quit", (20, h - 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1)
    cv2.putText(img, "Note: Using mock predictions (train models for real detection)",
                (20, h - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 100, 255), 1)

    # Show image
    cv2.imshow("Sign Language Translator (DEMO MODE)", img)

    # Handle key presses
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('a'):
        mode = "alphabet"
        current_prediction = "Show alphabet sign"
    elif key == ord('w'):
        mode = "words"
        current_prediction = "Show word sign"

cap.release()
cv2.destroyAllWindows()

print("\n" + "=" * 50)
print("Demo completed!")
print("\nTo use real sign recognition:")
print("1. Run: python collect_data.py")
print("2. Run: python train_model.py")
print("3. Run: python main.py")
print("\n" + "=" * 50)