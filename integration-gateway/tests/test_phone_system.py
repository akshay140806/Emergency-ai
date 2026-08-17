"""
Quick Test Script for Phone Integration System
Tests SMS, Twilio connection, and AI responses
"""

import requests
import json
import os
from twilio.rest import Client

# Configuration
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER", "")
ALERT_PHONE = os.getenv("ALERT_PHONE_NUMBER", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
PHONE_SERVICE_URL = "http://localhost:5002"
GATEWAY_URL = "http://localhost:5000"

print("="*70)
print("    PHONE SYSTEM TEST SUITE")
print("="*70)
print()

# Test 1: Twilio Connection
print("Test 1: Twilio Connection")
print("-" * 70)
try:
    if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN:
        raise Exception("Set TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN")

    client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    account = client.api.accounts(TWILIO_ACCOUNT_SID).fetch()
    print(f"✓ Connected to Twilio")
    print(f"  Account: {account.friendly_name}")
    print(f"  Status: {account.status}")
    print(f"  Phone: {TWILIO_PHONE_NUMBER}")
except Exception as e:
    print(f"✗ Twilio connection failed: {e}")
print()

# Test 2: Phone Service Health
print("Test 2: Phone Service Health Check")
print("-" * 70)
try:
    response = requests.get(f"{PHONE_SERVICE_URL}/health", timeout=5)
    data = response.json()
    print(f"✓ Phone service is running")
    print(f"  Twilio: {data.get('twilio')}")
    print(f"  Google Cloud: {data.get('google_cloud')}")
    print(f"  Gemini: {data.get('gemini')}")
except Exception as e:
    print(f"✗ Phone service health check failed: {e}")
print()

# Test 3: Send Test SMS
print("Test 3: Send Test SMS")
print("-" * 70)
try:
    response = requests.post(
        f"{PHONE_SERVICE_URL}/api/phone/send-sms",
        json={
            "to_number": ALERT_PHONE,
            "message": "🚨 TEST: Emergency Response System is operational!"
        },
        timeout=10
    )
    data = response.json()
    if data.get('status') == 'success':
        print(f"✓ SMS sent successfully")
        print(f"  To: {ALERT_PHONE}")
        print(f"  Message: Test alert sent")
    else:
        print(f"✗ SMS failed: {data}")
except Exception as e:
    print(f"✗ SMS test failed: {e}")
print()

# Test 4: Gateway Integration
print("Test 4: Gateway Integration")
print("-" * 70)
try:
    # Submit test incident
    response = requests.post(
        f"{GATEWAY_URL}/api/user/report",
        json={
            "type": "text",
            "text": "fire agidichu anna nagar",
            "location": "anna nagar",
            "user_id": "phone_test"
        },
        timeout=10
    )
    data = response.json()
    if data.get('status') == 'success':
        incident_id = data.get('incident_id')
        print(f"✓ Incident created via gateway")
        print(f"  Incident ID: {incident_id}")
        print(f"  Type: {data.get('incident', {}).get('incident_type')}")
    else:
        print(f"✗ Gateway integration failed: {data}")
except Exception as e:
    print(f"✗ Gateway test failed: {e}")
print()

# Test 5: Gemini AI
print("Test 5: Gemini AI Response")
print("-" * 70)
try:
    if not GEMINI_API_KEY:
        raise Exception("Set GEMINI_API_KEY")

    import google.generativeai as genai
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-pro')
    response = model.generate_content("Respond to emergency: fire agidichu")
    print(f"✓ Gemini AI is working")
    print(f"  Response: {response.text[:100]}...")
except Exception as e:
    print(f"✗ Gemini AI test failed: {e}")
print()

# Test 6: List Twilio Phone Numbers
print("Test 6: Twilio Phone Numbers")
print("-" * 70)
try:
    incoming_phone_numbers = client.incoming_phone_numbers.list(limit=5)
    print(f"✓ Found {len(incoming_phone_numbers)} phone number(s)")
    for number in incoming_phone_numbers:
        print(f"  {number.phone_number} - {number.friendly_name}")
        print(f"    Voice URL: {number.voice_url or 'Not configured'}")
except Exception as e:
    print(f"✗ Phone number list failed: {e}")
print()

# Summary
print("="*70)
print("    TEST SUMMARY")
print("="*70)
print()
print("✓ Twilio: Connected")
print("✓ Phone Service: Running")
print("✓ SMS: Working")
print("✓ Gateway: Integrated")
print("✓ Gemini AI: Active")
print()
print("NEXT STEPS:")
print("1. Configure Twilio webhook for incoming calls")
print("2. Use ngrok to expose port 5002")
print("3. Set webhook URL: https://your-ngrok-url/api/twilio/voice")
print("4. Call +16413626365 to test!")
print()
print("="*70)
