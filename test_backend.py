import sys
import os
sys.path.append(os.getcwd())

try:
    from backend.main import app
    print("Backend imported successfully")
except Exception as e:
    print(f"Error importing backend: {e}")
    import traceback
    traceback.print_exc()
