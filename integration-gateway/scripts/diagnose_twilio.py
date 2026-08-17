"""
Diagnose Twilio Issues
Check call logs, webhook configuration, and account status
"""

from twilio.rest import Client
from datetime import datetime, timedelta
import os

# Twilio credentials from environment
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER", "")

print("="*70)
print("    TWILIO DIAGNOSTICS")
print("="*70)
print()

try:
    if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN or not TWILIO_PHONE_NUMBER:
        raise Exception("Set TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN and TWILIO_PHONE_NUMBER environment variables")

    client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    
    # Check account
    print("1. ACCOUNT STATUS")
    print("-" * 70)
    account = client.api.accounts(TWILIO_ACCOUNT_SID).fetch()
    print(f"   Name: {account.friendly_name}")
    print(f"   Status: {account.status}")
    print(f"   Type: {account.type}")
    
    balance = client.balance.fetch()
    print(f"   Balance: {balance.currency} {balance.balance}")
    print()
    
    # Check phone number configuration
    print("2. PHONE NUMBER CONFIGURATION")
    print("-" * 70)
    numbers = client.incoming_phone_numbers.list(phone_number=TWILIO_PHONE_NUMBER)
    
    if numbers:
        number = numbers[0]
        print(f"   Phone: {number.phone_number}")
        print(f"   Friendly Name: {number.friendly_name}")
        print(f"   Voice URL: {number.voice_url or 'NOT CONFIGURED ❌'}")
        print(f"   Voice Method: {number.voice_method}")
        print(f"   Status Callback: {number.status_callback or 'None'}")
        print(f"   Capabilities:")
        print(f"     - Voice: {number.capabilities['voice']}")
        print(f"     - SMS: {number.capabilities['sms']}")
        print()
        
        if not number.voice_url or 'demo.twilio.com' in number.voice_url:
            print("   ⚠️  WARNING: Voice webhook not configured!")
            print("   Current URL points to Twilio demo, not your server")
            print()
    else:
        print("   ❌ Phone number not found!")
        print()
    
    # Check verified numbers
    print("3. VERIFIED CALLER IDs")
    print("-" * 70)
    verified = client.outgoing_caller_ids.list(limit=20)
    if verified:
        for caller in verified:
            print(f"   ✓ {caller.phone_number} - {caller.friendly_name}")
    else:
        print("   No verified numbers found")
        print("   Trial accounts need verified numbers to receive calls")
    print()
    
    # Check recent calls
    print("4. RECENT CALL LOGS (Last 10)")
    print("-" * 70)
    calls = client.calls.list(limit=10)
    
    if calls:
        for call in calls:
            print(f"   Call SID: {call.sid}")
            print(f"   From: {call.from_}")
            print(f"   To: {call.to}")
            print(f"   Status: {call.status}")
            print(f"   Direction: {call.direction}")
            print(f"   Duration: {call.duration} seconds")
            print(f"   Start Time: {call.start_time}")
            
            if call.status == 'failed':
                print(f"   ❌ Error Code: {call.error_code}")
                print(f"   ❌ Error Message: {call.error_message}")
            
            print()
    else:
        print("   No recent calls found")
        print()
    
    # Check recent messages
    print("5. RECENT SMS (Last 5)")
    print("-" * 70)
    messages = client.messages.list(limit=5)
    
    if messages:
        for msg in messages:
            print(f"   From: {msg.from_}")
            print(f"   To: {msg.to}")
            print(f"   Status: {msg.status}")
            print(f"   Body: {msg.body[:50]}...")
            print(f"   Time: {msg.date_created}")
            print()
    else:
        print("   No recent messages")
        print()
    
    # Recommendations
    print("="*70)
    print("    RECOMMENDATIONS")
    print("="*70)
    print()
    
    if account.type == 'Trial':
        print("⚠️  TRIAL ACCOUNT LIMITATIONS:")
        print("   - Can only receive calls from verified numbers")
        print("   - Need to verify caller's number first")
        print()
        print("   Fix: Verify your number at:")
        print("   https://console.twilio.com/us1/develop/phone-numbers/manage/verified")
        print()
    
    if not number.voice_url or 'demo.twilio.com' in number.voice_url:
        print("❌ WEBHOOK NOT CONFIGURED:")
        print("   Your phone number is not connected to your server")
        print()
        print("   Fix: Configure webhook URL:")
        print("   1. Go to: https://console.twilio.com/us1/develop/phone-numbers/manage/incoming")
        print(f"   2. Click on: {TWILIO_PHONE_NUMBER}")
        print("   3. Set Voice URL to your ngrok URL")
        print("   4. Example: https://your-ngrok-url.ngrok-free.dev/api/twilio/voice")
        print()
    
    balance_amount = float(balance.balance)
    if balance_amount < 1:
        print("⚠️  LOW BALANCE:")
        print(f"   Current balance: ${balance_amount}")
        print("   Add more credits at:")
        print("   https://console.twilio.com/us1/billing")
        print()

except Exception as e:
    print(f"❌ Error: {e}")
    print()

print("="*70)
print("    NEXT STEPS")
print("="*70)
print()
print("1. Verify your phone number (if trial account)")
print("2. Configure webhook URL with your ngrok URL")
print("3. Test call again")
print()
print("="*70)
