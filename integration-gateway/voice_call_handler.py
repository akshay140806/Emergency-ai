"""
Voice Call Handler for Emergency System
Handles incoming voice calls with speech recognition and AI responses
Works with Twilio - optimized for trial account
"""

from flask import Flask, request, Response
from twilio.twiml.voice_response import VoiceResponse, Gather
import requests
import json
from datetime import datetime
import os

app = Flask(__name__)

# Configuration
GATEWAY_URL = "http://localhost:5000"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
ALERT_NUMBER = "+919840126324"

# Store call sessions
call_sessions = {}

@app.route('/voice/incoming', methods=['POST'])
def incoming_call():
    """Handle incoming voice call"""
    response = VoiceResponse()
    
    # Get caller info
    caller = request.form.get('From', 'Unknown')
    call_sid = request.form.get('CallSid', 'Unknown')
    
    print(f"\n{'='*70}")
    print(f"📞 INCOMING CALL")
    print(f"{'='*70}")
    print(f"From: {caller}")
    print(f"Call SID: {call_sid}")
    print(f"{'='*70}\n")
    
    # Initialize session
    call_sessions[call_sid] = {
        'caller': caller,
        'start_time': datetime.now().isoformat(),
        'attempts': 0
    }
    
    # Welcome message (Tamil + English)
    response.say(
        "Emergency services. Please describe your emergency in Tamil or English.",
        voice='alice',
        language='en-IN'
    )
    
    # Gather speech input
    gather = Gather(
        input='speech',
        action='/voice/process',
        method='POST',
        language='ta-IN en-IN',  # Tamil and English
        speech_timeout='auto',
        timeout=10
    )
    
    gather.say(
        "Speak now.",
        voice='alice',
        language='en-IN'
    )
    
    response.append(gather)
    
    # If no input
    response.say(
        "We did not receive any input. Please call again.",
        voice='alice',
        language='en-IN'
    )
    
    return Response(str(response), mimetype='text/xml')


@app.route('/voice/process', methods=['POST'])
def process_speech():
    """Process speech input and classify emergency"""
    response = VoiceResponse()
    
    # Get speech result
    speech_result = request.form.get('SpeechResult', '')
    confidence = request.form.get('Confidence', '0')
    caller = request.form.get('From', 'Unknown')
    call_sid = request.form.get('CallSid', 'Unknown')
    
    print(f"\n{'='*70}")
    print(f"🎤 SPEECH RECEIVED")
    print(f"{'='*70}")
    print(f"Caller: {caller}")
    print(f"Speech: {speech_result}")
    print(f"Confidence: {confidence}")
    print(f"{'='*70}\n")
    
    if not speech_result:
        response.say(
            "Sorry, I could not understand. Please try again.",
            voice='alice',
            language='en-IN'
        )
        response.redirect('/voice/incoming')
        return Response(str(response), mimetype='text/xml')
    
    # Update session
    if call_sid in call_sessions:
        call_sessions[call_sid]['speech'] = speech_result
        call_sessions[call_sid]['confidence'] = confidence
    
    # Classify with ML Backend
    try:
        print("🤖 Classifying emergency...")
        ml_response = requests.post(
            f"{GATEWAY_URL}/api/user/report",
            json={
                "type": "text",
                "text": speech_result,
                "location": "Phone Call",
                "user_id": caller,
                "metadata": {
                    "call_sid": call_sid,
                    "confidence": confidence
                }
            },
            timeout=10
        )
        
        incident_data = ml_response.json()
        incident = incident_data.get('incident', {})
        
        incident_type = incident.get('incident_type', 'UNKNOWN')
        severity = incident.get('severity_score', 50)
        location = incident.get('location', 'Unknown')
        
        print(f"✓ Classification: {incident_type}")
        print(f"✓ Severity: {severity}/100")
        print(f"✓ Location: {location}")
        
        # Update session
        if call_sid in call_sessions:
            call_sessions[call_sid]['incident'] = incident
        
    except Exception as e:
        print(f"✗ Classification error: {e}")
        incident_type = "EMERGENCY"
        severity = 75
        location = "Unknown"
    
    # Generate AI response
    try:
        print("💬 Generating AI response...")
        if not GEMINI_API_KEY:
            raise Exception("GEMINI_API_KEY is not configured")

        import google.generativeai as genai
        genai.configure(api_key=GEMINI_API_KEY)
        
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        prompt = f"""You are an emergency response operator. A caller said: "{speech_result}"

Incident type: {incident_type}
Severity: {severity}/100

Generate a calm, empathetic response (max 40 words) that:
1. Acknowledges the emergency
2. Assures help is coming
3. Provides immediate safety instruction
4. Use simple language (support Tamil/Tanglish if needed)

Response:"""

        ai_result = model.generate_content(prompt)
        ai_response = ai_result.text.strip()
        
        print(f"✓ AI Response: {ai_response}")
        
    except Exception as e:
        print(f"✗ AI error: {e}")
        ai_response = f"We have received your {incident_type} emergency. Help is on the way. Please stay safe and calm."
    
    # Speak response to caller
    response.say(
        ai_response,
        voice='alice',
        language='en-IN'
    )
    
    # Confirm incident created
    response.say(
        "Your emergency has been registered. Responders have been notified. Stay on the line if you need more help.",
        voice='alice',
        language='en-IN'
    )
    
    # Option to speak again
    gather = Gather(
        input='speech',
        action='/voice/process',
        method='POST',
        language='ta-IN en-IN',
        speech_timeout='auto',
        timeout=5
    )
    
    gather.say(
        "Press star to end call, or speak if you have more information.",
        voice='alice',
        language='en-IN'
    )
    
    response.append(gather)
    
    # End call
    response.say(
        "Thank you for calling. Help is on the way. Stay safe.",
        voice='alice',
        language='en-IN'
    )
    response.hangup()
    
    print(f"\n{'='*70}")
    print(f"✅ CALL PROCESSED SUCCESSFULLY")
    print(f"{'='*70}\n")
    
    return Response(str(response), mimetype='text/xml')


@app.route('/voice/status', methods=['POST'])
def call_status():
    """Handle call status callbacks"""
    call_sid = request.form.get('CallSid', 'Unknown')
    call_status = request.form.get('CallStatus', 'Unknown')
    
    print(f"📊 Call Status: {call_sid} - {call_status}")
    
    return Response('OK', mimetype='text/plain')


@app.route('/voice/test', methods=['GET'])
def test_endpoint():
    """Test endpoint to verify service is running"""
    return {
        "status": "running",
        "service": "Voice Call Handler",
        "endpoints": {
            "incoming": "/voice/incoming",
            "process": "/voice/process",
            "status": "/voice/status"
        },
        "active_calls": len(call_sessions)
    }


if __name__ == '__main__':
    print("="*70)
    print("    📞 VOICE CALL HANDLER - EMERGENCY SYSTEM")
    print("="*70)
    print()
    print("Service: Voice call processing with AI")
    print()
    print("Features:")
    print("  ✓ Speech recognition (Tamil + English)")
    print("  ✓ ML classification")
    print("  ✓ AI-powered responses")
    print("  ✓ Real-time incident creation")
    print("  ✓ Twilio integration")
    print()
    print("Endpoints:")
    print("  POST /voice/incoming  - Incoming call webhook")
    print("  POST /voice/process   - Speech processing")
    print("  POST /voice/status    - Call status updates")
    print("  GET  /voice/test      - Test endpoint")
    print()
    print("Running on: http://localhost:5007")
    print()
    print("Next Steps:")
    print("  1. Start ngrok: ngrok http 5007")
    print("  2. Copy ngrok URL")
    print("  3. Configure Twilio webhook:")
    print("     Voice URL: https://your-ngrok-url/voice/incoming")
    print()
    print("="*70)
    
    debug_mode = os.getenv("FLASK_DEBUG", "false").lower() in ("1", "true", "yes")
    app.run(host='0.0.0.0', port=5007, debug=debug_mode)
