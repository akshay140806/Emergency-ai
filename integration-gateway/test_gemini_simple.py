#!/usr/bin/env python3
"""Simple Gemini API test - avoids encoding issues"""

import os
import sys
from gemini_adapter import GeminiAdapter

# Set API key
os.environ["GEMINI_API_KEY"] = "AIzaSyDcc609Q0rQtxkaquytV-Lwnz7t-efXdSY"

print("=" * 60)
print("TESTING GEMINI API INTEGRATION")
print("=" * 60)

test_cases = [
    ("Fire at apartment building!", "FIRE"),
    ("Person collapsed, not breathing", "MEDICAL"),
    ("Two cars crashed", "ACCIDENT"),
    ("Help Police!", "POLICE"),
]

print("\nTesting Text Classification:")
print("-" * 60)

for text, expected_type in test_cases:
    print(f"\nInput: {text}")
    print(f"Expected: {expected_type}")
    
    result = GeminiAdapter.process_text_input(text)
    
    if "error" in result:
        print(f"ERROR: {result['error']}")
    else:
        print(f"Detected: {result.get('incident_type', 'UNKNOWN')}")
        print(f"Severity: {result.get('severity_score', 0)}/100")
        print(f"Confidence: {result.get('confidence', 0):.2%}")
        print(f"Description: {result.get('description', '')[:80]}...")

print("\n" + "=" * 60)
print("Location Extraction Test:")
print("-" * 60)

location_text = "Fire at 123 Main Street, near City Hospital, downtown Chennai"
print(f"\nInput: {location_text}")

location_result = GeminiAdapter.extract_location(location_text)

if "error" in location_result:
    print(f"ERROR: {location_result['error']}")
else:
    print(f"Address: {location_result.get('address', 'Unknown')}")
    print(f"Area: {location_result.get('area', 'Unknown')}")
    print(f"Confidence: {location_result.get('confidence', 0):.2%}")

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)
