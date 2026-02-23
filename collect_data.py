import cv2
import os
import numpy as np
from utils import HandDetector

# Define signs
ALPHABET = [chr(i) for i in range(65, 91)]  # A-Z

COMMON_WORDS = [
    # Basic Words
    'hello', 'thank', 'you', 'please', 'sorry',
    'yes', 'no', 'help', 'water', 'food',
    # Family
    'mother', 'father', 'brother', 'sister',
    # Time
    'today', 'tomorrow', 'yesterday', 'now',
    # Questions
    'what', 'where', 'when', 'why', 'how',
    # Common verbs
    'go', 'come', 'eat', 'drink', 'sleep',
    'work', 'learn', 'teach', 'understand',
    # Places
    'home', 'school', 'work', 'hospital',
    # Emotions
    'happy', 'sad', 'angry', 'tired',
    # Colors
    'red', 'blue', 'green', 'yellow',
    # Numbers
    'one', 'two', 'three', 'money',
    # Other
    'name', 'friend', 'love', 'sorry', 'again'
]


def collect_alphabet_data():
    """Collect data for alphabet signs"""
    detector = HandDetector()
    cap = cv2.VideoCapture(0)

    print("=== ALPHABET DATA COLLECTION ===")
    print("Press 's' to save, 'q' to quit, 'n' for next letter")

    data_dir = "data/alphabet"
    os.makedirs(data_dir, exist_ok=True)

    current_letter = 0
    samples_collected = 0
    collecting = False

    while current_letter < len(ALPHABET):
        letter = ALPHABET[current_letter]
        print(f"\nCurrent letter: {letter}")
        print(f"Samples collected: {samples_collected}/100")
        print("Press 's' to start/stop collecting")

        collected_data = []

        while True:
            success, img = cap.read()
            if not success:
                continue

            img = detector.find_hands(img)
            landmarks = detector.get_landmark_positions(img)

            if landmarks:
                features = detector.extract_features(landmarks)
                if features is not None and collecting:
                    collected_data.append(features)
                    cv2.putText(img, f"Collecting: {letter}", (50, 50),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            cv2.putText(img, f"Letter: {letter}", (50, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
            cv2.putText(img, f"Samples: {len(collected_data)}", (50, 150),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

            cv2.imshow("Collect Alphabet Data", img)

            key = cv2.waitKey(1)
            if key == ord('s'):
                collecting = not collecting
                if not collecting and len(collected_data) > 0:
                    # Save collected data
                    save_path = os.path.join(data_dir, f"{letter}.npy")
                    if os.path.exists(save_path):
                        existing = np.load(save_path)
                        combined = np.vstack([existing, collected_data])
                    else:
                        combined = np.array(collected_data)

                    np.save(save_path, combined)
                    samples_collected = len(combined)
                    print(f"Saved {len(collected_data)} samples for {letter}")
                    collected_data = []

            elif key == ord('n'):
                current_letter += 1
                samples_collected = 0
                break
            elif key == ord('q'):
                cap.release()
                cv2.destroyAllWindows()
                return

    cap.release()
    cv2.destroyAllWindows()


def collect_word_data():
    """Collect data for word signs"""
    detector = HandDetector()
    cap = cv2.VideoCapture(0)

    print("=== WORD DATA COLLECTION ===")

    data_dir = "data/words"
    os.makedirs(data_dir, exist_ok=True)

    current_word = 0

    while current_word < len(COMMON_WORDS):
        word = COMMON_WORDS[current_word]
        print(f"\nCurrent word: {word}")
        print("Press 's' to start/stop collecting, 'n' for next word")

        collected_data = []
        collecting = False

        while True:
            success, img = cap.read()
            if not success:
                continue

            img = detector.find_hands(img)
            landmarks = detector.get_landmark_positions(img)

            if landmarks:
                features = detector.extract_features(landmarks)
                if features is not None and collecting:
                    collected_data.append(features)
                    cv2.putText(img, f"Collecting: {word}", (50, 50),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            cv2.putText(img, f"Word: {word}", (50, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
            cv2.putText(img, f"Samples: {len(collected_data)}", (50, 150),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

            cv2.imshow("Collect Word Data", img)

            key = cv2.waitKey(1)
            if key == ord('s'):
                collecting = not collecting
                if not collecting and len(collected_data) > 0:
                    # Save collected data
                    save_path = os.path.join(data_dir, f"{word}.npy")
                    if os.path.exists(save_path):
                        existing = np.load(save_path)
                        combined = np.vstack([existing, collected_data])
                    else:
                        combined = np.array(collected_data)

                    np.save(save_path, combined)
                    print(f"Saved {len(collected_data)} samples for {word}")
                    collected_data = []

            elif key == ord('n'):
                current_word += 1
                break
            elif key == ord('q'):
                cap.release()
                cv2.destroyAllWindows()
                return

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    print("Choose what to collect:")
    print("1. Alphabet (A-Z)")
    print("2. Common Words")
    print("3. Both")

    choice = input("Enter choice (1-3): ")

    if choice == '1':
        collect_alphabet_data()
    elif choice == '2':
        collect_word_data()
    elif choice == '3':
        collect_alphabet_data()
        collect_word_data()
