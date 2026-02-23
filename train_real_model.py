"""
TRAIN_REAL_MODEL.PY - Train actual sign recognition model
"""
import numpy as np
import pickle
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import os
import json

print("=" * 60)
print("🤖 TRAINING REAL SIGN RECOGNITION MODEL")
print("=" * 60)

# Check for data
if not os.path.exists("data/real_signs/X.npy"):
    print("❌ No training data found!")
    print("\nPlease collect data first:")
    print("python collect_real_signs.py")
    exit()

# Load data
print("Loading training data...")
X = np.load("data/real_signs/X.npy")
y = np.load("data/real_signs/y.npy")

with open("data/real_signs/info.json", "r") as f:
    info = json.load(f)

print(f"✅ Loaded {len(X)} samples")
print(f"✅ Signs: {', '.join(info['signs'])}")
print(f"✅ Features: {X.shape[1]}")

# Encode labels
le = LabelEncoder()
y_encoded = le.fit_transform(y)

print(f"\nLabels encoded: {len(le.classes_)} classes")

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y_encoded, test_size=0.2, random_state=42
)

print(f"\nTraining set: {len(X_train)} samples")
print(f"Testing set: {len(X_test)} samples")

# Train model
print("\nTraining Random Forest model...")
model = RandomForestClassifier(
    n_estimators=100,
    max_depth=20,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

# Evaluate
train_accuracy = model.score(X_train, y_train)
test_accuracy = model.score(X_test, y_test)

print(f"\n✅ Model trained successfully!")
print(f"   Training accuracy: {train_accuracy:.1%}")
print(f"   Testing accuracy: {test_accuracy:.1%}")

# Save model
os.makedirs("models", exist_ok=True)
model_data = {
    'model': model,
    'label_encoder': le,
    'feature_dim': X.shape[1],
    'signs': list(le.classes_)
}

with open("models/sign_language_model.pkl", "wb") as f:
    pickle.dump(model_data, f)

print(f"\n💾 Model saved to: models/sign_language_model.pkl")

# Show predictions on test set
print("\n🔍 Sample predictions:")
for i in range(min(5, len(X_test))):
    pred = model.predict(X_test[i:i + 1])
    actual = y_test[i]
    pred_sign = le.inverse_transform(pred)[0]
    actual_sign = le.inverse_transform([actual])[0]

    status = "✅" if pred_sign == actual_sign else "❌"
    print(f"  {status} Predicted: {pred_sign}, Actual: {actual_sign}")

print("\n" + "=" * 60)
print("🎉 MODEL TRAINING COMPLETE!")
print("\nNow you can run the REAL translator:")
print("python real_translator.py")
print("=" * 60)
