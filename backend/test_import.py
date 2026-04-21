#!/usr/bin/env python
import sys
import traceback

try:
    print("Importing main module...")
    from main import app
    print("SUCCESS: app imported successfully")
except Exception as e:
    print(f"ERROR: {type(e).__name__}: {e}")
    print("\n--- Full Traceback ---")
    traceback.print_exc()
    sys.exit(1)
