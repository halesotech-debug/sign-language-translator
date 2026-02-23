print("Testing MediaPipe fix...")

# Try multiple import methods
methods = [
    ("Standard", "import mediapipe as mp"),
    ("Direct", "from mediapipe.python.solutions import hands"),
    ("Full path", "import mediapipe.python.solutions.hands as mp_hands")
]

for name, code in methods:
    print(f"\nTrying {name}: {code}")
    try:
        if name == "Standard":
            import mediapipe as mp

            print(f"  ✅ Imported: {mp.__version__}")
            # Check for solutions
            if hasattr(mp, 'solutions'):
                print("  ✅ Has 'solutions' attribute")
                print(f"  ✅ solutions contents: {dir(mp.solutions)[:5]}...")
            else:
                print("  ❌ No 'solutions' attribute")
                print(f"  Available: {[x for x in dir(mp) if not x.startswith('_')]}")

        elif name == "Direct":
            from mediapipe.python.solutions import hands

            print("  ✅ Direct import worked")

        elif name == "Full path":
            import mediapipe.python.solutions.hands as mp_hands

            print("  ✅ Full path import worked")

    except Exception as e:
        print(f"  ❌ Failed: {e}")

# Check installation location
print("\n📁 Checking installation...")
import site
import os

for path in site.getsitepackages():
    mediapipe_path = os.path.join(path, 'mediapipe')
    if os.path.exists(mediapipe_path):
        print(f"Found at: {mediapipe_path}")
        # List contents
        contents = os.listdir(mediapipe_path)
        print(f"Contents: {contents}")

input("\nPress Enter to exit...")