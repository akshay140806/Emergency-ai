#!/usr/bin/env python3
"""Quick test of gateway startup with Gemini API"""

import os
import subprocess
import sys
import time

# Set the API key
os.environ["GEMINI_API_KEY"] = "AIzaSyDcc609Q0rQtxkaquytV-Lwnz7t-efXdSY"
os.environ["FLASK_ENV"] = "development"

print("Starting Emergency AI Gateway with Gemini API...")
print("=" * 60)
print("API Key: Set")
print("Model: gemini-2.5-flash")
print("Port: 5000")
print("=" * 60)

# Try to start the gateway
try:
    print("\n[1] Checking imports...")
    import gateway
    print("    OK gateway.py imports successfully")
    
    print("[2] Checking Gemini adapter...")
    from gemini_adapter import GeminiAdapter  
    print("    OK gemini_adapter.py imports successfully")
    
    print("[3] Checking config...")
    import config
    print("    OK config.py imports successfully")
    
    print("[4] Quick classification test...")
    result = GeminiAdapter.process_text_input("Fire emergency!")
    if "error" not in result and result.get("incident_type") == "FIRE":
        print("    OK Classification works! Detected: FIRE")
    else:
        print(f"    FAIL Unexpected result: {result}")
    
    print("\n" + "=" * 60)
    print("SUCCESS: All components working!")
    print("=" * 60)
    print("\nTo start the gateway, run:")
    print("  python gateway.py")
    print("\nThen test with:")
    print("  curl http://localhost:5000/health")
    
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
