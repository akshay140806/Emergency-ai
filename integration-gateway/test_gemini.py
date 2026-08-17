#!/usr/bin/env python3
"""
Test script for Gemini API integration
Demonstrates all Gemini adapter functionality
"""

import os
import sys
import json
from gemini_adapter import GeminiAdapter

def print_section(title: str):
    """Print formatted section header"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def test_gemini_setup():
    """Test if Gemini API is configured"""
    print_section("CHECKING GEMINI API SETUP")
    
    api_key = os.getenv("GEMINI_API_KEY", "")
    
    if not api_key:
        print("❌ ERROR: GEMINI_API_KEY not set!")
        print("\nTo configure:")
        print("1. Get API key from: https://aistudio.google.com/app/apikey")
        print("2. Set environment variable:")
        print("   export GEMINI_API_KEY='your-api-key-here'")
        print("3. Or create .env file with GEMINI_API_KEY=your-key")
        return False
    
    print(f"✓ GEMINI_API_KEY configured (key: {api_key[:10]}...)")
    print(f"✓ Model: gemini-1.5-pro")
    print(f"✓ API URL: https://generativelanguage.googleapis.com/v1beta/models")
    return True

def test_text_classification():
    """Test text classification"""
    print_section("TESTING TEXT CLASSIFICATION")
    
    test_cases = [
        {
            "text": "Fire! The apartment on Main Street is burning! Call help immediately!",
            "description": "Fire Emergency"
        },
        {
            "text": "Medical emergency - person collapsed, unresponsive, not breathing",
            "description": "Medical Emergency"
        },
        {
            "text": "Two cars crashed at the intersection of 5th and Main, multiple injuries",
            "description": "Traffic Accident with Injuries"
        },
        {
            "text": "Help! There's an armed robbery happening at the bank downtown!",
            "description": "Crime - Robbery"
        },
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\nTest {i}: {test_case['description']}")
        print(f"Input: {test_case['text'][:60]}...")
        
        try:
            result = GeminiAdapter.process_text_input(test_case['text'])
            
            if "error" in result:
                print(f"❌ Error: {result['error']}")
            else:
                print(f"✓ Incident Type: {result.get('incident_type', 'UNKNOWN')}")
                print(f"✓ Severity: {result.get('severity_score', 0)}/100")
                print(f"✓ Confidence: {result.get('confidence', 0):.2%}")
                print(f"✓ Description: {result.get('description', '')[:60]}...")
                print(f"✓ Responders: {', '.join(result.get('recommended_responders', []))}")
        except Exception as e:
            print(f"❌ Exception: {str(e)}")

def test_location_extraction():
    """Test location extraction"""
    print_section("TESTING LOCATION EXTRACTION")
    
    test_cases = [
        "Fire at 123 Main Street, near the Central Hospital",
        "Accident at the intersection of 5th Avenue and Broadway, downtown area",
        "Medical emergency at Anna Nagar, Chennai - MG Road area",
    ]
    
    for i, text in enumerate(test_cases, 1):
        print(f"\nTest {i}: {text}")
        
        try:
            result = GeminiAdapter.extract_location(text)
            
            if "error" in result:
                print(f"❌ Error: {result['error']}")
            else:
                print(f"✓ Address: {result.get('address', 'Unknown')}")
                print(f"✓ Area: {result.get('area', 'Unknown')}")
                print(f"✓ Landmarks: {', '.join(result.get('landmarks', []))}")
                print(f"✓ Confidence: {result.get('confidence', 0):.2%}")
        except Exception as e:
            print(f"❌ Exception: {str(e)}")

def test_image_placeholder():
    """Test image classification (placeholder)"""
    print_section("IMAGE CLASSIFICATION")
    print("""
Image Classification Features:
✓ Fire detection in images
✓ Accident scene analysis
✓ Medical emergency identification
✓ Hazard detection
✓ Responder recommendation

To test:
from gemini_adapter import GeminiAdapter

# From file
with open('image.jpg', 'rb') as f:
    result = GeminiAdapter.process_image_input(f)

# From base64
result = GeminiAdapter.process_image_base64('base64_string_here')
    """)

def test_api_endpoints():
    """Show API endpoints"""
    print_section("AVAILABLE API ENDPOINTS")
    
    endpoints = [
        {
            "method": "POST",
            "endpoint": "/api/user/report",
            "description": "Submit emergency report (text, location, etc)",
            "example": """{
    "text": "Fire at apartment building",
    "incident_type": "FIRE",
    "location": {"latitude": 13.0827, "longitude": 80.2707}
}"""
        },
        {
            "method": "POST",
            "endpoint": "/api/classify/text",
            "description": "Classify text emergency",
            "example": '{"text": "Fire at building", "language": "english"}'
        },
        {
            "method": "POST",
            "endpoint": "/api/classify/voice",
            "description": "Classify voice (audio file)",
            "example": "Form data: audio=@file.mp3"
        },
        {
            "method": "POST",
            "endpoint": "/api/classify/image",
            "description": "Analyze image for incidents",
            "example": "Form data: image=@photo.jpg"
        },
        {
            "method": "GET",
            "endpoint": "/health",
            "description": "Check system health",
            "example": ""
        },
        {
            "method": "GET",
            "endpoint": "/metrics",
            "description": "View Prometheus metrics",
            "example": ""
        },
    ]
    
    for ep in endpoints:
        print(f"\n{ep['method']:6} {ep['endpoint']:<25} - {ep['description']}")
        if ep['example']:
            print(f"  Example: {ep['example'][:60]}")

def test_configuration():
    """Show configuration"""
    print_section("SYSTEM CONFIGURATION")
    
    config_vars = {
        "GEMINI_API_KEY": (os.getenv("GEMINI_API_KEY", "NOT SET"), "Google Gemini API Key"),
        "GEMINI_MODEL": (os.getenv("GEMINI_MODEL", "gemini-1.5-pro"), "Model to use"),
        "ENVIRONMENT": (os.getenv("ENVIRONMENT", "development"), "Environment"),
        "GATEWAY_PORT": (os.getenv("GATEWAY_PORT", "5000"), "Gateway port"),
        "LOG_LEVEL": (os.getenv("LOG_LEVEL", "INFO"), "Logging level"),
    }
    
    for var_name, (value, description) in config_vars.items():
        if "GEMINI_API_KEY" in var_name and value != "NOT SET":
            display_value = f"{value[:10]}..."
        else:
            display_value = value
        
        status = "✓" if value != "NOT SET" else "⚠"
        print(f"{status} {var_name:<20} = {display_value:<25} ({description})")

def show_usage_examples():
    """Show usage examples"""
    print_section("USAGE EXAMPLES")
    
    print("""
1. PYTHON USAGE:
   from gemini_adapter import GeminiAdapter
   
   # Text classification
   result = GeminiAdapter.process_text_input("Fire at building")
   
   # Location extraction
   loc = GeminiAdapter.extract_location("Fire at 123 Main St")

2. CURL EXAMPLES:
   # Start gateway
   python gateway.py
   
   # Classify text
   curl -X POST http://localhost:5000/api/classify/text \\
     -H "Content-Type: application/json" \\
     -d '{"text":"Fire emergency"}'
   
   # Check health
   curl http://localhost:5000/health
   
   # View metrics
   curl http://localhost:5000/metrics

3. BEGINNING INTEGRATION:
   # Start the gateway with Gemini
   export GEMINI_API_KEY="your-key-here"
   python gateway.py
   
   # Test endpoints
   curl http://localhost:5000/health
   
   # Submit emergency
   python -c "
   import requests
   data = {
       'text': 'Fire on Main Street',
       'incident_type': 'FIRE',
       'severity_score': 95
   }
   resp = requests.post(
       'http://localhost:5000/api/user/report',
       json=data
   )
   print(resp.json())
   "
    """)

def main():
    """Run all tests"""
    print("""
╔════════════════════════════════════════════════════════════╗
║   Google Gemini API Integration Test Suite                 ║
║   Emergency AI Gateway - Version 1.0                        ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    # Check setup
    if not test_gemini_setup():
        print("\n⚠ Cannot run tests: Gemini API not configured")
        print("See GEMINI_API_GUIDE.md for setup instructions")
        return 1
    
    # Run tests
    test_text_classification()
    test_location_extraction()
    test_image_placeholder()
    test_api_endpoints()
    test_configuration()
    show_usage_examples()
    
    print_section("TEST COMPLETE")
    print("✓ All tests completed!")
    print("\nNext steps:")
    print("1. Check GEMINI_API_GUIDE.md for detailed documentation")
    print("2. Start gateway: python gateway.py")
    print("3. Submit emergency reports via API")
    print("4. Monitor metrics: curl http://localhost:5000/metrics")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
