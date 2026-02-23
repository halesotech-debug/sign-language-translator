print("Testing MediaPipe installation...")

# Test 1: Basic import
try:
    import mediapipe
    print(f"✅ MediaPipe imported, version: {mediapipe.__version__}")
except Exception as e:
    print(f"❌ Basic import failed: {e}")

# Test 2: Check module contents
print("\nChecking module attributes...")
import mediapipe
print(f"Dir(mediapipe): {[x for x in dir(mediapipe) if not x.startswith('_')]}")

# Test 3: Try different import style
print("\nTrying alternative imports...")
try:
    from mediapipe.python.solutions import hands
    print("✅ Success with: from mediapipe.python.solutions import hands")
except Exception as e:
    print(f"❌ Alternative import failed: {e}")

try:
    import mediapipe.python.solutions.hands as mp_hands
    print("✅ Success with: import mediapipe.python.solutions.hands")
except Exception as e:
    print(f"❌ Alternative import failed: {e}")

input("\nPress Enter to exit...")
