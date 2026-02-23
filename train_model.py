import os
import numpy as np
import pickle
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score
from utils import save_model


def load_dataset(data_type="alphabet"):
    """Load collected dataset"""
    data_dir = f"data/{data_type}"

    X = []
    y = []

    if not os.path.exists(data_dir):
        print(f"Data directory '{data_dir}' not found!")
        return None, None

    for filename in os.listdir(data_dir):
        if filename.endswith('.npy'):
            label = filename.split('.')[0]
            filepath = os.path.join(data_dir, filename)

            try:
                data = np.load(filepath)
                X.append(data)
                y.extend([label] * len(data))
            except:
                print(f"Error loading {filename}")

    if len(X) == 0:
        print(f"No data found in '{data_dir}'")
        return None, None

    X = np.vstack(X)
    y = np.array(y)

    print(f"Loaded {data_type} dataset:")
    print(f"  Samples: {len(X)}")
    print(f"  Classes: {len(np.unique(y))}")
    print(f"  Features: {X.shape[1]}")

    return X, y


def train_alphabet_model():
    """Train model for alphabet recognition"""
    print("\n=== TRAINING ALPHABET MODEL ===")
    X, y = load_dataset("alphabet")

    if X is None:
        print("No alphabet data found. Please collect data first.")
        return

    # Encode labels
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=0.2, random_state=42
    )

    # Train model (Random Forest works well for this)
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=20,
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Model Accuracy: {accuracy:.2%}")

    # Save model
    save_model(model, le, "model/alphabet_model.pkl")
    print("Alphabet model saved to 'model/alphabet_model.pkl'")


def train_words_model():
    """Train model for word recognition"""
    print("\n=== TRAINING WORDS MODEL ===")
    X, y = load_dataset("words")

    if X is None:
        print("No words data found. Please collect data first.")
        return

    # Encode labels
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=0.2, random_state=42
    )

    # Train model
    model = SVC(kernel='rbf', C=10, gamma='scale', probability=True)
    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Model Accuracy: {accuracy:.2%}")

    # Save model
    save_model(model, le, "model/words_model.pkl")
    print("Words model saved to 'model/words_model.pkl'")


if __name__ == "__main__":
    os.makedirs("model", exist_ok=True)

    print("Choose what to train:")
    print("1. Alphabet Model")
    print("2. Words Model")
    print("3. Both")

    choice = input("Enter choice (1-3): ")

    if choice == '1':
        train_alphabet_model()
    elif choice == '2':
        train_words_model()
    elif choice == '3':
        train_alphabet_model()
        train_words_model()
