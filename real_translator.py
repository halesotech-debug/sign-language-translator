"""
REAL_TRANSLATOR.PY - Uses your trained model for real sign recognition
"""
import cv2
import numpy as np
import pickle
import time
import os

print("=" * 60)
print("🎯 REAL SIGN LANGUAGE TRANSLATOR")
print("(Using your trained model)")
print("=" * 60)

# Load model
if not os.path.exists("models/sign_language_model.pkl"):
    print("❌ No trained model found!")
    print("\nPlease train a model first:")
    print("python train_real_model.py")
    exit()

print("Loading trained model...")
with open("models/sign_language_model.pkl", "rb") as f:
    model_data = pickle.load(f)

model = model_data['model']
le = model_data['label_encoder']
feature_dim = model_data['feature_dim']
signs = model_data['signs']

print(f"✅ Model loaded: {len(signs)} signs")
print(f"✅ Signs: {', '.join(signs)}")

# Initialize camera
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ Cannot open camera!")
    exit()

# App state
current_sign = "Show hand"
confidence = 0.0
sentence = []
prediction_history = []
frame_count = 0

print("\n" + "=" * 60)
print("CONTROLS:")
print("  SPACE - Add to sentence")
print("  C - Clear sentence")
print("  S - Save sentence")
print("  Q - Quit")
print("=" * 60)
print("\n🎬 Starting real-time translation...")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_count += 1
    frame = cv2.flip(frame, 1)
    h, w = frame.shape[:2]

    # Draw hand region box
    center_x, center_y = w // 2, h // 2
    box_size = 300
    x1, y1 = center_x - box_size // 2, center_y - box_size // 2
    x2, y2 = center_x + box_size // 2, center_y + box_size // 2

    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
    cv2.putText(frame, "Show sign here", (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    # Extract and predict every 30 frames (1 second at 30fps)
    if frame_count % 30 == 0:
        hand_roi = frame[y1:y2, x1:x2]

        if hand_roi.size > 0:
            # Preprocess like training data
            gray = cv2.cvtColor(hand_roi, cv2.COLOR_BGR2GRAY)
            resized = cv2.resize(gray, (64, 64))
            features = resized.flatten() / 255.0

            # Ensure correct feature dimension
            if len(features) == feature_dim:
                # Predict
                proba = model.predict_proba([features])[0]
                max_idx = np.argmax(proba)
                confidence = proba[max_idx]

                if confidence > 0.6:  # Confidence threshold
                    predicted_sign = le.inverse_transform([max_idx])[0]
                    current_sign = predicted_sign

                    # Add to history
                    prediction_history.append((predicted_sign, confidence))
                    if len(prediction_history) > 5:
                        prediction_history.pop(0)

                    print(f"  ✨ {predicted_sign} ({confidence:.1%})")

    # Draw UI
    # Current sign
    sign_color = (0, 255, 0) if confidence > 0.6 else (0, 0, 255)
    cv2.putText(frame, f"SIGN: {current_sign}", (50, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, sign_color, 3)

    # Confidence
    if confidence > 0:
        conf_color = (0, 200, 0) if confidence > 0.8 else (0, 165, 255)
        cv2.putText(frame, f"Confidence: {confidence:.1%}", (50, 100),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, conf_color, 2)

    # Current sentence
    if sentence:
        sentence_text = "Sentence: " + " ".join(sentence)
        cv2.putText(frame, sentence_text, (50, 150),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)

    # Instructions
    cv2.putText(frame, "SPACE=Add C=Clear S=Save Q=Quit",
                (50, h - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    # Frame info
    cv2.putText(frame, f"Model: {len(signs)} signs", (w - 200, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 0), 1)

    # Show frame
    cv2.imshow("Real Sign Language Translator", frame)

    # Handle keys
    key = cv2.waitKey(1) & 0xFF

    if key == ord('q'):
        break
    elif key == ord(' '):
        if current_sign != "Show hand" and confidence > 0.6:
            sentence.append(current_sign)
            print(f"➕ Added: {current_sign}")
    elif key == ord('c'):
        sentence = []
        print("🗑️  Sentence cleared")
    elif key == ord('s'):
        if sentence:
            full_sentence = " ".join(sentence)

            # Save to file
            with open("real_translations.txt", "a", encoding="utf-8") as f:
                f.write(f"{time.ctime()}: {full_sentence}\n")

            print(f"💾 SAVED: {full_sentence}")
            sentence = []

# Cleanup
cap.release()
cv2.destroyAllWindows()

# Show summary
print("\n" + "=" * 60)
print("📊 REAL TRANSLATION SESSION COMPLETE")
print("=" * 60)
print(f"Frames processed: {frame_count}")

if os.path.exists("real_translations.txt"):
    print("\n📄 Your translations:")
    with open("real_translations.txt", "r", encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            print(f"  {i}. {line.strip()}")

print("\n" + "=" * 60)
print("🎉 You now have a WORKING sign language translator!")
print("=" * 60)
