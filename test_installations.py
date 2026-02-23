import sys

print(f"Python version: {sys.version}")
print("-" * 50)

# Test each package
packages = {
    'OpenCV': ('cv2', None),
    'MediaPipe': ('mediapipe', None),
    'NumPy': ('numpy', '__version__'),
    'scikit-learn': ('sklearn', '__version__'),
    'Pandas': ('pandas', '__version__'),
    'Joblib': ('joblib', None)
}

for package_name, (import_name, version_attr) in packages.items():
    try:
        module = __import__(import_name)
        if version_attr:
            version = getattr(module, version_attr, 'No version info')
            print(f"✅ {package_name}: {version}")
        else:
            print(f"✅ {package_name}: Installed successfully")
    except ImportError as e:
        print(f"❌ {package_name}: FAILED - {e}")
    except Exception as e:
        print(f"⚠️  {package_name}: Error - {e}")

print("-" * 50)
print("Installation test complete!")