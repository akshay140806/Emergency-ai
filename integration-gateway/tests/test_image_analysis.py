"""
Test Image Analysis with Gemini Vision
Quick test to verify image analysis is working
"""

import requests
import base64
import json

def test_image_analysis():
    """Test the vision analysis endpoint"""
    
    print("="*70)
    print("    TESTING IMAGE ANALYSIS WITH GEMINI VISION")
    print("="*70)
    print()
    
    # Create a simple test - we'll use a base64 encoded test string
    # In real use, this would be an actual image
    test_image_base64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    
    print("📸 Testing with sample image data...")
    print()
    
    # Test 1: Direct ML Backend
    print("TEST 1: Direct ML Backend Call")
    print("-" * 70)
    
    try:
        response = requests.post(
            "http://localhost:5001/api/vision/analyze",
            json={"image_base64": test_image_base64},
            timeout=30
        )
        
        if response.ok:
            data = response.json()
            print("✅ ML Backend Response:")
            print(json.dumps(data, indent=2))
        else:
            print(f"❌ ML Backend Error: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"❌ ML Backend Connection Error: {e}")
    
    print()
    print()
    
    # Test 2: Through Gateway
    print("TEST 2: Through Gateway")
    print("-" * 70)
    
    try:
        response = requests.post(
            "http://localhost:5000/api/user/report",
            json={
                "type": "image",
                "image_base64": f"data:image/png;base64,{test_image_base64}",
                "location": "Test Location",
                "user_id": "test_user"
            },
            timeout=30
        )
        
        if response.ok:
            data = response.json()
            print("✅ Gateway Response:")
            print(json.dumps(data, indent=2))
        else:
            print(f"❌ Gateway Error: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"❌ Gateway Connection Error: {e}")
    
    print()
    print("="*70)
    print()
    print("NOTES:")
    print("• This test uses a minimal 1x1 pixel image")
    print("• For real testing, use actual emergency images")
    print("• Gemini Vision will analyze real images accurately")
    print("• Try images of: fire, accidents, medical emergencies")
    print()
    print("TO TEST WITH REAL IMAGES:")
    print("1. Open mobile app: http://localhost:8002")
    print("2. Click 📷 Photo button")
    print("3. Capture/upload emergency image")
    print("4. Watch AI analysis in real-time!")
    print()
    print("="*70)

if __name__ == "__main__":
    test_image_analysis()
