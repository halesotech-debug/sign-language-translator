"""
WORKING_NO_MEDIAPIPE.PY
Sign Language Translator without MediaPipe dependency
Uses OpenCV only for camera and mock predictions
"""
import cv2
import numpy as np
import random
import time
import os

print("=" * 60)
print("🖐️  SIGN LANGUAGE TRANSLATOR - NO MEDIAPIPE VERSION")
print("=" * 60)

# Create directories
os.makedirs("data", exist_ok=True)
os.makedirs("model", exist_ok=True)

# Signs database
ALPHABET = {
    "A": "Thumbs up gesture",
    "B": "Peace sign (V)",
    "C": "Three fingers",
    "D": "Four fingers",
    "E": "Open hand",
    "F": "OK sign",
    "G": "Pointing finger",
    "H": "Middle finger",
    "I": "Pinky finger",
    # Add more as needed
}

WORDS = {
    "HELLO": "Wave hand",
    "THANK": "Hand on chest",
    "YOU": "Point at person",
    "PLEASE": "Praying hands",
    "YES": "Nod with thumbs up",
    "NO": "Shake with thumbs down",
    "HELP": "Raise hand",
    "WATER": "Cup shape",
    "FOOD": "Eating motion",
    "SORRY": "Hand on heart"
}


class SimpleGestureDetector:
    """Simple gesture detector using OpenCV only"""

    def __init__(self):
        print("Initializing Simple Gesture Detector...")

        # Camera
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("❌ Cannot open camera!")
            exit()

        # Set camera properties
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        # App state
        self.mode = "alphabet"  # "alphabet" or "words"
        self.current_sign = "Show hand"
        self.confidence = 0.0
        self.sentence = []
        self.history = []

        # For mock detection
        self.frame_count = 0
        self.hand_in_frame = False

        print("✅ System ready!")

    def detect_hand_simple(self, frame):
        """Simple hand detection using color/threshold"""
        # Convert to HSV for skin color detection
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # Define skin color range (adjust as needed)
        lower_skin = np.array([0, 20, 70], dtype=np.uint8)
        upper_skin = np.array([20, 255, 255], dtype=np.uint8)

        # Create skin mask
        mask = cv2.inRange(hsv, lower_skin, upper_skin)

        # Apply morphological operations
        kernel = np.ones((3, 3), np.uint8)
        mask = cv2.erode(mask, kernel, iterations=2)
        mask = cv2.dilate(mask, kernel, iterations=2)

        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

        # Check if we have significant contours (likely hand)
        hand_detected = False
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 1000:  # Minimum area threshold
                hand_detected = True

                # Draw contour
                cv2.drawContours(frame, [contour], -1, (0, 255, 0), 2)

                # Get bounding box
                x, y, w, h = cv2.boundingRect(contour)
                cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)

                # Draw center
                center = (x + w // 2, y + h // 2)
                cv2.circle(frame, center, 5, (0, 0, 255), -1)

        return hand_detected, mask

    def mock_predict(self, hand_detected):
        """Mock prediction for demo"""
        if hand_detected and self.frame_count % 45 == 0:  # Every ~1.5 seconds at 30fps
            if random.random() > 0.4:  # 60% chance
                if self.mode == "alphabet":
                    signs = list(ALPHABET.keys())
                else:
                    signs = list(WORDS.keys())

                self.current_sign = random.choice(signs)
                self.confidence = random.uniform(0.7, 0.95)
                return True
        return False

    def run(self):
        """Main application loop"""
        print("\n" + "=" * 60)
        print("CONTROLS:")
        print("  A - Alphabet mode")
        print("  W - Words mode")
        print("  SPACE - Add to sentence")
        print("  C - Clear sentence")
        print("  S - Save sentence")
        print("  Q - Quit")
        print("=" * 60)
        print("\n🎥 Starting camera...")

        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("❌ Failed to grab frame")
                break

            self.frame_count += 1

            # Flip for mirror view
            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]

            # Simple hand detection
            hand_detected, mask = self.detect_hand_simple(frame)

            # Update prediction
            if self.mock_predict(hand_detected):
                print(f"  Detected: {self.current_sign} ({self.confidence:.1%})")

            # Draw UI
            self.draw_ui(frame, hand_detected, h, w)

            # Show mask in corner
            mask_small = cv2.resize(mask, (160, 120))
            mask_color = cv2.cvtColor(mask_small, cv2.COLOR_GRAY2BGR)
            frame[10:130, w - 170:w - 10] = mask_color
            cv2.putText(frame, "Hand Mask", (w - 165, 140),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

            # Show frame
            cv2.imshow("Sign Language Translator (Simple Detection)", frame)

            # Handle keys
            key = cv2.waitKey(1) & 0xFF

            if key == ord('q'):
                break
            elif key == ord('a'):
                self.mode = "alphabet"
                self.current_sign = "Show alphabet sign"
                self.confidence = 0.0
                print("📘 Switched to ALPHABET mode")
            elif key == ord('w'):
                self.mode = "words"
                self.current_sign = "Show word sign"
                self.confidence = 0.0
                print("📗 Switched to WORDS mode")
            elif key == ord(' '):  # Space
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

        # Show history
        self.show_summary()

    def draw_ui(self, frame, hand_detected, h, w):
        """Draw user interface"""
        # Mode indicator
        mode_color = (0, 255, 255)  # Yellow
        mode_text = f"MODE: {self.mode.upper()}"
        cv2.putText(frame, mode_text, (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, mode_color, 2)

        # Current sign
        sign_color = (0, 255, 0) if hand_detected else (0, 0, 255)
        cv2.putText(frame, f"SIGN: {self.current_sign}", (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, sign_color, 3)

        # Confidence
        if self.confidence > 0:
            conf_color = (0, 200, 0) if self.confidence > 0.8 else (0, 165, 255)
            cv2.putText(frame, f"Confidence: {self.confidence:.1%}", (20, 120),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, conf_color, 2)

        # Hand status
        status = "✓ HAND IN FRAME" if hand_detected else "✗ SHOW HAND"
        status_color = (0, 255, 0) if hand_detected else (0, 0, 255)
        cv2.putText(frame, status, (w - 250, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, status_color, 2)

        # Frame counter
        cv2.putText(frame, f"Frame: {self.frame_count}", (w - 150, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 150, 150), 1)

        # Current sentence
        if self.sentence:
            sentence_text = "Sentence: " + " ".join(self.sentence)
            cv2.putText(frame, sentence_text, (20, 160),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)

        # Instructions
        instructions = [
            "A=Alphabet  W=Words  SPACE=Add  C=Clear  S=Save  Q=Quit",
            "Simple detection: Shows green box when hand is detected"
        ]

        for i, line in enumerate(instructions):
            y_pos = h - 60 + (i * 25)
            cv2.putText(frame, line, (20, y_pos),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    def show_summary(self):
        """Show session summary"""
        print("\n" + "=" * 60)
        print("📊 SESSION SUMMARY")
        print("=" * 60)
        print(f"Total frames processed: {self.frame_count}")

        if self.history:
            print("\n📄 Saved translations:")
            for i, sentence in enumerate(self.history, 1):
                print(f"  {i}. {sentence}")

        print("\n" + "=" * 60)
        print("🎉 Demo completed successfully!")
        print("\nNote: This uses simple color-based hand detection.")
        print("For accurate sign recognition, fix MediaPipe installation.")
        print("=" * 60)


def main():
    """Main function"""
    print("\n🔧 System check...")

    # Test OpenCV
    try:
        import cv2
        print(f"✅ OpenCV: {cv2.__version__}")
    except ImportError:
        print("❌ OpenCV not installed!")
        print("Install with: pip install opencv-python")
        return

    # Test numpy
    try:
        import numpy as np
        print(f"✅ NumPy: {np.__version__}")
    except ImportError:
        print("❌ NumPy not installed!")
        print("Install with: pip install numpy")
        return

    print("\nStarting translator...")

    # Create and run translator
    translator = SimpleGestureDetector()
    translator.run()


if __name__ == "__main__":
    main()