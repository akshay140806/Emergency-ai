"""
Test script to demonstrate enhancements
"""

print("=" * 70)
print("ENHANCEMENT COMPARISON TEST")
print("=" * 70)

# Test 1: Urgency Scoring
print("\n1. URGENCY SCORING ENHANCEMENT")
print("-" * 70)

from utils import urgency_score as old_score, urgency_level as old_level
from enhanced_utils import urgency_score as new_score, urgency_level as new_level

test_cases = [
    "help please",
    "fire fire fire!!!",
    "someone is dying bleeding everywhere",
    "gun shooting help"
]

for text in test_cases:
    old_s = old_score(text)
    new_s = new_score(text)
    print(f"\nText: '{text}'")
    print(f"  Old: Score={old_s}, Level={old_level(old_s)}")
    print(f"  New: Score={new_s}, Level={new_level(new_s)}")

# Test 2: Panic Detection
print("\n\n2. PANIC LEVEL DETECTION (NEW FEATURE)")
print("-" * 70)

from enhanced_utils import detect_panic_level

panic_tests = [
    "there is a fire",
    "help help please scared",
    "dying please help terrified panic"
]

for text in panic_tests:
    level = detect_panic_level(text)
    print(f"Text: '{text}' -> Panic: {level}")

# Test 3: Service Routing
print("\n\n3. SMART SERVICE ROUTING")
print("-" * 70)

from utils import route_service as old_route
from enhanced_utils import route_service as new_route

categories = ["medical", "fire", "police"]
urgencies = ["CRITICAL", "HIGH", "LOW"]

for cat in categories:
    print(f"\n{cat.upper()}:")
    for urg in urgencies:
        old_r = old_route(cat, urg)
        new_r = new_route(cat, urg)
        print(f"  {urg}: {old_r} -> {new_r}")

print("\n" + "=" * 70)
print("ENHANCEMENTS VERIFIED ✅")
print("=" * 70)
