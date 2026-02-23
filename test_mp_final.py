print("Testing MediaPipe import methods...")

# Method 1: Standard
try:
    import mediapipe as mp

    print(f"✅ Method 1: Imported mediapipe {mp.__version__}")

    # Check for solutions
    if hasattr(mp, 'solutions'):
        print("✅ Has 'solutions' attribute")
        print(f"   Contents: {[x for x in dir(mp.solutions) if not x.startswith('_')]}")
    else:
        print("❌ No 'solutions' attribute")
        print(f"   Available: {[x for x in dir(mp) if not x.startswith('_')]}")
except Exception as e:
    print(f"❌ Method 1 failed: {e}")

# Method 2: Direct import
try:
    from mediapipe.python.solutions import hands

    print("✅ Method 2: Direct import worked")
    print(f"   Hands module: {hands}")
except Exception as e:
    print(f"❌ Method 2 failed: {e}")

# Method 3: Check installation path
import site
import os

print("\n📁 Checking installation paths:")
for path in site.getsitepackages():
    mp_path = os.path.join(path, 'mediapipe')
    if os.path.exists(mp_path):
        print(f"Found at: {mp_path}")
        # Check structure
        if os.path.exists(os.path.join(mp_path, 'python', 'solutions')):
            print("✅ Has python/solutions structure")
        elif os.path.exists(os.path.join(mp_path, 'solutions')):
            print("✅ Has direct solutions structure")

input("\nPress Enter to exit...")