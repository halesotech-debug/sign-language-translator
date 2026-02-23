"""
RUN_NOW.PY - Immediate working sign language translator
No models needed - runs in demo mode
"""
import cv2
import mediapipe as mp
import numpy as np
import random

print("🚀 SIGN LANGUAGE TRANSLATOR - LIVE DEMO")
print("=" * 60)

# Initialize hand detection
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

# Signs data
ALPHABET = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
WORDS = ["HELLO", "THANK", "YOU", "PLEASE", "YES", "NO", "HELP", "WATER", "FOOD", "SORRY"]

# App state
mode = "alphabet"  # "alphabet" or "words"
current_sign = "Show hand"
confidence = 0.0
sentence = []
prediction_history = []

# Open camera
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ Cannot open camera!")
    exit()

print("\n" + "=" * 60)
print("CONTROLS:")
print("  A - Alphabet mode (A-Z)")
print("  W - Words mode (common words)")
print("  SPACE - Add current sign to sentence")
print("  C - Clear sentence")
print("  S - Save sentence")
print("  Q - Quit")
print("=" * 60)
print("\nStarting translation...")

frame_count = 0
last_prediction_time = 0

while True:
    success, frame = cap.read()
    if not success:
        continue

    frame_count += 1
    frame = cv2.flip(frame, 1)
    h, w = frame.shape[:2]

    # Process for hand detection
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(frame_rgb)

    # Draw hand landmarks
    hand_detected = False
    if results.multi_hand_landmarks:
        hand_detected = True
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(
                frame, hand_landmarks, mp_hands.HAND_CONNECTIONS,
                mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                mp_draw.DrawingSpec(color=(0, 0, 255), thickness=2)
            )

    # "Predict" signs (mock for demo)
    if hand_detected and frame_count % 30 == 0:  # Every ~1 second at 30fps
        if random.random() > 0.3:  # 70% chance to "predict"
            if mode == "alphabet":
                current_sign = random.choice(ALPHABET)
            else:
                current_sign = random.choice(WORDS)
            confidence = random.uniform(0.7, 0.95)
            prediction_history.append(current_sign)

            # Keep only last 5 predictions
            if len(prediction_history) > 5:
                prediction_history.pop(0)

    # Draw UI
    # 1. Mode indicator
    mode_color = (0, 255, 255)  # Yellow
    mode_text = f"MODE: {mode.upper()} (DEMO)"
    cv2.putText(frame, mode_text, (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1, mode_color, 2)

    # 2. Current sign
    sign_color = (0, 255, 0) if hand_detected else (0, 0, 255)
    cv2.putText(frame, f"SIGN: {current_sign}", (30, 100),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, sign_color, 3)

    # 3. Confidence
    if confidence > 0:
        cv2.putText(frame, f"Confidence: {confidence:.1%}", (30, 150),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 200, 0), 2)

    # 4. Hand status
    status = "HAND DETECTED" if hand_detected else "SHOW HAND"
    status_color = (0, 255, 0) if hand_detected else (0, 0, 255)
    cv2.putText(frame, status, (w - 300, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, status_color, 2)

    # 5. Current sentence
    if sentence:
        sentence_text = "Sentence: " + " ".join(sentence)
        cv2.putText(frame, sentence_text, (30, 200),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2)

    # 6. Recent predictions
    if prediction_history:
        pred_text = "Recent: " + ", ".join(prediction_history)
        cv2.putText(frame, pred_text, (30, 240),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 255), 1)

    # 7. Instructions
    instructions = [
        "A=Alphabet  W=Words  SPACE=Add  C=Clear  S=Save  Q=Quit",
        "DEMO MODE: Shows mock predictions. Collect data to train real model."
    ]

    for i, line in enumerate(instructions):
        y_pos = h - 60 + (i * 25)
        cv2.putText(frame, line, (30, y_pos),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    # 8. Frame counter
    cv2.putText(frame, f"Frame: {frame_count}", (w - 150, h - 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)

    # Show frame
    cv2.imshow("Sign Language Translator - LIVE DEMO", frame)

    # Handle keys
    key = cv2.waitKey(1) & 0xFF

    if key == ord('q'):
        break
    elif key == ord('a'):
        mode = "alphabet"
        current_sign = "Show alphabet sign"
        prediction_history = []
        print("Switched to ALPHABET mode")
    elif key == ord('w'):
        mode = "words"
        current_sign = "Show word sign"
        prediction_history = []
        print("Switched to WORDS mode")
    elif key == ord(' '):  # Space
        if current_sign not in ["Show hand", "Show alphabet sign", "Show word sign"]:
            sentence.append(current_sign)
            print(f"Added to sentence: {current_sign}")
    elif key == ord('c'):
        sentence = []
        print("Sentence cleared")
    elif key == ord('s'):
        if sentence:
            full_sentence = " ".join(sentence)
            print(f"\n💾 SAVED SENTENCE: {full_sentence}")
            with open("translations.txt", "a", encoding="utf-8") as f:
                f.write(full_sentence + "\n")
            sentence = []

# Cleanup
cap.release()
cv2.destroyAllWindows()
hands.close()

print("\n" + "=" * 60)
print("SESSION SUMMARY")
print("=" * 60)
print(f"Frames processed: {frame_count}")

if os.path.exists("translations.txt"):
    print("\n📄 Saved translations:")
    with open("translations.txt", "r", encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            print(f"  {i}. {line.strip()}")

print("\n🎉 Demo completed successfully!")
print("\nTo train REAL sign recognition:")
print("1. Run: python collect_data.py")
print("2. Run: python train_model.py")
print("3. Run the real version: python main.py")
print("=" * 60)
