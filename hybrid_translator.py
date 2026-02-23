"""
HYBRID TRANSLATOR - Uses MediaPipe if available, falls back to simple detection
"""
import cv2
import numpy as np
import random
import time
import os

print("=" * 60)
print("🤝 HYBRID SIGN LANGUAGE TRANSLATOR")
print("=" * 60)

# Try to import MediaPipe
USE_MEDIAPIPE = False
mp_hands = None
mp_draw = None
hands = None

try:
    import mediapipe as mp

    if hasattr(mp, 'solutions'):
        mp_hands = mp.solutions.hands
        mp_draw = mp.solutions.drawing_utils
        USE_MEDIAPIPE = True
        print("✅ MediaPipe loaded successfully!")
    else:
        # Try alternative import
        from mediapipe.python.solutions import hands as mp_hands_alt
        from mediapipe.python.solutions import drawing_utils as mp_draw_alt

        mp_hands = mp_hands_alt
        mp_draw = mp_draw_alt
        USE_MEDIAPIPE = True
        print("✅ MediaPipe loaded (alternative import)!")
except Exception as e:
    print(f"⚠️  MediaPipe not available: {e}")
    print("   Using simple hand detection instead")

# Initialize MediaPipe if available
if USE_MEDIAPIPE:
    try:
        hands = mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        print("✅ Hand detector initialized")
    except Exception as e:
        print(f"❌ Failed to initialize MediaPipe: {e}")
        USE_MEDIAPIPE = False

# Signs database
ALPHABET = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
WORDS = ["HELLO", "THANK", "YOU", "PLEASE", "YES", "NO", "HELP", "WATER", "FOOD", "SORRY"]


class HybridTranslator:
    def __init__(self):
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("❌ Cannot open camera!")
            exit()

        self.mode = "alphabet"
        self.current_sign = "Show hand"
        self.confidence = 0.0
        self.sentence = []
        self.history = []
        self.frame_count = 0

        # For mock predictions
        self.prediction_buffer = []
        self.last_prediction_time = 0

        print(f"\nUsing {'MediaPipe' if USE_MEDIAPIPE else 'Simple'} detection")

    def detect_hand(self, frame):
        """Detect hand using available method"""
        if USE_MEDIAPIPE and hands:
            # Use MediaPipe
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(frame_rgb)

            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    mp_draw.draw_landmarks(
                        frame, hand_landmarks, mp_hands.HAND_CONNECTIONS,
                        mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2),
                        mp_draw.DrawingSpec(color=(0, 0, 255), thickness=2)
                    )

                # Extract landmarks for real detection (in future)
                hand = results.multi_hand_landmarks[0]
                h, w, _ = frame.shape
                landmarks = []
                for lm in hand.landmark:
                    landmarks.append([lm.x * w, lm.y * h])

                return True, landmarks
            return False, None

        else:
            # Use simple color-based detection
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            lower_skin = np.array([0, 20, 70], dtype=np.uint8)
            upper_skin = np.array([20, 255, 255], dtype=np.uint8)
            mask = cv2.inRange(hsv, lower_skin, upper_skin)

            # Find contours
            contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

            hand_detected = False
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 1000:
                    hand_detected = True
                    cv2.drawContours(frame, [contour], -1, (0, 255, 0), 2)

                    # Bounding box
                    x, y, w, h = cv2.boundingRect(contour)
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)

            return hand_detected, None

    def predict_sign(self, hand_detected, landmarks=None):
        """Predict sign (mock for now, real in future)"""
        current_time = time.time()

        # Only predict every 1.5 seconds if hand is detected
        if hand_detected and (current_time - self.last_prediction_time > 1.5):
            self.last_prediction_time = current_time

            # Mock prediction
            if random.random() > 0.3:  # 70% chance
                if self.mode == "alphabet":
                    sign = random.choice(ALPHABET)
                else:
                    sign = random.choice(WORDS)

                confidence = random.uniform(0.7, 0.95)

                # Add to buffer for smoothing
                self.prediction_buffer.append((sign, confidence))
                if len(self.prediction_buffer) > 5:
                    self.prediction_buffer.pop(0)

                # Get most confident prediction from buffer
                if self.prediction_buffer:
                    self.prediction_buffer.sort(key=lambda x: x[1], reverse=True)
                    self.current_sign, self.confidence = self.prediction_buffer[0]

                    print(f"  ✨ Detected: {self.current_sign} ({self.confidence:.1%})")
                    return True

        return False

    def run(self):
        """Main loop"""
        print("\n" + "=" * 60)
        print("CONTROLS:")
        print("  A - Alphabet mode")
        print("  W - Words mode")
        print("  SPACE - Add to sentence")
        print("  C - Clear sentence")
        print("  S - Save sentence")
        print("  Q - Quit")
        print("=" * 60)
        print("\n🎬 Starting translation...")

        while True:
            ret, frame = self.cap.read()
            if not ret:
                break

            self.frame_count += 1
            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]

            # Detect hand
            hand_detected, landmarks = self.detect_hand(frame)

            # Predict sign
            self.predict_sign(hand_detected, landmarks)

            # Draw UI
            self.draw_ui(frame, hand_detected, h, w)

            # Show frame
            cv2.imshow(f"Sign Language Translator ({'MediaPipe' if USE_MEDIAPIPE else 'Simple'})", frame)

            # Handle keys
            key = cv2.waitKey(1) & 0xFF

            if key == ord('q'):
                break
            elif key == ord('a'):
                self.mode = "alphabet"
                self.current_sign = "Show alphabet sign"
                self.prediction_buffer = []
                print("📘 Switched to ALPHABET mode")
            elif key == ord('w'):
                self.mode = "words"
                self.current_sign = "Show word sign"
                self.prediction_buffer = []
                print("📗 Switched to WORDS mode")
            elif key == ord(' '):
                if self.current_sign not in ["Show hand", "Show alphabet sign", "Show word sign"]:
                    self.sentence.append(self.current_sign)
                    print(f"➕ Added: {self.current_sign}")
            elif key == ord('c'):
                self.sentence = []
                print("🗑️  Sentence cleared")
            elif key == ord('s'):
                if self.sentence:
                    full_sentence = " ".join(self.sentence)
                    self.history.append(full_sentence)

                    # Save to file
                    with open("translations.txt", "a", encoding="utf-8") as f:
                        f.write(f"{time.ctime()}: {full_sentence}\n")

                    print(f"💾 SAVED: {full_sentence}")
                    self.sentence = []

        # Cleanup
        self.cap.release()
        cv2.destroyAllWindows()

        if USE_MEDIAPIPE and hands:
            hands.close()

        self.show_summary()

    def draw_ui(self, frame, hand_detected, h, w):
        """Draw user interface"""
        # Mode
        cv2.putText(frame, f"MODE: {self.mode.upper()}", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

        # Detection method
        method = "MediaPipe" if USE_MEDIAPIPE else "Simple"
        cv2.putText(frame, f"Method: {method}", (w - 200, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 0), 1)

        # Current sign
        sign_color = (0, 255, 0) if hand_detected else (0, 0, 255)
        cv2.putText(frame, f"SIGN: {self.current_sign}", (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, sign_color, 3)

        # Confidence
        if self.confidence > 0:
            cv2.putText(frame, f"Confidence: {self.confidence:.1%}", (20, 120),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 200, 0), 2)

        # Hand status
        status = "✓ HAND DETECTED" if hand_detected else "✗ SHOW HAND"
        cv2.putText(frame, status, (w - 250, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0) if hand_detected else (0, 0, 255), 2)

        # Current sentence
        if self.sentence:
            sentence_text = "Sentence: " + " ".join(self.sentence)
            cv2.putText(frame, sentence_text, (20, 160),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)

        # Instructions
        cv2.putText(frame, "A=Alphabet W=Words SPACE=Add C=Clear S=Save Q=Quit",
                    (20, h - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    def show_summary(self):
        """Show session summary"""
        print("\n" + "=" * 60)
        print("📊 SESSION SUMMARY")
        print("=" * 60)
        print(f"Total frames: {self.frame_count}")
        print(f"Detection method: {'MediaPipe' if USE_MEDIAPIPE else 'Simple'}")

        if self.history:
            print("\n📄 Saved translations:")
            for i, sentence in enumerate(self.history, 1):
                print(f"  {i}. {sentence}")

        print("\n" + "=" * 60)
        print("✅ Translation session complete!")
        print("=" * 60)


if __name__ == "__main__":
    translator = HybridTranslator()
    translator.run()