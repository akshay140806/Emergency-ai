"""
VOICE AI CALL HANDLER
Real-time voice conversation with AI for emergency calls
User speaks → Speech-to-Text → ML Classification → AI Response → Text-to-Speech
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

GATEWAY_URL = "http://localhost:5000"
ML_BACKEND_URL = "http://localhost:5001"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# ============================================================================
# VOICE CALL CONVERSATION HANDLER
# ============================================================================

@app.route('/api/voice/call/start', methods=['POST'])
def start_voice_call():
    """
    Start a voice call session
    Returns: session_id and initial greeting
    """
    try:
        data = request.get_json(silent=True) or {}
        user_id = data.get('user_id', 'anonymous')
        phone = data.get('phone', '')
        
        session_id = f"call_{datetime.now().strftime('%Y%m%d%H%M%S')}_{user_id}"
        
        # Initial AI greeting
        greeting = {
            "english": "Hello, this is the Emergency Response AI. Please describe your emergency clearly.",
            "tamil": "வணக்கம், இது அவசர உதவி AI. உங்கள் அவசரத்தை தெளிவாக சொல்லுங்கள்.",
            "tanglish": "Hello, Emergency Response AI pesuren. Ungaloda emergency-a clear-a sollunga."
        }
        
        return jsonify({
            "status": "success",
            "session_id": session_id,
            "greeting": greeting,
            "message": "Voice call session started"
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/voice/call/process', methods=['POST'])
def process_voice_input():
    """
    Process voice input from user
    Flow: Audio → Transcription → ML Classification → AI Response → Audio
    """
    try:
        data = request.get_json(silent=True) or {}
        session_id = data.get('session_id')
        text = data.get('text', '')  # Transcribed text from speech
        user_id = data.get('user_id', 'anonymous')
        language = data.get('language', 'english')

        if not text.strip():
            return jsonify({"status": "error", "error": "text is required"}), 400
        
        print(f"\n{'='*70}")
        print(f"🎤 VOICE CALL - Session: {session_id}")
        print(f"{'='*70}")
        print(f"User: {user_id}")
        print(f"Input: {text}")
        print(f"Language: {language}")
        
        # Step 1: Classify with ML Backend
        print("\n🤖 Classifying with ML...")
        ml_response = requests.post(
            f"{ML_BACKEND_URL}/api/classify",
            json={"text": text, "language": language},
            timeout=10
        )
        
        if not ml_response.ok:
            raise Exception("ML classification failed")
        
        ml_data = ml_response.json()
        incident_type = ml_data.get('incident_type', 'UNKNOWN')
        confidence = ml_data.get('confidence', 0.5)
        severity = ml_data.get('severity', 50)
        location = ml_data.get('location', 'Unknown')
        
        print(f"✓ Classification: {incident_type} ({confidence*100:.0f}% confidence)")
        print(f"✓ Severity: {severity}/100")
        print(f"✓ Location: {location}")
        
        # Step 2: Create incident in gateway
        print("\n📝 Creating incident...")
        incident_response = requests.post(
            f"{GATEWAY_URL}/api/user/report",
            json={
                "type": "text",
                "text": text,
                "location": location,
                "user_id": user_id
            },
            timeout=10
        )

        if not incident_response.ok:
            raise Exception(f"Incident creation failed: {incident_response.status_code}")
        
        incident_data = incident_response.json()
        incident_id = incident_data.get('incident', {}).get('incident_id', 'N/A')
        print(f"✓ Incident created: {incident_id}")
        
        # Step 3: Generate AI Response
        print("\n💬 Generating AI response...")
        ai_response = generate_ai_response(text, incident_type, severity, language, incident_id)
        
        print(f"✓ AI Response: {ai_response[:100]}...")
        
        # Step 4: Return response for Text-to-Speech
        return jsonify({
            "status": "success",
            "session_id": session_id,
            "incident_id": incident_id,
            "classification": {
                "type": incident_type,
                "confidence": confidence,
                "severity": severity,
                "location": location
            },
            "ai_response": ai_response,
            "tracking_url": f"http://localhost:8000/track/{incident_id}",
            "next_action": "speak_response"
        })
    
    except Exception as e:
        print(f"✗ Error: {e}")
        
        # Fallback response
        fallback_responses = {
            "english": "I understand you have an emergency. Help is being dispatched. Please stay calm and stay on the line.",
            "tamil": "உங்கள் அவசரம் புரிந்தது. உதவி அனுப்பப்படுகிறது. அமைதியாக இருங்கள்.",
            "tanglish": "Emergency purinjuchu. Help anupuren. Calm-a irunga, line-la irunga."
        }
        
        return jsonify({
            "status": "error",
            "ai_response": fallback_responses.get(language, fallback_responses["english"]),
            "error": str(e)
        }), 500

@app.route('/api/voice/call/end', methods=['POST'])
def end_voice_call():
    """
    End voice call session
    """
    try:
        data = request.get_json(silent=True) or {}
        session_id = data.get('session_id')
        incident_id = data.get('incident_id')
        
        print(f"\n📞 Call ended - Session: {session_id}")
        
        return jsonify({
            "status": "success",
            "message": "Call ended successfully",
            "incident_id": incident_id,
            "tracking_url": f"http://localhost:8000/track/{incident_id}"
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ============================================================================
# AI RESPONSE GENERATION
# ============================================================================

def generate_ai_response(text, incident_type, severity, language, incident_id):
    """
    Generate contextual AI response
    Try Gemini first, fallback to templates
    """
    try:
        if not GEMINI_API_KEY:
            raise Exception("GEMINI_API_KEY is not configured")

        # Try Gemini API with gemini-2.5-flash (newer model)
        gemini_url = f"https://generativelanguage.googleapis.com/v1/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
        
        # Enhanced prompt for better responses
        prompt = f"""You are a professional emergency response AI operator speaking to a distressed caller in India.

SITUATION ANALYSIS:
- Caller's words: "{text}"
- Emergency type: {incident_type}
- Severity level: {severity}/100 ({"CRITICAL" if severity > 70 else "HIGH" if severity > 40 else "MODERATE"})
- Incident tracking ID: {incident_id[:8]}
- Response language: {language}

YOUR ROLE:
You must provide an immediate, calm, and professional response that:
1. Acknowledges the specific emergency with empathy
2. Confirms that help is being dispatched immediately
3. Provides 1-2 critical safety instructions specific to this emergency type
4. Mentions the incident ID for tracking
5. Reassures the caller that help is on the way

LANGUAGE REQUIREMENTS:
- If language is "english": Use clear, professional English
- If language is "tamil": Use native Tamil script (தமிழ்)
- If language is "tanglish": Use natural Tamil-English code-mixing (e.g., "Emergency purinjuchu, help anupuren")

TONE: Calm, empathetic, authoritative, reassuring
LENGTH: Maximum 50 words
URGENCY: Immediate and action-oriented

Generate your response now:"""
        
        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": 0.7,
                "topK": 40,
                "topP": 0.95,
                "maxOutputTokens": 150,
            }
        }
        
        response = requests.post(gemini_url, json=payload, timeout=10)
        
        if response.ok:
            result = response.json()
            ai_text = result['candidates'][0]['content']['parts'][0]['text'].strip()
            return ai_text
        else:
            raise Exception("Gemini API failed")
    
    except Exception as e:
        print(f"⚠️  Gemini unavailable: {e}")
        
        # Fallback to template responses
        templates = {
            "FIRE": {
                "english": f"I understand there's a fire emergency. Fire services have been notified and are on their way. Your incident ID is {incident_id[:8]}. Please evacuate immediately and stay low to avoid smoke. Help is coming!",
                "tamil": f"தீ அவசரம் புரிந்தது. தீயணைப்பு படை அறிவிக்கப்பட்டது. உங்கள் ID: {incident_id[:8]}. உடனே வெளியேறுங்கள், புகையை தவிர்க்க தாழ்வாக இருங்கள். உதவி வருகிறது!",
                "tanglish": f"Fire emergency purinjuchu. Fire service-ku inform panniten. Ungaloda ID: {incident_id[:8]}. Odane evacuate pannunga, smoke avoid panna low-a irunga. Help varuthuren!"
            },
            "MEDICAL": {
                "english": f"Medical emergency received. Ambulance is being dispatched immediately. Your incident ID is {incident_id[:8]}. Keep the person still and comfortable. Help is on the way. Stay calm!",
                "tamil": f"மருத்துவ அவசரம் பதிவு செய்யப்பட்டது. ஆம்புலன்ஸ் அனுப்பப்படுகிறது. உங்கள் ID: {incident_id[:8]}. நோயாளியை அசையாமல் வைத்திருங்கள். உதவி வருகிறது. அமைதியாக இருங்கள்!",
                "tanglish": f"Medical emergency register aachu. Ambulance anupuren. Ungaloda ID: {incident_id[:8]}. Patient-a still-a comfortable-a vachukonga. Help varuthuren. Calm-a irunga!"
            },
            "POLICE": {
                "english": f"Police emergency registered. Officers are being dispatched to your location. Your incident ID is {incident_id[:8]}. Move to a safe place if possible. Help is on the way!",
                "tamil": f"காவல்துறை அவசரம் பதிவு செய்யப்பட்டது. அதிகாரிகள் அனுப்பப்படுகிறார்கள். உங்கள் ID: {incident_id[:8]}. முடிந்தால் பாதுகாப்பான இடத்திற்கு செல்லுங்கள். உதவி வருகிறது!",
                "tanglish": f"Police emergency register aachu. Officers ungaluku varanga. Ungaloda ID: {incident_id[:8]}. Mudinja safe place-ku ponga. Help varuthuren!"
            },
            "DISTRESS": {
                "english": f"Emergency received. Help is being sent to your location. Your incident ID is {incident_id[:8]}. Stay where you are if safe. Emergency services have been notified. Stay calm!",
                "tamil": f"அவசரம் பதிவு செய்யப்பட்டது. உதவி அனுப்பப்படுகிறது. உங்கள் ID: {incident_id[:8]}. பாதுகாப்பாக இருந்தால் அங்கேயே இருங்கள். அவசர சேவைகள் அறிவிக்கப்பட்டன. அமைதியாக இருங்கள்!",
                "tanglish": f"Emergency register aachu. Help ungaluku anupuren. Ungaloda ID: {incident_id[:8]}. Safe-a irundha anga irukonga. Emergency services ku solli irukken. Calm-a irunga!"
            }
        }
        
        selected_template = templates.get(incident_type, templates["DISTRESS"])
        return selected_template.get(language, selected_template["english"])

# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        "status": "healthy",
        "service": "voice_ai_call_handler",
        "features": [
            "Real-time voice conversation",
            "Speech-to-text processing",
            "ML classification",
            "AI response generation",
            "Text-to-speech output",
            "Multi-language support"
        ]
    })

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("="*70)
    print("    VOICE AI CALL HANDLER")
    print("="*70)
    print("Real-time voice conversation with AI for emergency calls")
    print()
    print("Features:")
    print("  ✓ Speech-to-Text processing")
    print("  ✓ Real-time ML classification")
    print("  ✓ AI response generation")
    print("  ✓ Text-to-Speech output")
    print("  ✓ Multi-language support (Tamil/English/Tanglish)")
    print()
    print("Running on: http://localhost:5008")
    print("="*70)
    
    debug_mode = os.getenv("FLASK_DEBUG", "false").lower() in ("1", "true", "yes")
    app.run(host='0.0.0.0', port=5008, debug=debug_mode)
