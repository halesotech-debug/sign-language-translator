import cv2
import mediapipe as mp
import numpy as np
import pickle
import os
from collections import deque


class SimpleSignLanguageTranslator:
    def __init__(self):
        print("Initializing Sign Language Translator...")

        # Initialize hand detector
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        self.mp_draw = mp.solutions.drawing_utils

        # Mode: 'alphabet' or 'words'
        self.mode = 'alphabet'

        # Buffer for smoothing
        self.prediction_buffer = deque(maxlen=10)

        # Current sentence
        self.current_sentence = []
        self.history = []

        # Mock data for demo
        self.alphabet = [chr(i) for i in range(65, 91)]  # A-Z
        self.words = [
            'HELLO', 'THANK', 'YOU', 'PLEASE', 'SORRY',
            'YES', 'NO', 'HELP', 'WATER', 'FOOD'
        ]

        # Try to load real models
        self.has_real_models = self.load_models()

        if self.has_real_models:
            print("✅ Real models loaded successfully!")
        else:
            print("ℹ️  Using demo mode (no trained models)")
            print("   To train models: Run collect_data.py then train_model.py")

    def load_models(self):
        """Try to load trained models"""
        try:
            if os.path.exists('model/alphabet_model.pkl') and \
                    os.path.getsize('model/alphabet_model.pkl') > 0:
                with open('model/alphabet_model.pkl', 'rb') as f:
                    data = pickle.load(f)
                    self.alphabet_model = data['model']
                    self.alphabet_le = data['label_encoder']

                if os.path.exists('model/words_model.pkl') and \
                        os.path.getsize('model/words_model.pkl') > 0:
                    with open('model/words_model.pkl', 'rb') as f:
                        data = pickle.load(f)
                        self.words_model = data['model']
                        self.words_le = data['label_encoder']
                return True
        except:
            pass
        return False

    def extract_features(self, landmarks):
        """Extract features from hand landmarks"""
        if landmarks is None or len(landmarks) != 21:
            return None

        landmarks = np.array(landmarks)

        # Normalize relative to wrist
        wrist = landmarks[0]
        landmarks = landmarks - wrist

        # Flatten
        features = landmarks.flatten()

        # Add distances between key points
        finger_tips = [4, 8, 12, 16, 20]
        for tip in finger_tips:
            dist = np.linalg.norm(landmarks[tip])
            features = np.append(features, dist)

        return features

    def predict(self, features):
        """Predict sign (real or mock)"""
        if self.has_real_models:
            # Real prediction
            features = features.reshape(1, -1)
            if self.mode == 'alphabet':
                proba = self.alphabet_model.predict_proba(features)[0]
                max_idx = np.argmax(proba)
                confidence = proba[max_idx]
                if confidence > 0.7:
                    prediction = self.alphabet_le.inverse_transform([max_idx])[0]
                    return prediction, confidence
            else:
                proba = self.words_model.predict_proba(features)[0]
                max_idx = np.argmax(proba)
                confidence = proba[max_idx]
                if confidence > 0.7:
                    prediction = self.words_le.inverse_transform([max_idx])[0]
                    return prediction, confidence
            return None, 0

        else:
            # Mock prediction (for demo)
            import random
            if random.random() > 0.7:  # 30% chance to predict
                if self.mode == 'alphabet':
                    prediction = random.choice(self.alphabet)
                else:
                    prediction = random.choice(self.words)
                confidence = random.uniform(0.7, 0.95)
                return prediction, confidence
            return None, 0

    def run(self):
        """Main application loop"""
        cap = cv2.VideoCapture(0)

        if not cap.isOpened():
            print("❌ Cannot open camera!")
            return

        print("\n" + "=" * 50)
        print("Sign Language Translator")
        print("=" * 50)
        print("Commands:")
        print("  A - Switch to Alphabet mode")
        print("  W - Switch to Words mode")
        print("  SPACE - Add to sentence")
        print("  C - Clear sentence")
        print("  S - Save sentence")
        print("  Q - Quit")
        print("=" * 50)

        current_pred = "Show hand"
        confidence = 0.0

        while True:
            success, img = cap.read()
            if not success:
                continue

            img = cv2.flip(img, 1)
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            results = self.hands.process(img_rgb)

            # Get landmarks
            landmarks = None
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    self.mp_draw.draw_landmarks(img, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)

                # Get first hand landmarks
                hand = results.multi_hand_landmarks[0]
                h, w, _ = img.shape
                landmarks = []
                for lm in hand.landmark:
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    landmarks.append([cx, cy])

                # Predict
                if landmarks:
                    features = self.extract_features(landmarks)
                    if features is not None:
                        pred, conf = self.predict(features)
                        if pred:
                            self.prediction_buffer.append(pred)
                            # Get most common prediction from buffer
                            if self.prediction_buffer:
                                from collections import Counter
                                most_common = Counter(self.prediction_buffer).most_common(1)
                                if most_common:
                                    current_pred = most_common[0][0]
                                    confidence = conf

            # Draw UI
            self.draw_ui(img, current_pred, confidence)

            # Show image
            cv2.imshow("Sign Language Translator", img)

            # Handle keys
            key = cv2.waitKey(1) & 0xFF

            if key == ord('q'):
                break
            elif key == ord('a'):
                self.mode = 'alphabet'
                self.prediction_buffer.clear()
                current_pred = "Show alphabet sign"
                print("Switched to Alphabet mode")
            elif key == ord('w'):
                self.mode = 'words'
                self.prediction_buffer.clear()
                current_pred = "Show word sign"
                print("Switched to Words mode")
            elif key == ord(' '):  # Space
                if current_pred not in ["Show hand", "Show alphabet sign", "Show word sign"]:
                    self.current_sentence.append(current_pred)
                    print(f"Added '{current_pred}' to sentence")
            elif key == ord('c'):
                self.current_sentence = []
                print("Sentence cleared")
            elif key == ord('s'):
                if self.current_sentence:
                    sentence = ' '.join(self.current_sentence)
                    self.history.append(sentence)
                    print(f"Sentence saved: {sentence}")
                    self.current_sentence = []

        cap.release()
        cv2.destroyAllWindows()

        if self.history:
            print("\nTranslation History:")
            for i, sentence in enumerate(self.history, 1):
                print(f"  {i}. {sentence}")

    def draw_ui(self, img, prediction, confidence):
        """Draw user interface"""
        h, w, _ = img.shape

        # Mode indicator
        mode_color = (0, 255, 255)  # Yellow
        mode_text = f"MODE: {self.mode.upper()}"
        if not self.has_real_models:
            mode_text += " (DEMO)"

        cv2.putText(img, mode_text, (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, mode_color, 2)

        # Prediction
        if prediction:
            cv2.putText(img, f"Sign: {prediction}", (20, 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            if confidence > 0:
                cv2.putText(img, f"Confidence: {confidence:.1%}", (20, 120),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 200, 0), 2)

        # Current sentence
        if self.current_sentence:
            sentence_text = ' '.join(self.current_sentence)
            cv2.putText(img, f"Sentence: {sentence_text}", (20, 180),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

        # Instructions
        cv2.putText(img, "A=Alphabet, W=Words, SPACE=Add, C=Clear, S=Save, Q=Quit",
                    (20, h - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

        # Demo warning
        if not self.has_real_models:
            cv2.putText(img, "DEMO: Collect data and train models for real detection",
                        (w - 500, h - 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 100, 255), 1)


if __name__ == "__main__":
    # Create necessary directories
    os.makedirs('model', exist_ok=True)
    os.makedirs('data/alphabet', exist_ok=True)
    os.makedirs('data/words', exist_ok=True)

    translator = SimpleSignLanguageTranslator()
    translator.run()