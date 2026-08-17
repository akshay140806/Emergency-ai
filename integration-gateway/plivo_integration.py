"""
Plivo Integration for Emergency Response System
Better alternative to Twilio - no trial restrictions!
"""

from flask import Flask, request, Response
import plivo
import requests
import os
import json
from datetime import datetime

# ============================================================================
# CONFIGURATION - Add your Plivo credentials here
# ============================================================================

# Plivo Configuration
PLIVO_AUTH_ID = os.getenv('PLIVO_AUTH_ID', 'your_auth_id_here')
PLIVO_AUTH_TOKEN = os.getenv('PLIVO_AUTH_TOKEN', 'your_auth_token_here')
PLIVO_PHONE_NUMBER = os.getenv('PLIVO_PHONE_NUMBER', '+91xxxxxxxxxx')  # Your Plivo number

# Alert phone numbers
ALERT_PHONE_NUMBERS = [
    '+919840126324',
]

# AI Configuration
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')

# Integration Gateway
GATEWAY_URL = "http://localhost:5000"

# ============================================================================
# INITIALIZE SERVICES
# ============================================================================

app = Flask(__name__)

# Initialize Plivo client
try:
    plivo_client = plivo.RestClient(auth_id=PLIVO_AUTH_ID, auth_token=PLIVO_AUTH_TOKEN)
    print("✓ Plivo client initialized")
except Exception as e:
    print(f"✗ Plivo initialization failed: {e}")
    plivo_client = None

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def classify_emergency(text):
    """Send text to ML backend for classification"""
    try:
        response = requests.post(
            f"{GATEWAY_URL}/api/user/report",
            json={
                "type": "text",
                "text": text,
                "location": "Unknown",
                "user_id": "phone_caller"
            },
            timeout=10
        )
        return response.json()
    except Exception as e:
        print(f"Error classifying emergency: {e}")
        return None

def generate_ai_response(text, incident_type=None):
    """Generate AI response using Gemini"""
    try:
        if not GEMINI_API_KEY:
            raise Exception("GEMINI_API_KEY is not configured")

        import google.generativeai as genai
        genai.configure(api_key=GEMINI_API_KEY)
        
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        prompt = f"""You are an emergency response AI assistant. A caller said: "{text}"
        
Incident type detected: {incident_type or 'Unknown'}

Respond with:
1. Calm, empathetic acknowledgment
2. Ask for critical information (location, number of people affected)
3. Provide immediate safety instructions
4. Assure help is on the way

Keep response under 50 words. Be direct and clear. Support Tamil/Tanglish if needed."""

        response = model.generate_content(prompt)
        return response.text
    
    except Exception as e:
        print(f"Error generating AI response: {e}")
        return "Emergency services have been notified. Please stay calm. Can you tell me your exact location?"

def send_sms_alert(phone_number, message):
    """Send SMS alert via Plivo"""
    if not plivo_client:
        print("Plivo not configured - SMS not sent")
        return False
    
    try:
        response = plivo_client.messages.create(
            src=PLIVO_PHONE_NUMBER,
            dst=phone_number,
            text=message
        )
        print(f"✓ SMS sent to {phone_number}: {response.message_uuid}")
        return True
    except Exception as e:
        print(f"✗ SMS failed: {e}")
        return False

def alert_responders(incident_data):
    """Alert all responders via SMS"""
    incident_type = incident_data.get('incident', {}).get('incident_type', 'UNKNOWN')
    location = incident_data.get('incident', {}).get('location', 'Unknown')
    
    message = f"""🚨 EMERGENCY ALERT
Type: {incident_type}
Location: {location}
Time: {datetime.now().strftime('%H:%M:%S')}
Status: PENDING
Action: Respond immediately"""

    for phone in ALERT_PHONE_NUMBERS:
        send_sms_alert(phone, message)

# ============================================================================
# PLIVO WEBHOOK ENDPOINTS
# ============================================================================

@app.route('/api/plivo/voice', methods=['POST'])
def handle_incoming_call():
    """Handle incoming emergency call"""
    print("📞 Incoming call received")
    
    # Plivo uses XML response (similar to Twilio TwiML)
    response = plivo.XML.Response()
    
    # Greet caller
    speak = response.add(plivo.XML.Speak(
        "Emergency services. Please describe your emergency.",
        voice='WOMAN',
        language='en-IN'
    ))
    
    # Get speech input
    get_input = response.add(plivo.XML.GetInput(
        action=f'{request.url_root}api/plivo/process-speech',
        method='POST',
        input_type='speech',
        speech_end_timeout='3',
        language='en-IN'
    ))
    get_input.add(plivo.XML.Speak(
        "Please speak now.",
        voice='WOMAN',
        language='en-IN'
    ))
    
    return Response(response.to_string(), mimetype='text/xml')

@app.route('/api/plivo/process-speech', methods=['POST'])
def process_speech():
    """Process speech input from caller"""
    print("🎤 Processing speech input")
    
    # Get transcribed speech from Plivo
    speech_result = request.form.get('Speech', '')
    
    print(f"Transcription: {speech_result}")
    
    response = plivo.XML.Response()
    
    if not speech_result:
        response.add(plivo.XML.Speak(
            "I couldn't understand. Please speak clearly.",
            voice='WOMAN',
            language='en-IN'
        ))
        response.add(plivo.XML.Redirect(f'{request.url_root}api/plivo/voice'))
        return Response(response.to_string(), mimetype='text/xml')
    
    # Classify emergency
    incident_data = classify_emergency(speech_result)
    
    if incident_data:
        incident_type = incident_data.get('incident', {}).get('incident_type', 'UNKNOWN')
        print(f"✓ Classified as: {incident_type}")
        
        # Generate AI response
        ai_response = generate_ai_response(speech_result, incident_type)
        
        # Respond to caller
        response.add(plivo.XML.Speak(
            ai_response,
            voice='WOMAN',
            language='en-IN'
        ))
        
        # Alert responders
        alert_responders(incident_data)
        
        # Ask for more information
        get_input = response.add(plivo.XML.GetInput(
            action=f'{request.url_root}api/plivo/gather-details',
            method='POST',
            input_type='speech',
            speech_end_timeout='3',
            language='en-IN'
        ))
        get_input.add(plivo.XML.Speak(
            "What is your exact location?",
            voice='WOMAN',
            language='en-IN'
        ))
    else:
        response.add(plivo.XML.Speak(
            "Emergency services have been notified. Help is on the way.",
            voice='WOMAN',
            language='en-IN'
        ))
    
    return Response(response.to_string(), mimetype='text/xml')

@app.route('/api/plivo/gather-details', methods=['POST'])
def gather_details():
    """Gather additional details from caller"""
    print("📝 Gathering additional details")
    
    speech_result = request.form.get('Speech', '')
    print(f"Location/Details: {speech_result}")
    
    response = plivo.XML.Response()
    response.add(plivo.XML.Speak(
        "Thank you. Emergency responders are on their way. Stay on the line if you need further assistance.",
        voice='WOMAN',
        language='en-IN'
    ))
    
    # Keep call open for updates
    response.add(plivo.XML.Wait(length=2))
    response.add(plivo.XML.Speak(
        "Help is coming. Stay safe.",
        voice='WOMAN',
        language='en-IN'
    ))
    
    return Response(response.to_string(), mimetype='text/xml')

# ============================================================================
# MANUAL CALL ENDPOINTS (for testing)
# ============================================================================

@app.route('/api/phone/make-call', methods=['POST'])
def make_outbound_call():
    """Make outbound call to responder"""
    if not plivo_client:
        return {"error": "Plivo not configured"}, 500
    
    data = request.json
    to_number = data.get('to_number')
    message = data.get('message', 'Emergency alert')
    
    try:
        response = plivo_client.calls.create(
            from_=PLIVO_PHONE_NUMBER,
            to_=to_number,
            answer_url=f'{request.url_root}api/plivo/outbound-message',
            answer_method='POST'
        )
        return {"status": "success", "call_uuid": response.call_uuid}
    except Exception as e:
        return {"error": str(e)}, 500

@app.route('/api/plivo/outbound-message', methods=['POST'])
def outbound_message():
    """Handle outbound call message"""
    message = request.args.get('message', 'Emergency alert')
    
    response = plivo.XML.Response()
    response.add(plivo.XML.Speak(message, voice='WOMAN', language='en-IN'))
    
    return Response(response.to_string(), mimetype='text/xml')

@app.route('/api/phone/send-sms', methods=['POST'])
def send_sms():
    """Send SMS message"""
    data = request.json
    to_number = data.get('to_number')
    message = data.get('message')
    
    success = send_sms_alert(to_number, message)
    
    if success:
        return {"status": "success"}
    else:
        return {"error": "SMS failed"}, 500

# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.route('/health', methods=['GET'])
def health():
    """Health check"""
    return {
        "status": "running",
        "provider": "plivo",
        "plivo": "configured" if plivo_client else "not configured",
        "gemini": "configured" if GEMINI_API_KEY else "not configured"
    }

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("="*70)
    print("    PLIVO PHONE INTEGRATION SERVICE")
    print("="*70)
    print("Handles incoming calls, voice recognition, and SMS alerts")
    print()
    print("Configuration:")
    print(f"  Plivo: {'✓ Configured' if plivo_client else '✗ Not configured'}")
    print(f"  Gemini AI: {'✓ Configured' if GEMINI_API_KEY else '✗ Not configured'}")
    print()
    print("Endpoints:")
    print("  POST /api/plivo/voice - Incoming call webhook")
    print("  POST /api/phone/make-call - Make outbound call")
    print("  POST /api/phone/send-sms - Send SMS")
    print()
    print("Running on: http://localhost:5004")
    print("="*70)
    
    debug_mode = os.getenv("FLASK_DEBUG", "false").lower() in ("1", "true", "yes")
    app.run(host='0.0.0.0', port=5004, debug=debug_mode)
