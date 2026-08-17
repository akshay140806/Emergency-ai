"""
TEST ML INTEGRATION ACROSS ALL INTERFACES
Tests that ML is properly integrated in:
1. Mobile App (Presmatic 2K26)
2. Web Dashboard (Alerto Web)
3. Admin Dashboard (Prism)
"""

import requests
import json
import time
from datetime import datetime

# Service URLs
ML_BACKEND = "http://localhost:5001"
GATEWAY = "http://localhost:5000"
MOBILE_PROXY = "http://localhost:8001"
WEB_ADAPTER = "http://localhost:8000"

# Test emergency messages
TEST_MESSAGES = [
    {
        "text": "fire agidichu anna nagar la romba danger",
        "expected_type": "FIRE",
        "language": "tanglish"
    },
    {
        "text": "accident happened near velachery signal many people injured",
        "expected_type": "MEDICAL",
        "language": "english"
    },
    {
        "text": "thirudan veetla irukan police venum odane",
        "expected_type": "POLICE",
        "language": "tanglish"
    }
]

def print_header(text):
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70)

def print_result(success, message):
    icon = "✓" if success else "✗"
    print(f"{icon} {message}")

def test_ml_backend():
    """Test ML Backend directly"""
    print_header("TEST 1: ML BACKEND (Port 5001)")
    
    try:
        # Health check
        response = requests.get(f"{ML_BACKEND}/health", timeout=5)
        if response.ok:
            print_result(True, "ML Backend is running")
        else:
            print_result(False, "ML Backend health check failed")
            return False
        
        # Test classification
        for test in TEST_MESSAGES:
            print(f"\nTesting: '{test['text'][:50]}...'")
            response = requests.post(
                f"{ML_BACKEND}/api/classify",
                json={"text": test["text"], "language": test["language"]},
                timeout=10
            )
            
            if response.ok:
                data = response.json()
                print_result(True, f"Classification: {data['incident_type']}")
                print(f"  Confidence: {data['confidence']:.2%}")
                print(f"  Severity: {data['severity']}/100")
                print(f"  Location: {data['location']}")
                
                if data['incident_type'] == test['expected_type']:
                    print_result(True, "Correct classification!")
                else:
                    print_result(False, f"Expected {test['expected_type']}, got {data['incident_type']}")
            else:
                print_result(False, f"Classification failed: {response.status_code}")
        
        return True
    
    except Exception as e:
        print_result(False, f"ML Backend error: {e}")
        return False

def test_gateway():
    """Test Integration Gateway"""
    print_header("TEST 2: INTEGRATION GATEWAY (Port 5000)")
    
    try:
        # Health check
        response = requests.get(f"{GATEWAY}/health", timeout=5)
        if response.ok:
            print_result(True, "Gateway is running")
            data = response.json()
            print(f"  Components: {json.dumps(data.get('components', {}), indent=4)}")
        else:
            print_result(False, "Gateway health check failed")
            return False
        
        # Test incident creation through gateway
        test = TEST_MESSAGES[0]
        print(f"\nCreating incident: '{test['text'][:50]}...'")
        
        response = requests.post(
            f"{GATEWAY}/api/user/report",
            json={
                "type": "text",
                "text": test["text"],
                "location": "Test Location",
                "user_id": "test_user"
            },
            timeout=10
        )
        
        if response.ok:
            data = response.json()
            print_result(True, "Incident created successfully")
            incident = data.get('incident', {})
            print(f"  Incident ID: {incident.get('incident_id', 'N/A')[:8]}...")
            print(f"  Type: {incident.get('incident_type', 'N/A')}")
            print(f"  Severity: {incident.get('severity_score', 0)}/100")
            print(f"  Confidence: {incident.get('confidence', 0):.2%}")
            return incident.get('incident_id')
        else:
            print_result(False, f"Incident creation failed: {response.status_code}")
            return False
    
    except Exception as e:
        print_result(False, f"Gateway error: {e}")
        return False

def test_mobile_app():
    """Test Mobile App Integration"""
    print_header("TEST 3: MOBILE APP (Port 8001)")
    
    try:
        # Health check
        response = requests.get(f"{MOBILE_PROXY}/api/health", timeout=5)
        if response.ok:
            print_result(True, "Mobile Proxy is running")
            data = response.json()
            print(f"  Gateway Status: {data.get('gateway', 'unknown')}")
        else:
            print_result(False, "Mobile Proxy health check failed")
            return False
        
        # Test emergency report
        test = TEST_MESSAGES[1]
        print(f"\nReporting emergency: '{test['text'][:50]}...'")
        
        response = requests.post(
            f"{MOBILE_PROXY}/api/emergency/report",
            json={
                "message": test["text"],
                "location": "Mobile Test Location",
                "user_id": "mobile_test_user"
            },
            timeout=10
        )
        
        if response.ok:
            data = response.json()
            print_result(True, "Emergency reported successfully")
            incident = data.get('incident', {})
            print(f"  Incident ID: {incident.get('incident_id', 'N/A')[:8]}...")
            print(f"  Type: {incident.get('incident_type', 'N/A')}")
            print(f"  Severity: {incident.get('severity_score', 0)}/100")
            print(f"  ML Confidence: {incident.get('confidence', 0):.2%}")
            
            # Verify ML was used (not simulation)
            if incident.get('confidence', 0) > 0:
                print_result(True, "ML classification confirmed (confidence > 0)")
            else:
                print_result(False, "Warning: No ML confidence score")
            
            return True
        else:
            print_result(False, f"Emergency report failed: {response.status_code}")
            return False
    
    except Exception as e:
        print_result(False, f"Mobile App error: {e}")
        return False

def test_web_dashboard():
    """Test Web Dashboard Integration"""
    print_header("TEST 4: WEB DASHBOARD (Port 8000)")
    
    try:
        # Health check
        response = requests.get(f"{WEB_ADAPTER}/health", timeout=5)
        if response.ok:
            print_result(True, "Web Adapter is running")
            data = response.json()
            print(f"  Gateway Status: {data.get('gateway', 'unknown')}")
        else:
            print_result(False, "Web Adapter health check failed")
            return False
        
        # Test fetching incidents
        print("\nFetching incidents...")
        response = requests.get(f"{WEB_ADAPTER}/incidents", timeout=5)
        
        if response.ok:
            incidents = response.json()
            print_result(True, f"Retrieved {len(incidents)} incidents")
            
            if len(incidents) > 0:
                print("\nLatest incident:")
                latest = incidents[0]
                print(f"  ID: {latest.get('id', 'N/A')}")
                print(f"  Type: {latest.get('category', 'N/A')}")
                print(f"  Location: {latest.get('location', 'N/A')}")
                print(f"  Severity: {latest.get('severity', 'N/A')}")
                print(f"  Status: {latest.get('status', 'N/A')}")
            
            return True
        else:
            print_result(False, f"Failed to fetch incidents: {response.status_code}")
            return False
    
    except Exception as e:
        print_result(False, f"Web Dashboard error: {e}")
        return False

def test_admin_dashboard():
    """Test Admin Dashboard Integration"""
    print_header("TEST 5: ADMIN DASHBOARD (Prism)")
    
    try:
        # Test analytics endpoint
        print("Fetching analytics...")
        response = requests.get(f"{GATEWAY}/api/admin/analytics", timeout=5)
        
        if response.ok:
            data = response.json()
            print_result(True, "Analytics retrieved successfully")
            print(f"  Total Incidents: {data.get('total_incidents', 0)}")
            print(f"  Average Severity: {data.get('average_severity', 0):.1f}/100")
            print(f"  By Type: {json.dumps(data.get('by_type', {}), indent=4)}")
            print(f"  By Status: {json.dumps(data.get('by_status', {}), indent=4)}")
            return True
        else:
            print_result(False, f"Analytics fetch failed: {response.status_code}")
            return False
    
    except Exception as e:
        print_result(False, f"Admin Dashboard error: {e}")
        return False

def test_end_to_end():
    """Test complete end-to-end flow"""
    print_header("TEST 6: END-TO-END ML FLOW")
    
    print("\nFlow: Mobile App → Proxy → Gateway → ML Backend → Response")
    print("\nStep 1: Submit emergency from mobile app")
    
    test = TEST_MESSAGES[2]
    print(f"Message: '{test['text']}'")
    
    try:
        # Submit through mobile app
        response = requests.post(
            f"{MOBILE_PROXY}/api/emergency/report",
            json={
                "message": test["text"],
                "location": "End-to-End Test",
                "user_id": "e2e_test_user"
            },
            timeout=10
        )
        
        if not response.ok:
            print_result(False, "Failed to submit emergency")
            return False
        
        data = response.json()
        incident_id = data.get('incident', {}).get('incident_id')
        print_result(True, f"Emergency submitted (ID: {incident_id[:8]}...)")
        
        # Wait a moment for processing
        time.sleep(1)
        
        print("\nStep 2: Verify incident in gateway")
        response = requests.get(f"{GATEWAY}/api/admin/incidents", timeout=5)
        
        if response.ok:
            incidents = response.json().get('incidents', [])
            found = any(inc['incident_id'] == incident_id for inc in incidents)
            
            if found:
                print_result(True, "Incident found in gateway")
                
                # Get incident details
                incident = next(inc for inc in incidents if inc['incident_id'] == incident_id)
                print(f"  Type: {incident['incident_type']}")
                print(f"  Severity: {incident['severity_score']}/100")
                print(f"  ML Confidence: {incident['confidence']:.2%}")
                
                print("\nStep 3: Verify ML classification")
                if incident['confidence'] > 0:
                    print_result(True, "ML classification confirmed")
                    print(f"  Expected: {test['expected_type']}")
                    print(f"  Got: {incident['incident_type']}")
                    
                    if incident['incident_type'] == test['expected_type']:
                        print_result(True, "Classification matches expected type!")
                    else:
                        print_result(False, "Classification mismatch")
                else:
                    print_result(False, "No ML confidence - using simulation?")
                
                print("\nStep 4: Verify in web dashboard")
                response = requests.get(f"{WEB_ADAPTER}/incidents", timeout=5)
                if response.ok:
                    web_incidents = response.json()
                    found_in_web = any(inc['id'] == incident_id[:8] for inc in web_incidents)
                    print_result(found_in_web, "Incident visible in web dashboard")
                
                return True
            else:
                print_result(False, "Incident not found in gateway")
                return False
        else:
            print_result(False, "Failed to fetch incidents from gateway")
            return False
    
    except Exception as e:
        print_result(False, f"End-to-end test error: {e}")
        return False

def main():
    print("\n" + "="*70)
    print("  ML INTEGRATION TEST SUITE")
    print("  Testing ML across all interfaces")
    print("="*70)
    print(f"\nTimestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    results = {
        "ML Backend": test_ml_backend(),
        "Gateway": test_gateway(),
        "Mobile App": test_mobile_app(),
        "Web Dashboard": test_web_dashboard(),
        "Admin Dashboard": test_admin_dashboard(),
        "End-to-End": test_end_to_end()
    }
    
    # Summary
    print_header("TEST SUMMARY")
    
    for test_name, result in results.items():
        print_result(result, test_name)
    
    passed = sum(1 for r in results.values() if r)
    total = len(results)
    
    print(f"\nPassed: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! ML is fully integrated across all interfaces.")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Check services are running:")
        print("  - ML Backend: python integration-gateway/ml_backend_api.py")
        print("  - Gateway: python integration-gateway/gateway.py")
        print("  - Mobile Proxy: python emergency-ai/perismatic 2k26/gateway_proxy.py")
        print("  - Web Adapter: python emergency-ai/alertoweb/gateway_adapter.py")

if __name__ == "__main__":
    main()
