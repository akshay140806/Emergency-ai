"""
Check Twilio Account Balance
"""

from twilio.rest import Client
import os

# Twilio credentials from environment
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")

print("="*70)
print("    TWILIO ACCOUNT STATUS")
print("="*70)
print()

try:
    if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN:
        raise Exception("Set TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN environment variables")

    client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    
    # Get account details
    account = client.api.accounts(TWILIO_ACCOUNT_SID).fetch()
    print(f"Account Name: {account.friendly_name}")
    print(f"Account Status: {account.status}")
    print(f"Account Type: {account.type}")
    print()
    
    # Get balance
    balance = client.balance.fetch()
    print(f"Current Balance: {balance.currency} {balance.balance}")
    print()
    
    # Get phone numbers
    print("Phone Numbers:")
    numbers = client.incoming_phone_numbers.list(limit=10)
    for number in numbers:
        print(f"  {number.phone_number} - {number.friendly_name}")
        print(f"    Status: Active")
        print(f"    Capabilities: Voice={number.capabilities['voice']}, SMS={number.capabilities['sms']}")
    print()
    
    # Check if trial account
    if account.type == 'Trial':
        print("⚠️  TRIAL ACCOUNT DETECTED")
        print()
        print("Trial Account Limitations:")
        print("  - Can only call/SMS verified numbers")
        print("  - Limited credits")
        print("  - Twilio branding on calls")
        print()
        print("To receive calls from any number, you need to:")
        print("  1. Upgrade to a paid account")
        print("  2. Add credits to your account")
        print()
    
    # Parse balance
    balance_amount = float(balance.balance)
    if balance_amount <= 0:
        print("❌ INSUFFICIENT BALANCE")
        print()
        print("Your account balance is $0 or negative.")
        print("You need to add credits to make/receive calls.")
        print()
    elif balance_amount < 5:
        print("⚠️  LOW BALANCE WARNING")
        print()
        print(f"Your balance (${balance_amount}) is low.")
        print("Consider adding more credits.")
        print()
    else:
        print("✅ SUFFICIENT BALANCE")
        print()
        print(f"Your balance (${balance_amount}) is good.")
        print()
    
except Exception as e:
    print(f"❌ Error checking account: {e}")
    print()

print("="*70)
print("    HOW TO ADD CREDITS")
print("="*70)
print()
print("1. Go to: https://console.twilio.com/us1/billing/manage-billing/billing-overview")
print("2. Click 'Add Funds' or 'Upgrade Account'")
print("3. Add at least $20 for testing")
print("4. Wait 2-3 minutes for credits to appear")
print()
print("Recommended: $20 = ~1500 minutes of calls")
print()
print("="*70)
