"""
SMS Handler for Emergency Response
Receives SMS messages and creates incidents
Works perfectly with trial accounts!
"""

from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import requests
import os

app = Flask(__name__)

GATEWAY_URL = "http://localhost:5000"

@app.route('/api/twilio/sms', methods=['POST'])
def handle_sms():
    """Handle incoming SMS"""
    # Get SMS details
    from_number = request.form.get('From')
    message_body = request.form.get('Body')
    
    print(f"📱 SMS received from {from_number}: {message_body}")
    
    # Submit to gateway
    try:
        response = requests.post(
            f"{GATEWAY_URL}/api/user/report",
            json={
                "type": "text",
                "text": message_body,
                "location": "Unknown",
                "user_id": from_number
            },
            timeout=10
        )
        
        incident_data = response.json()
        incident_type = incident_data.get('incident', {}).get('incident_type', 'UNKNOWN')
        
        # Send confirmation SMS
        resp = MessagingResponse()
        resp.message(f"✅ Emergency received: {incident_type}. Help is on the way!")
        
        print(f"✓ Incident created: {incident_type}")
        
    except Exception as e:
        print(f"✗ Error: {e}")
        resp = MessagingResponse()
        resp.message("❌ Error processing emergency. Please call emergency services.")
    
    return str(resp)

if __name__ == '__main__':
    print("="*70)
    print("    SMS EMERGENCY HANDLER")
    print("="*70)
    print("Receives SMS emergencies and creates incidents")
    print()
    print("Running on: http://localhost:5003")
    print()
    print("Configure in Twilio:")
    print("  SMS URL: https://your-ngrok-url/api/twilio/sms")
    print("="*70)
    
    debug_mode = os.getenv("FLASK_DEBUG", "false").lower() in ("1", "true", "yes")
    app.run(host='0.0.0.0', port=5003, debug=debug_mode)
