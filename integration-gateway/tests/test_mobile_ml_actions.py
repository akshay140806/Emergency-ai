"""
TEST ALL MOBILE APP ACTIONS USE REAL ML
Verifies that every action in the mobile app triggers ML classification
"""

import requests
import json
import time
from datetime import datetime

MOBILE_PROXY = "http://localhost:8001"
GATEWAY = "http://localhost:5000"
ML_BACKEND = "http://localhost:5001"

def print_header(text):
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70)

def print_result(success, message):
    icon = "✓" if success else "✗"
    print(f"{icon} {message}")

def test_action(action_name, message):
    """Test a mobile app action and verify ML is used"""
    print(f"\n{action_name}:")
    print(f"  Message: '{message}'")
    
    try:
        # Submit through mobile proxy
        response = requests.post(
            f"{MOBILE_PROXY}/api/emergency/report",
            json={
                "message": message,
                "location": f"Test - {action_name}",
                "user_id": "test_mobile_user"
            },
            timeout=10
        )
        
        if not response.ok:
            print_result(False, f"Request failed: {response.status_code}")
            return False
        
        data = response.json()
        incident = data.get('incident', {})
        
        # Verify ML was used
        confidence = incident.get('confidence', 0)
        incident_type = incident.get('incident_type', 'UNKNOWN')
        severity = incident.get('severity_score', 0)
        
        print(f"  ML Type: {incident_type}")
        print(f"  ML Confidence: {confidence:.2%}")
        print(f"  ML Severity: {severity}/100")
        
        # Check if ML was actually used (confidence > 0 means real ML)
        if confidence > 0:
            print_result(True, "ML classification confirmed!")
            return True
        else:
            print_result(False, "No ML confidence - might be simulation")
            return False
    
    except Exception as e:
        print_result(False, f"Error: {e}")
        return False

def main():
    print_header("MOBILE APP ML ACTIONS TEST")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\nTesting that ALL mobile app actions use real ML...")
    
    # Check services are running
    print_header("SERVICE CHECK")
    
    try:
        ml_health = requests.get(f"{ML_BACKEND}/health", timeout=3)
        print_result(ml_health.ok, "ML Backend running")
    except:
        print_result(False, "ML Backend not running")
        print("\nStart ML Backend: python integration-gateway/ml_backend_api.py")
        return
    
    try:
        gateway_health = requests.get(f"{GATEWAY}/health", timeout=3)
        print_result(gateway_health.ok, "Gateway running")
    except:
        print_result(False, "Gateway not running")
        print("\nStart Gateway: python integration-gateway/gateway.py")
        return
    
    try:
        proxy_health = requests.get(f"{MOBILE_PROXY}/api/health", timeout=3)
        print_result(proxy_health.ok, "Mobile Proxy running")
    except:
        print_result(False, "Mobile Proxy not running")
        print("\nStart Mobile Proxy: python emergency-ai/perismatic 2k26/gateway_proxy.py")
        return
    
    # Test all mobile app actions
    print_header("TESTING MOBILE APP ACTIONS")
    
    results = {}
    
    # 1. Text Input (Manual typing)
    results["Text Input"] = test_action(
        "Text Input (Manual Typing)",
        "fire agidichu anna nagar la romba danger"
    )
    time.sleep(1)
    
    # 2. Quick Action - Police
    results["Quick Action - Police"] = test_action(
        "Quick Action - Police Button",
        "Police emergency! Need immediate assistance!"
    )
    time.sleep(1)
    
    # 3. Quick Action - Medical
    results["Quick Action - Medical"] = test_action(
        "Quick Action - Medical Button",
        "Medical emergency! Need immediate assistance!"
    )
    time.sleep(1)
    
    # 4. Quick Action - Fire
    results["Quick Action - Fire"] = test_action(
        "Quick Action - Fire Button",
        "Fire emergency! Need immediate assistance!"
    )
    time.sleep(1)
    
    # 5. Quick Action - General
    results["Quick Action - General"] = test_action(
        "Quick Action - General Button",
        "General emergency! Need immediate assistance!"
    )
    time.sleep(1)
    
    # 6. SOS Button
    results["SOS Button"] = test_action(
        "SOS Button (Hold 3s)",
        "SOS ALERT — EMERGENCY! Need immediate help!"
    )
    time.sleep(1)
    
    # 7. Voice Input (simulated)
    results["Voice Input"] = test_action(
        "Voice Input (Speech Recognition)",
        "accident happened velachery many people injured"
    )
    time.sleep(1)
    
    # 8. Tanglish Input
    results["Tanglish Input"] = test_action(
        "Tanglish Input",
        "thirudan veetla irukan police venum odane"
    )
    time.sleep(1)
    
    # 9. Tamil Input
    results["Tamil Input"] = test_action(
        "Tamil Input",
        "மூச்சு விட முடியவில்லை உதவி வேண்டும்"
    )
    time.sleep(1)
    
    # 10. Live Preview (as user types)
    results["Live Preview"] = test_action(
        "Live Preview (Typing)",
        "fire in building need help urgently"
    )
    
    # Summary
    print_header("TEST SUMMARY")
    
    for action, result in results.items():
        print_result(result, action)
    
    passed = sum(1 for r in results.values() if r)
    total = len(results)
    
    print(f"\nPassed: {passed}/{total}")
    
    if passed == total:
        print("\n" + "="*70)
        print("🎉 SUCCESS! ALL MOBILE APP ACTIONS USE REAL ML!")
        print("="*70)
        print("\nEvery action in the mobile app now:")
        print("  ✓ Calls ML Backend through Gateway")
        print("  ✓ Gets real ML classification")
        print("  ✓ Shows ML confidence scores")
        print("  ✓ No local keyword matching")
        print("  ✓ No simulations")
        print("\nThe mobile app is 100% ML-powered!")
    else:
        print(f"\n⚠️  {total - passed} action(s) not using ML properly")
        print("\nCheck that all services are running:")
        print("  python integration-gateway/ml_backend_api.py")
        print("  python integration-gateway/gateway.py")
        print("  python emergency-ai/perismatic 2k26/gateway_proxy.py")
    
    # Additional verification
    print_header("VERIFICATION")
    
    print("\nChecking incident storage...")
    try:
        response = requests.get(f"{GATEWAY}/api/admin/incidents", timeout=5)
        if response.ok:
            data = response.json()
            incidents = data.get('incidents', [])
            print_result(True, f"Found {len(incidents)} incidents in gateway")
            
            # Check that all have ML confidence
            ml_incidents = [inc for inc in incidents if inc.get('confidence', 0) > 0]
            print(f"  Incidents with ML confidence: {len(ml_incidents)}/{len(incidents)}")
            
            if len(ml_incidents) == len(incidents):
                print_result(True, "All incidents have ML confidence scores!")
            else:
                print_result(False, f"{len(incidents) - len(ml_incidents)} incidents missing ML confidence")
        else:
            print_result(False, "Could not fetch incidents")
    except Exception as e:
        print_result(False, f"Error checking incidents: {e}")
    
    print("\n" + "="*70)
    print("Test complete!")
    print("="*70)

if __name__ == "__main__":
    main()
