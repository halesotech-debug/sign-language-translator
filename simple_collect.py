import cv2
import mediapipe as mp
import numpy as np
import os

print("Simple Data Collection for Sign Language")
print("=" * 50)

# Create directories
os.makedirs('data/alphabet', exist_ok=True)
os.makedirs('data/words', exist_ok=True)

# Initialize hand detector
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# Choose what to collect
print("\nWhat would you like to collect?")
print("1. Alphabet (A-Z)")
print("2. Common Words")
print("3. Just test with a few signs")

choice = input("Enter choice (1-3): ")

if choice == '1':
    signs = [chr(i) for i in range(65, 70)]  # Just A-E for demo
    data_dir = 'data/alphabet'
elif choice == '2':
    signs = ['HELLO', 'THANK', 'YES', 'NO']
    data_dir = 'data/words'
else:
    signs = ['A', 'B', 'HELLO']
    data_dir = 'data/test'

print(f"\nCollecting data for: {', '.join(signs)}")
print("Press 's' to start/stop recording for each sign")
print("Press 'n' for next sign")
print("Press 'q' to quit")

cap = cv2.VideoCapture(0)

for sign in signs:
    print(f"\n=== Collecting: {sign} ===")
    print("Show the sign for", sign)
    print("Press 's' to start/stop recording")

    collecting = False
    collected_data = []

    while True:
        success, img = cap.read()
        if not success:
            continue

        img = cv2.flip(img, 1)
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = hands.process(img_rgb)

        # Extract landmarks
        landmarks = None
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw landmarks
                mp.solutions.drawing_utils.draw_landmarks(
                    img, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Get first hand
            hand = results.multi_hand_landmarks[0]
            h, w, _ = img.shape
            landmarks = []
            for lm in hand.landmark:
                cx, cy = int(lm.x * w), int(lm.y * h)
                landmarks.append([cx, cy])

        # Collect data if recording
        if collecting and landmarks:
            # Convert to features
            landmarks = np.array(landmarks)
            wrist = landmarks[0]
            landmarks = landmarks - wrist
            features = landmarks.flatten()
            collected_data.append(features)

        # Display info
        cv2.putText(img, f"Sign: {sign}", (50, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

        status = "RECORDING" if collecting else "Ready (press 's')"
        color = (0, 0, 255) if collecting else (0, 255, 0)
        cv2.putText(img, f"Status: {status}", (50, 100),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

        cv2.putText(img, f"Samples: {len(collected_data)}", (50, 150),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

        cv2.putText(img, "Commands: S=Start/Stop, N=Next, Q=Quit", (50, 200),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1)

        cv2.imshow(f"Collect Data: {sign}", img)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('s'):
            collecting = not collecting
            if not collecting and len(collected_data) > 0:
                print(f"  Collected {len(collected_data)} samples for {sign}")
        elif key == ord('n'):
            # Save collected data
            if len(collected_data) > 0:
                save_path = os.path.join(data_dir, f"{sign}.npy")
                np.save(save_path, np.array(collected_data))
                print(f"  Saved to {save_path}")
            break
        elif key == ord('q'):
            cap.release()
            cv2.destroyAllWindows()
            exit()

cap.release()
cv2.destroyAllWindows()

print("\n" + "=" * 50)
print("Data collection complete!")
print("\nNext: Train the model with:")
print("python train_model.py")
print("\nOr run the translator with:")
print("python main.py")