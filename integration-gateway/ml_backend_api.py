"""
ML BACKEND API - Wrapper for emergency-ai
Exposes ML capabilities without modifying source code
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os

# Add emergency-ai to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'emergency-ai'))

import pickle
import re
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Load ML models
SCRIPT_DIR = os.path.join(os.path.dirname(__file__), '..', 'emergency-ai')
model_tanglish = pickle.load(open(os.path.join(SCRIPT_DIR, "model_tanglish.pkl"), "rb"))
vectorizer_tanglish = pickle.load(open(os.path.join(SCRIPT_DIR, "vectorizer_tanglish.pkl"), "rb"))
model_voice = pickle.load(open(os.path.join(SCRIPT_DIR, "model_voice.pkl"), "rb"))
vectorizer_voice = pickle.load(open(os.path.join(SCRIPT_DIR, "vectorizer_voice.pkl"), "rb"))

print("[OK] ML models loaded")

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def preprocess_text(text):
    """Clean and preprocess text"""
    text = str(text).lower()
    text = re.sub(r'[^a-zA-Z\u0B80-\u0BFF ]', '', text)
    text = ' '.join(text.split())
    return text

def detect_language(text):
    """Detect language"""
    tanglish_markers = [
        "la", "ku", "nga", "da", "pa", "tha", "nu",
        "iruku", "venum", "pannunga", "aachu", "enga",
        "romba", "konjam", "ippo", "odane", "aagidichu",
        "agidichu", "valikuthu", "thirudan"
    ]
    
    text_lower = text.lower()
    has_tanglish = any(marker in text_lower for marker in tanglish_markers)
    
    if has_tanglish:
        return "tanglish"
    
    if re.search(r'[\u0B80-\u0BFF]', text):
        return "tamil"
    
    return "english"

def extract_location(text):
    """Extract location from text"""
    text_lower = text.lower()
    
    locations = ['anna nagar', 't nagar', 'velachery', 'adyar', 'tambaram', 
                 'guindy', 'porur', 'mylapore', 'chrompet', 'egmore',
                 'chennai', 'madurai', 'coimbatore', 'trichy']
    
    for loc in locations:
        if loc in text_lower:
            return loc.title()
    
    return "Unknown"

def calculate_severity(incident_type, text):
    """Calculate severity score"""
    score = 0
    
    type_scores = {'fire': 70, 'medical': 60, 'police': 50, 'distress': 40}
    score += type_scores.get(incident_type.lower(), 30)
    
    critical_words = ['dead', 'dying', 'explosion', 'trapped', 'not breathing']
    high_words = ['fire', 'bleeding', 'unconscious', 'attack', 'romba']
    
    text_lower = text.lower()
    
    if any(w in text_lower for w in critical_words):
        score += 20
    elif any(w in text_lower for w in high_words):
        score += 10
    
    return min(score, 100)

def extract_affected_count(text):
    """Extract number of people affected"""
    import re
    numbers = re.findall(r'\d+', text)
    if numbers:
        return int(numbers[0])
    
    # Check for keywords
    if any(word in text.lower() for word in ['many', 'multiple', 'several']):
        return 5
    
    return 1

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/health', methods=['GET'])
def health():
    """Health check"""
    return jsonify({
        "status": "healthy",
        "models_loaded": True,
        "timestamp": datetime.now().isoformat()
    })

@app.route('/api/classify', methods=['POST'])
def classify_text():
    """
    Classify text emergency report
    Input: {"text": "fire agidichu", "language": "tanglish"}
    Output: {incident_type, confidence, severity, location, etc.}
    """
    try:
        data = request.get_json(silent=True) or {}
        text = data.get("text", "")
        language = data.get("language", detect_language(text))
        
        # Preprocess
        processed = preprocess_text(text)
        
        # Classify using appropriate model
        if language == "tanglish":
            vec = vectorizer_tanglish.transform([processed])
            pred = model_tanglish.predict(vec)[0]
            conf = model_tanglish.predict_proba(vec)[0].max()
        else:
            vec = vectorizer_voice.transform([processed])
            pred = model_voice.predict(vec)[0]
            conf = model_voice.predict_proba(vec)[0].max()
        
        # Extract additional info
        location = extract_location(text)
        severity = calculate_severity(pred, text)
        affected_count = extract_affected_count(text)
        
        return jsonify({
            "incident_type": pred.upper(),
            "confidence": float(conf),
            "severity": severity,
            "location": location,
            "affected_count": affected_count,
            "language": language,
            "original_text": text,
            "recommended_actions": get_recommended_actions(pred)
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/voice/classify', methods=['POST'])
def classify_voice():
    """
    Classify voice emergency report
    Input: audio file
    Output: {incident_type, confidence, severity, etc.}
    """
    try:
        # Placeholder - integrate with speech recognition
        # For now, return mock response
        return jsonify({
            "incident_type": "MEDICAL",
            "confidence": 0.85,
            "severity": 60,
            "location": "Unknown",
            "affected_count": 1,
            "language": "english",
            "transcription": "Emergency medical assistance needed",
            "recommended_actions": get_recommended_actions("medical")
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/vision/analyze', methods=['POST'])
def analyze_image():
    """
    Analyze image for incident detection using Gemini Vision
    Input: image file (base64 or multipart)
    Output: {incident_type, confidence, objects_detected, description, etc.}
    """
    try:
        import base64
        import requests as req
        
        # Get image data
        if 'image' in request.files:
            # Multipart file upload
            image_file = request.files['image']
            image_data = base64.b64encode(image_file.read()).decode('utf-8')
        elif request.json and 'image_base64' in request.json:
            # Base64 encoded image in JSON
            image_data = request.json['image_base64']
            # Remove data URL prefix if present
            if ',' in image_data:
                image_data = image_data.split(',')[1]
        else:
            return jsonify({"error": "No image provided"}), 400
        
        # Use Gemini Vision API for image analysis
        GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
        if not GEMINI_API_KEY:
            raise Exception("GEMINI_API_KEY is not configured")
        gemini_url = f"https://generativelanguage.googleapis.com/v1/models/gemini-2.0-flash-exp:generateContent?key={GEMINI_API_KEY}"
        
        # Enhanced prompt for emergency image analysis
        prompt = """You are an emergency response AI analyzing an image for potential emergencies.

ANALYZE THIS IMAGE FOR:
1. Emergency Type: Identify if this is a FIRE, MEDICAL, POLICE, ACCIDENT, FLOOD, or OTHER emergency
2. Severity: Rate from 0-100 (0=no emergency, 100=critical emergency)
3. Objects/Hazards: List all dangerous or emergency-related objects visible
4. People Count: Estimate number of people visible or affected
5. Location Type: Identify if indoor/outdoor, building type, etc.
6. Immediate Dangers: List immediate threats to life/property
7. Description: Provide a clear 2-3 sentence description of what you see

RESPOND IN THIS EXACT JSON FORMAT:
{
  "emergency_type": "FIRE|MEDICAL|POLICE|ACCIDENT|FLOOD|OTHER|NONE",
  "severity": 0-100,
  "confidence": 0.0-1.0,
  "objects_detected": ["list", "of", "objects"],
  "people_count": number,
  "location_type": "description",
  "immediate_dangers": ["list", "of", "dangers"],
  "description": "clear description of the scene",
  "requires_immediate_response": true/false
}

If NO emergency is detected, set emergency_type to "NONE" and severity to 0.
Be accurate and err on the side of caution for safety."""
        
        payload = {
            "contents": [{
                "parts": [
                    {"text": prompt},
                    {
                        "inline_data": {
                            "mime_type": "image/jpeg",
                            "data": image_data
                        }
                    }
                ]
            }],
            "generationConfig": {
                "temperature": 0.4,  # Lower temperature for more consistent analysis
                "topK": 32,
                "topP": 0.9,
                "maxOutputTokens": 500,
            }
        }
        
        response = req.post(gemini_url, json=payload, timeout=30)
        
        if response.ok:
            result = response.json()
            ai_text = result['candidates'][0]['content']['parts'][0]['text'].strip()
            
            # Parse JSON response from AI
            import json
            # Extract JSON from markdown code blocks if present
            if '```json' in ai_text:
                ai_text = ai_text.split('```json')[1].split('```')[0].strip()
            elif '```' in ai_text:
                ai_text = ai_text.split('```')[1].split('```')[0].strip()
            
            vision_result = json.loads(ai_text)
            
            # Map emergency type to our standard types
            incident_type = vision_result.get('emergency_type', 'UNKNOWN').upper()
            severity = vision_result.get('severity', 50)
            confidence = vision_result.get('confidence', 0.7)
            
            # Calculate affected count from people_count
            affected_count = vision_result.get('people_count', 0)
            
            return jsonify({
                "incident_type": incident_type,
                "confidence": float(confidence),
                "severity": int(severity),
                "objects_detected": vision_result.get('objects_detected', []),
                "affected_count": affected_count,
                "location_type": vision_result.get('location_type', 'Unknown'),
                "immediate_dangers": vision_result.get('immediate_dangers', []),
                "description": vision_result.get('description', ''),
                "requires_immediate_response": vision_result.get('requires_immediate_response', False),
                "recommended_actions": get_recommended_actions(incident_type.lower()),
                "analysis_method": "gemini_vision"
            })
        else:
            raise Exception(f"Gemini Vision API error: {response.status_code}")
    
    except Exception as e:
        print(f"Vision analysis error: {e}")
        # Fallback to basic response
        return jsonify({
            "incident_type": "UNKNOWN",
            "confidence": 0.3,
            "severity": 50,
            "objects_detected": [],
            "affected_count": 0,
            "description": "Image analysis unavailable",
            "error": str(e),
            "analysis_method": "fallback"
        }), 200  # Return 200 to not break the flow

@app.route('/api/deduplicate', methods=['POST'])
def deduplicate():
    """
    Check if incident is duplicate
    Input: incident data
    Output: {is_duplicate, existing_id, similarity}
    """
    try:
        data = request.get_json(silent=True) or {}
        
        # Placeholder - implement deduplication logic
        # Check location, time, type similarity
        
        return jsonify({
            "is_duplicate": False,
            "existing_id": None,
            "similarity": 0.0
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/predict/severity', methods=['POST'])
def predict_severity():
    """
    Predict incident severity and escalation
    Input: incident data
    Output: {severity_score, escalation_probability, recommendations}
    """
    try:
        data = request.get_json(silent=True) or {}
        incident_type = data.get("incident_type", "").lower()
        description = data.get("description", "")
        
        severity = calculate_severity(incident_type, description)
        
        return jsonify({
            "severity_score": severity,
            "escalation_probability": 0.3 if severity > 70 else 0.1,
            "recommendations": get_recommended_actions(incident_type)
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_recommended_actions(incident_type):
    """Get recommended actions for incident type"""
    actions = {
        "fire": [
            "Evacuate building immediately",
            "Call 101 Fire Station",
            "Do not use elevators",
            "Stay low to avoid smoke"
        ],
        "medical": [
            "Call 108 Ambulance",
            "Keep person still",
            "Check breathing and pulse",
            "Apply first aid if trained"
        ],
        "police": [
            "Call 100 Police",
            "Move to safe location",
            "Do not confront",
            "Note descriptions"
        ],
        "distress": [
            "Call emergency services",
            "Stay calm",
            "Provide location",
            "Wait for help"
        ]
    }
    
    return actions.get(incident_type.lower(), ["Call emergency services"])

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("="*70)
    print("    ML BACKEND API")
    print("="*70)
    print("Emergency AI ML capabilities exposed via REST API")
    print("Running on: http://localhost:5001")
    print("="*70)
    
    debug_mode = os.getenv("FLASK_DEBUG", "false").lower() in ("1", "true", "yes")
    app.run(host='0.0.0.0', port=5001, debug=debug_mode)
