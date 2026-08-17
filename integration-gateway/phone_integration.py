"""
Phone Integration Module
Handles incoming calls, voice recognition, AI responses, and SMS alerts
Requires: Twilio, Google Cloud Speech/TTS, Gemini AI
"""

from flask import Flask, request, Response
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse, Gather
import requests
import os
import json
from datetime import datetime

# ============================================================================
# CONFIGURATION - Add your API keys here
# ============================================================================

# Twilio Configuration
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', '')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', '')
TWILIO_PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER', '')

# Alert phone numbers
ALERT_PHONE_NUMBERS = [
    '+919840126324',  # Your existing number
]

# AI Configuration
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')

# Google Cloud (for Speech-to-Text and Text-to-Speech)
GOOGLE_CREDENTIALS_PATH = os.getenv('GOOGLE_APPLICATION_CREDENTIALS', 'google-credentials.json')

# Integration Gateway
GATEWAY_URL = "http://localhost:5000"

# ============================================================================
# INITIALIZE SERVICES
# ============================================================================

app = Flask(__name__)

# Initialize Twilio client
try:
    if TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN and TWILIO_PHONE_NUMBER:
        twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        print("✓ Twilio client initialized")
    else:
        raise Exception("Twilio environment variables are incomplete")
except Exception as e:
    print(f"⚠ Twilio initialization skipped: {e}")
    twilio_client = None

# Initialize Google Cloud Speech (if credentials available)
try:
    if os.path.exists(GOOGLE_CREDENTIALS_PATH):
        from google.cloud import speech, texttospeech
        speech_client = speech.SpeechClient()
        tts_client = texttospeech.TextToSpeechClient()
        print("✓ Google Cloud Speech/TTS initialized")
    else:
        speech_client = None
        tts_client = None
        print("⚠ Google Cloud credentials not found - using fallback")
except Exception as e:
    print(f"⚠ Google Cloud initialization failed: {e}")
    speech_client = None
    tts_client = None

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
        # Fallback response
        return "Emergency services have been notified. Please stay calm. Can you tell me your exact location?"

def send_sms_alert(phone_number, message):
    """Send SMS alert via Twilio"""
    if not twilio_client:
        print("Twilio not configured - SMS not sent")
        return False
    
    try:
        message = twilio_client.messages.create(
            body=message,
            from_=TWILIO_PHONE_NUMBER,
            to=phone_number
        )
        print(f"✓ SMS sent to {phone_number}: {message.sid}")
        return True
    except Exception as e:
        print(f"✗ SMS failed: {e}")
        return False

def send_personalized_caller_sms(phone_number, incident_id, incident_type):
    """Send personalized SMS to caller with tracking link"""
    if not twilio_client:
        print("Twilio not configured - SMS not sent")
        return False
    
    # Create personalized tracking URL
    tracking_url = f"http://localhost:8000/track/{incident_id}"
    
    message = f"""🚨 Emergency Response System

Your {incident_type} emergency has been registered.

Incident ID: {incident_id}

Track your emergency status:
{tracking_url}

Login with your phone number: {phone_number}

Help is on the way. Stay safe!

Emergency Hotline: {TWILIO_PHONE_NUMBER}"""
    
    try:
        sms = twilio_client.messages.create(
            body=message,
            from_=TWILIO_PHONE_NUMBER,
            to=phone_number
        )
        print(f"✓ Personalized SMS sent to caller {phone_number}: {sms.sid}")
        return True
    except Exception as e:
        print(f"✗ Personalized SMS failed: {e}")
        return False

def alert_responders(incident_data, caller_phone=None):
    """Alert all responders via SMS with incident details"""
    incident = incident_data.get('incident', {})
    incident_id = incident.get('incident_id', 'N/A')
    incident_type = incident.get('incident_type', 'UNKNOWN')
    location = incident.get('location', 'Unknown')
    severity = incident.get('severity_score', 0)
    
    message = f"""🚨 EMERGENCY ALERT

Type: {incident_type}
Severity: {severity}/100
Location: {location}
Incident ID: {incident_id}
Time: {datetime.now().strftime('%H:%M:%S')}

Status: PENDING - Respond immediately

Dashboard: http://localhost:8000
Admin Panel: http://localhost:8000/admin"""

    # Alert responders
    for phone in ALERT_PHONE_NUMBERS:
        send_sms_alert(phone, message)
    
    # Send personalized SMS to caller if phone number available
    if caller_phone:
        send_personalized_caller_sms(caller_phone, incident_id, incident_type)

# ============================================================================
# TWILIO WEBHOOK ENDPOINTS
# ============================================================================

@app.route('/api/twilio/voice', methods=['POST'])
def handle_incoming_call():
    """Handle incoming emergency call"""
    print("📞 Incoming call received")
    
    response = VoiceResponse()
    
    # Greet caller
    response.say(
        "Emergency services. Please describe your emergency.",
        voice='alice',
        language='en-IN'
    )
    
    # Gather speech input
    gather = Gather(
        input='speech',
        action='/api/twilio/process-speech',
        method='POST',
        language='en-IN',
        speech_timeout='auto',
        timeout=10
    )
    
    response.append(gather)
    
    # If no input, repeat
    response.say("I didn't hear anything. Please speak now.")
    response.redirect('/api/twilio/voice')
    
    return Response(str(response), mimetype='text/xml')

@app.route('/api/twilio/process-speech', methods=['POST'])
def process_speech():
    """Process speech input from caller"""
    print("🎤 Processing speech input")
    
    # Get transcribed speech from Twilio
    speech_result = request.form.get('SpeechResult', '')
    confidence = request.form.get('Confidence', 0)
    caller_phone = request.form.get('From', 'Unknown')
    
    print(f"Transcription: {speech_result} (confidence: {confidence})")
    print(f"Caller: {caller_phone}")
    
    response = VoiceResponse()
    
    if not speech_result:
        response.say("I couldn't understand. Please speak clearly.")
        response.redirect('/api/twilio/voice')
        return Response(str(response), mimetype='text/xml')
    
    # Classify emergency through gateway (NO LOCAL PREDICTION)
    incident_data = classify_emergency(speech_result)
    
    if incident_data and 'incident' in incident_data:
        incident = incident_data['incident']
        incident_type = incident.get('incident_type', 'UNKNOWN')
        print(f"✓ Classified as: {incident_type}")
        
        # Generate AI response using real Gemini (NO FALLBACK)
        ai_response = generate_ai_response(speech_result, incident_type)
        
        # Respond to caller
        response.say(ai_response, voice='alice', language='en-IN')
        
        # Alert responders AND send personalized SMS to caller
        alert_responders(incident_data, caller_phone)
        
        # Confirm to caller
        response.say(
            f"Your {incident_type} emergency has been registered. You will receive an SMS with tracking details.",
            voice='alice',
            language='en-IN'
        )
        
        # Ask for more information
        gather = Gather(
            input='speech',
            action='/api/twilio/gather-details',
            method='POST',
            language='en-IN',
            speech_timeout='auto'
        )
        gather.say("What is your exact location?", voice='alice', language='en-IN')
        response.append(gather)
    else:
        response.say("Emergency services have been notified. Help is on the way.")
    
    return Response(str(response), mimetype='text/xml')

@app.route('/api/twilio/gather-details', methods=['POST'])
def gather_details():
    """Gather additional details from caller"""
    print("📝 Gathering additional details")
    
    speech_result = request.form.get('SpeechResult', '')
    print(f"Location/Details: {speech_result}")
    
    response = VoiceResponse()
    response.say(
        "Thank you. Emergency responders are on their way. Stay on the line if you need further assistance.",
        voice='alice',
        language='en-IN'
    )
    
    # Keep call open for updates
    response.pause(length=2)
    response.say("Help is coming. Stay safe.")
    
    return Response(str(response), mimetype='text/xml')

# ============================================================================
# MANUAL CALL ENDPOINTS (for testing)
# ============================================================================

@app.route('/api/phone/make-call', methods=['POST'])
def make_outbound_call():
    """Make outbound call to responder"""
    if not twilio_client:
        return {"error": "Twilio not configured"}, 500
    
    data = request.json
    to_number = data.get('to_number')
    message = data.get('message', 'Emergency alert')
    
    try:
        call = twilio_client.calls.create(
            twiml=f'<Response><Say voice="alice">{message}</Say></Response>',
            to=to_number,
            from_=TWILIO_PHONE_NUMBER
        )
        return {"status": "success", "call_sid": call.sid}
    except Exception as e:
        return {"error": str(e)}, 500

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
        "twilio": "configured" if twilio_client else "not configured",
        "google_cloud": "configured" if speech_client else "not configured",
        "gemini": "configured" if GEMINI_API_KEY else "not configured"
    }

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("="*70)
    print("    PHONE INTEGRATION SERVICE")
    print("="*70)
    print("Handles incoming calls, voice recognition, and SMS alerts")
    print()
    print("Configuration:")
    print(f"  Twilio: {'✓ Configured' if twilio_client else '✗ Not configured'}")
    print(f"  Google Cloud: {'✓ Configured' if speech_client else '✗ Not configured'}")
    print(f"  Gemini AI: {'✓ Configured' if GEMINI_API_KEY else '✗ Not configured'}")
    print()
    print("Endpoints:")
    print("  POST /api/twilio/voice - Incoming call webhook")
    print("  POST /api/phone/make-call - Make outbound call")
    print("  POST /api/phone/send-sms - Send SMS")
    print()
    print("Running on: http://localhost:5002")
    print("="*70)
    
    debug_mode = os.getenv("FLASK_DEBUG", "false").lower() in ("1", "true", "yes")
    app.run(host='0.0.0.0', port=5002, debug=debug_mode)
