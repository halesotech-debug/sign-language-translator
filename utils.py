import cv2
import mediapipe as mp
import numpy as np
import pickle
from sklearn.preprocessing import LabelEncoder


class HandDetector:
    def __init__(self, mode=False, max_hands=1, detection_con=0.5, track_con=0.5):
        self.mode = mode
        self.max_hands = max_hands
        self.detection_con = detection_con
        self.track_con = track_con

        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=self.mode,
            max_num_hands=self.max_hands,
            min_detection_confidence=self.detection_con,
            min_tracking_confidence=self.track_con
        )
        self.mp_draw = mp.solutions.drawing_utils

    def find_hands(self, img, draw=True):
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(img_rgb)

        if self.results.multi_hand_landmarks and draw:
            for hand_lms in self.results.multi_hand_landmarks:
                self.mp_draw.draw_landmarks(
                    img, hand_lms, self.mp_hands.HAND_CONNECTIONS)
        return img

    def get_landmark_positions(self, img, hand_num=0):
        landmarks = []
        h, w, c = img.shape

        if self.results.multi_hand_landmarks:
            hand = self.results.multi_hand_landmarks[hand_num]
            for id, lm in enumerate(hand.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                landmarks.append([cx, cy])

        return landmarks if landmarks else None

    def extract_features(self, landmarks):
        if landmarks is None or len(landmarks) != 21:
            return None

        # Convert to numpy array
        landmarks = np.array(landmarks)

        # Normalize landmarks relative to wrist
        wrist = landmarks[0]
        landmarks = landmarks - wrist

        # Flatten to 1D array (21 points * 2 coordinates = 42 features)
        features = landmarks.flatten()

        # Add additional features: distances between key points
        additional_features = []

        # Finger tip to wrist distances
        finger_tips = [4, 8, 12, 16, 20]
        for tip in finger_tips:
            dist = np.linalg.norm(landmarks[tip])
            additional_features.append(dist)

        # Distances between consecutive finger tips
        for i in range(len(finger_tips) - 1):
            dist = np.linalg.norm(landmarks[finger_tips[i]] - landmarks[finger_tips[i + 1]])
            additional_features.append(dist)

        # Combine all features
        features = np.concatenate([features, additional_features])
        return features


def load_model(model_path):
    """Load trained model"""
    with open(model_path, 'rb') as f:
        data = pickle.load(f)
    return data['model'], data['label_encoder']


def save_model(model, label_encoder, model_path):
    """Save trained model"""
    data = {
        'model': model,
        'label_encoder': label_encoder
    }
    with open(model_path, 'wb') as f:
        pickle.dump(data, f)

    def create_demo_models():
        """Create dummy models for testing without training"""
        from sklearn.preprocessing import LabelEncoder
        import numpy as np
        import pickle

        print("Creating demo models for testing...")

        # Demo alphabet model (A-Z)
        alphabet_labels = [chr(i) for i in range(65, 91)]  # A-Z

        # Demo word model
        word_labels = [
            'hello', 'thank', 'you', 'please', 'sorry', 'yes', 'no', 'help',
            'water', 'food', 'mother', 'father', 'name', 'friend', 'love'
        ]

        # Create dummy classifiers
        from sklearn.dummy import DummyClassifier

        # Create alphabet model
        alphabet_le = LabelEncoder()
        alphabet_le.fit(alphabet_labels)

        alphabet_model = DummyClassifier(strategy='constant', constant=0)
        # Fit with dummy data
        dummy_X = np.random.rand(100, 42)  # 42 features like in extract_features
        dummy_y = np.random.randint(0, len(alphabet_labels), 100)
        alphabet_model.fit(dummy_X, dummy_y)

        # Create word model
        word_le = LabelEncoder()
        word_le.fit(word_labels)

        word_model = DummyClassifier(strategy='constant', constant=0)
        word_model.fit(dummy_X, np.random.randint(0, len(word_labels), 100))

        # Save models
        import os
        os.makedirs('model', exist_ok=True)

        alphabet_data = {'model': alphabet_model, 'label_encoder': alphabet_le}
        with open('model/alphabet_model.pkl', 'wb') as f:
            pickle.dump(alphabet_data, f)

        word_data = {'model': word_model, 'label_encoder': word_le}
        with open('model/words_model.pkl', 'wb') as f:
            pickle.dump(word_data, f)

        print("Demo models created! Now you can test the application.")
        print("Note: These are DUMMY models. For real sign recognition,")
        print("      you need to collect data and train real models.")