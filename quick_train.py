import numpy as np
import pickle
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

print("Quick Model Training")
print("=" * 50)

# Check if we have any data
data_dir = 'data/test'
if not os.path.exists(data_dir):
    print("No data found! Run simple_collect.py first")
    exit()

# Load data
X = []
y = []

for filename in os.listdir(data_dir):
    if filename.endswith('.npy'):
        sign = filename.split('.')[0]
        filepath = os.path.join(data_dir, filename)

        try:
            data = np.load(filepath)
            X.append(data)
            y.extend([sign] * len(data))
            print(f"Loaded {len(data)} samples for {sign}")
        except:
            print(f"Error loading {filename}")

if len(X) == 0:
    print("No data to train on!")
    exit()

X = np.vstack(X)
y = np.array(y)

print(f"\nTraining data:")
print(f"  Total samples: {len(X)}")
print(f"  Features per sample: {X.shape[1]}")
print(f"  Classes: {len(np.unique(y))}")

# Encode labels
le = LabelEncoder()
y_encoded = le.fit_transform(y)

# Train model
model = RandomForestClassifier(n_estimators=50, random_state=42)
model.fit(X, y_encoded)

# Save model
os.makedirs('model', exist_ok=True)
model_data = {
    'model': model,
    'label_encoder': le
}

with open('model/test_model.pkl', 'wb') as f:
    pickle.dump(model_data, f)

print(f"\n✅ Model trained and saved!")
print(f"   Accuracy on training data: {model.score(X, y_encoded):.1%}")
print(f"\nNow you can modify main.py to use this model")