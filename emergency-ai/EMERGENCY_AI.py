"""
EMERGENCY AI - ALL-IN-ONE VOICE SYSTEM WITH ADVANCED AI
Complete emergency response system with GPT/Gemini integration
Handles: Voice calls, ML classification, Language detection, AI responses
"""

import pickle
import os
import re
import speech_recognition as sr
import pyttsx3
from datetime import datetime
from deep_translator import GoogleTranslator
from langdetect import detect, DetectorFactory
import random

# Set seed for consistent language detection
DetectorFactory.seed = 0

# ============================================================================
# ADVANCED AI INTEGRATION
# ============================================================================

# Try to import AI APIs
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except:
    OPENAI_AVAILABLE = False

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except:
    GEMINI_AVAILABLE = False

# Get API keys from environment
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')

# Initialize AI clients
openai_client = None
gemini_model = None
ai_provider = 'local'  # Default to local ML

if OPENAI_AVAILABLE and OPENAI_API_KEY:
    try:
        openai_client = OpenAI(api_key=OPENAI_API_KEY)
        ai_provider = 'gpt'
        print("[OK] OpenAI GPT-3.5 initialized")
    except:
        pass

if GEMINI_AVAILABLE and GEMINI_API_KEY:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        models = genai.list_models()
        available_models = [m.name for m in models if 'generateContent' in m.supported_generation_methods]
        if available_models:
            model_name = available_models[0].replace('models/', '')
            gemini_model = genai.GenerativeModel(model_name)
            ai_provider = 'gemini'
            print(f"[OK] Google Gemini initialized ({model_name})")
    except:
        pass

if ai_provider == 'local':
    print("[OK] Using Local ML (no AI API keys found)")
else:
    print(f"[OK] AI Provider: {ai_provider.upper()}")

# ============================================================================
# CONFIGURATION
# ============================================================================

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_FILE = os.path.join(SCRIPT_DIR, "model_voice.pkl")
VECTORIZER_FILE = os.path.join(SCRIPT_DIR, "vectorizer_voice.pkl")
LOG_FILE = os.path.join(SCRIPT_DIR, "emergency_calls.csv")

# ============================================================================
# LOAD ML MODEL
# ============================================================================

try:
    # Try Tanglish-optimized model first
    model_tanglish = pickle.load(open(os.path.join(SCRIPT_DIR, "model_tanglish.pkl"), "rb"))
    vectorizer_tanglish = pickle.load(open(os.path.join(SCRIPT_DIR, "vectorizer_tanglish.pkl"), "rb"))
    
    # Load voice model as fallback
    model_voice = pickle.load(open(MODEL_FILE, "rb"))
    vectorizer_voice = pickle.load(open(VECTORIZER_FILE, "rb"))
    
    print("[OK] Tanglish + Voice models loaded")
    TANGLISH_MODEL_AVAILABLE = True
except:
    try:
        model_voice = pickle.load(open(MODEL_FILE, "rb"))
        vectorizer_voice = pickle.load(open(VECTORIZER_FILE, "rb"))
        print("[OK] Voice model loaded")
        TANGLISH_MODEL_AVAILABLE = False
    except:
        print("[ERROR] ML models not found. Run training first.")
        exit(1)

# ============================================================================
# VOICE SETUP
# ============================================================================

recognizer = sr.Recognizer()

# FAST RESPONSE + BLUETOOTH OPTIMIZATION
recognizer.energy_threshold = 150  # Low for Bluetooth compression
recognizer.dynamic_energy_threshold = True
recognizer.dynamic_energy_adjustment_damping = 0.15  # Balanced for speed
recognizer.dynamic_energy_ratio = 1.5  # Faster detection
recognizer.pause_threshold = 0.8  # SHORT pause for fast response
recognizer.phrase_threshold = 0.3  # Quick phrase detection
recognizer.non_speaking_duration = 0.5  # Fast speech detection

print("[OK] Microphone optimized for FAST RESPONSE + Bluetooth")

# Use Google TTS for multi-language support
try:
    from gtts import gTTS
    import pygame
    import tempfile
    
    # Initialize pygame mixer for audio playback
    pygame.mixer.init()
    
    TTS_METHOD = "gtts"
    TTS_AVAILABLE = True
    print("[OK] Text-to-speech: Google TTS (supports all languages)")
except Exception as e:
    print(f"[ERROR] Google TTS not available: {e}")
    TTS_AVAILABLE = False

# ============================================================================
# LANGUAGE DETECTION
# ============================================================================

def detect_language(text):
    """Detect language with Tanglish support"""
    if not text or len(text.strip()) < 2:
        return "english"
    
    text_clean = text.strip().lower()
    
    # Tanglish markers
    tanglish_markers = [
        "la", "ku", "nga", "da", "pa", "tha", "nu",
        "iruku", "venum", "pannunga", "aachu", "enga",
        "romba", "konjam", "ippo", "odane", "aagidichu",
        "agidichu", "aayiduchu", "ponga", "vanga", "sollunga"
    ]
    
    has_english = any(c.isalpha() and ord(c) < 128 for c in text_clean)
    has_tanglish = any(marker in text_clean for marker in tanglish_markers)
    
    if has_english and has_tanglish:
        return "tanglish"
    
    # Tamil script
    if re.search(r'[\u0B80-\u0BFF]', text):
        return "tamil"
    
    # Other languages
    try:
        detected = detect(text_clean)
        lang_map = {'en': 'english', 'ta': 'tamil', 'hi': 'hindi'}
        return lang_map.get(detected, 'english')
    except:
        return "english"

# ============================================================================
# TRANSLATION (with caching for speed)
# ============================================================================

_translation_cache = {}

def translate_to_english(text):
    """Translate any language to English - CACHED"""
    if text in _translation_cache:
        return _translation_cache[text]
    
    try:
        result = GoogleTranslator(source='auto', target='en').translate(text)
        _translation_cache[text] = result
        return result
    except:
        return text

def translate_from_english(text, target_lang):
    """Translate English to target language - CACHED"""
    if target_lang == "english":
        return text
    
    if target_lang == "tanglish":
        return to_tanglish(text)
    
    cache_key = f"{text}_{target_lang}"
    if cache_key in _translation_cache:
        return _translation_cache[cache_key]
    
    lang_codes = {'tamil': 'ta', 'hindi': 'hi'}
    target_code = lang_codes.get(target_lang, 'en')
    
    try:
        result = GoogleTranslator(source='en', target=target_code).translate(text)
        _translation_cache[cache_key] = result
        return result
    except:
        return text

def to_tanglish(english_text):
    """Convert English to Tanglish with phonetic spelling for TTS"""
    text = english_text.lower()
    
    replacements = {
        "what is your emergency": random.choice(["enna emergency", "enna aachu"]),
        "what is your location": random.choice(["enga irukinga", "location sollunga", "address enna"]),
        "where are you": random.choice(["enga irukinga", "location sollunga"]),
        "stay calm": random.choice(["bayapadathinga", "tension padathinga"]),
        "help is on the way": random.choice(["help varanga", "odane help varum"]),
        "understood": random.choice(["purinjuthu", "seri", "okay"]),
        "immediately": random.choice(["odane", "ippo"]),
        "dispatching": random.choice(["anuprom", "send panrom"]),
        "please provide your address": "address sollunga",
        "is the person conscious": "person conscious ah irukanga",
        "are they breathing": "breathing iruka",
        "is anyone trapped": "yaaravathu trapped ah irukanga",
        "how big is the fire": "fire evlo perusa iruku",
        "are you in immediate danger": "neenga danger la irukinga",
    }
    
    result = text
    for eng, tamil in replacements.items():
        if eng in result:
            result = result.replace(eng, tamil)
    
    return result

# ============================================================================
# VOICE PREPROCESSING
# ============================================================================

def preprocess_voice_text(text):
    """Clean voice transcription"""
    text = str(text).lower()
    
    # Remove background noise markers
    text = re.sub(r'\[.*?\]', '', text)
    
    # Remove fillers
    fillers = ['um', 'uh', 'like', 'you know', 'i mean']
    for filler in fillers:
        text = text.replace(f' {filler} ', ' ')
    
    # Normalize repeated words
    words = text.split()
    cleaned = []
    prev = None
    count = 0
    
    for word in words:
        if word == prev:
            count += 1
            if count <= 2:
                cleaned.append(word)
        else:
            cleaned.append(word)
            count = 0
        prev = word
    
    text = ' '.join(cleaned)
    text = re.sub(r'[^a-zA-Z\u0B80-\u0BFF ]', '', text)
    text = ' '.join(text.split())
    
    return text

# ============================================================================
# ML CLASSIFICATION
# ============================================================================

def classify_emergency(text):
    """Classify emergency type with Tanglish priority"""
    processed = preprocess_voice_text(text)
    
    # Detect if Tanglish
    lang = detect_language(text)
    
    # Use Tanglish model if available and text is Tanglish
    if TANGLISH_MODEL_AVAILABLE and lang == "tanglish":
        vec = vectorizer_tanglish.transform([processed])
        pred = model_tanglish.predict(vec)[0]
        conf = model_tanglish.predict_proba(vec)[0].max()
        print(f"[Using Tanglish model]")
        return pred, conf
    
    # Otherwise use voice model
    vec = vectorizer_voice.transform([processed])
    pred = model_voice.predict(vec)[0]
    conf = model_voice.predict_proba(vec)[0].max()
    return pred, conf

# ============================================================================
# LOCATION EXTRACTION
# ============================================================================

def extract_location(text):
    """Extract location from text"""
    text_lower = text.lower()
    
    locations = ['anna nagar', 't nagar', 'velachery', 'adyar', 'tambaram', 
                 'guindy', 'porur', 'mylapore', 'chrompet']
    
    for loc in locations:
        if loc in text_lower:
            return loc.title()
    
    return "Unknown"

# ============================================================================
# SEVERITY SCORING
# ============================================================================

def calculate_severity(incident_type, text):
    """Calculate severity score (0-100)"""
    score = 0
    
    # Base score
    type_scores = {'fire': 70, 'medical': 60, 'police': 50, 'distress': 40}
    score += type_scores.get(incident_type, 30)
    
    # Keyword boost
    critical_words = ['dead', 'dying', 'explosion', 'trapped', 'not breathing']
    high_words = ['fire', 'bleeding', 'unconscious', 'attack']
    
    text_lower = text.lower()
    
    if any(w in text_lower for w in critical_words):
        score += 20
    elif any(w in text_lower for w in high_words):
        score += 10
    
    # Panic indicators
    score += text.count('!') * 2
    
    return min(score, 100)

# ============================================================================
# VOICE INTERACTION
# ============================================================================

def speak(text):
    """Text-to-speech using Google TTS - FAST VERSION"""
    print(f"\n{'='*70}")
    print(f"OPERATOR: {text}")
    print(f"{'='*70}\n")
    
    if not TTS_AVAILABLE:
        return
    
    try:
        # Detect language for TTS
        lang_code = 'en'
        
        # Check if text contains Tanglish/Tamil words
        tanglish_words = ['agidichu', 'iruku', 'venum', 'pannunga', 'romba', 
                          'enga', 'enna', 'bayama', 'odane', 'sollunga']
        
        if any(word in text.lower() for word in tanglish_words):
            lang_code = 'ta'
        
        # Generate and play speech FAST
        tts = gTTS(text=text, lang=lang_code, slow=False)
        
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
        tts.save(temp_file.name)
        temp_file.close()
        
        # Play audio
        pygame.mixer.music.load(temp_file.name)
        pygame.mixer.music.play()
        
        # Wait for audio to finish
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)  # Check every 100ms
        
        # Clean up
        pygame.mixer.music.unload()
        os.unlink(temp_file.name)
        
    except Exception as e:
        print(f"[TTS Error: {e}]")

def amplify_audio(audio_data, gain=3.0):
    """Amplify quiet audio for better recognition - OPTIMIZED FOR BLUETOOTH"""
    try:
        import audioop
        # Higher gain for Bluetooth compression (3.0 = triple volume)
        amplified = audioop.mul(audio_data.get_raw_data(), audio_data.sample_width, gain)
        
        # Optional: Normalize audio to reduce clipping
        try:
            # Get max amplitude
            max_amp = audioop.max(amplified, audio_data.sample_width)
            if max_amp > 0:
                # Calculate normalization factor
                max_possible = (2 ** (audio_data.sample_width * 8 - 1)) - 1
                if max_amp > max_possible * 0.9:  # If close to clipping
                    norm_factor = (max_possible * 0.9) / max_amp
                    amplified = audioop.mul(amplified, audio_data.sample_width, norm_factor)
        except:
            pass
        
        return sr.AudioData(amplified, audio_data.sample_rate, audio_data.sample_width)
    except Exception as e:
        print(f"[Audio amplification failed: {e}]")
        return audio_data

def listen():
    """Speech-to-text with FAST response - BLUETOOTH OPTIMIZED"""
    attempts = 0
    max_attempts = 2  # Reduced from 3 for speed
    
    while attempts < max_attempts:
        try:
            with sr.Microphone() as source:
                if attempts == 0:
                    print("\n[Listening...]")
                else:
                    print(f"\n[Retry {attempts + 1}...]")
                
                # FAST ambient noise adjustment
                recognizer.adjust_for_ambient_noise(source, duration=0.5)  # Reduced from 2.0s
                
                # Listen with SHORTER timeout for fast response
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)  # Reduced from 12s/15s
                
                # AMPLIFY AUDIO for Bluetooth
                audio = amplify_audio(audio, gain=3.0)
                
                print("[Processing...]")
                
                # FAST Google recognition - single attempt
                try:
                    # Use en-IN for Tanglish (no fallback for speed)
                    text = recognizer.recognize_google(audio, language='en-IN')
                    
                    # Apply Tanglish correction
                    text = correct_tanglish_transcription(text)
                    
                    print(f"Caller: {text}")
                    return text
                    
                except sr.UnknownValueError:
                    print("[Could not understand]")
                except sr.RequestError as e:
                    print(f"[API error: {e}]")
                
                attempts += 1
                
                if attempts < max_attempts:
                    speak("Please repeat.")
                
        except sr.WaitTimeoutError:
            attempts += 1
            if attempts < max_attempts:
                speak("Please speak now.")
        except Exception as e:
            print(f"[Error: {e}]")
            attempts += 1
    
    # Quick fallback
    speak("Type your message.")
    return input("Caller: ")

def correct_tanglish_transcription(text):
    """Correct common Tanglish transcription errors - FAST VERSION"""
    text_lower = text.lower()
    
    # Quick check - if no potential Tanglish markers, return immediately
    if not any(word in text_lower for word in ['are', 'you', 'when', 'room', 'ear', 'pan', 'valley', 'aggie']):
        return text_lower
    
    # Priority corrections (most common first for speed)
    priority_corrections = [
        ("fire are you the chew", "fire agidichu"),
        ("bike accident are you", "bike accident agidichu"),
        ("ambulance when um", "ambulance venum"),
        ("ambulance we know", "ambulance venum"),
        ("stomach valley", "stomach valikuthu"),
        ("bleeding room bar", "bleeding romba"),
        ("are you the chew", "agidichu"),
        ("are you do", "agidichu"),
        ("when um", "venum"),
        ("we know", "venum"),
        ("i you do", "iruku"),
        ("ear you", "iruku"),
        ("room bar", "romba"),
        ("pan unga", "pannunga"),
    ]
    
    # Apply priority corrections first (most common patterns)
    for wrong, correct in priority_corrections:
        if wrong in text_lower:
            text_lower = text_lower.replace(wrong, correct)
            print(f"[Corrected: {wrong} → {correct}]")
            return text_lower
    
    # Additional corrections (less common)
    additional_corrections = {
        "aggie": "agidichu",
        "i did you": "agidichu",
        "we num": "venum",
        "banana": "pannunga",
        "rumba": "romba",
        "and a nagar": "anna nagar",
        "tea nagar": "t nagar",
        "valley": "valikuthu",
        "true done": "thirudan",
        "oh done": "odane",
    }
    
    original = text_lower
    for wrong, correct in additional_corrections.items():
        if wrong in text_lower:
            text_lower = text_lower.replace(wrong, correct)
    
    if text_lower != original:
        print(f"[Corrected Tanglish]")
    
    return text_lower

# ============================================================================
# LOGGING
# ============================================================================

def log_call(data):
    """Log emergency call"""
    import pandas as pd
    
    data['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    df = pd.DataFrame([data])
    
    if not os.path.exists(LOG_FILE):
        df.to_csv(LOG_FILE, index=False)
    else:
        df.to_csv(LOG_FILE, mode='a', header=False, index=False)

# ============================================================================
# AI RESPONSE GENERATION
# ============================================================================

def generate_ai_response(user_input, context):
    """Generate intelligent response using AI or fallback to local"""
    
    # Build context prompt with Tanglish support
    lang = context.get('language', 'English')
    
    system_prompt = f"""You are an emergency services operator in Chennai, India.

Current situation:
- Emergency type: {context.get('category', 'Unknown')}
- Location: {context.get('location', 'Unknown')}
- Language: {lang}

Guidelines:
1. Be calm, clear, and professional
2. Ask ONE specific question at a time
3. Prioritize getting location if unknown
4. Provide reassurance
5. Keep responses SHORT (1-2 sentences)
6. If language is Tanglish, respond in Tanglish using words like:
   - "enga irukinga?" (where are you?)
   - "purinjuthu" (understood)
   - "odane" (immediately)
   - "help varanga" (help is coming)
   - "bayapadathinga" (don't panic)
7. Never ask for information already provided

Respond to the caller's message."""

    # Try GPT first
    if ai_provider == 'gpt' and openai_client:
        try:
            response = openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_input}
                ],
                max_tokens=80,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"[GPT Error: {e}]")
    
    # Try Gemini
    if ai_provider == 'gemini' and gemini_model:
        try:
            if lang == 'tanglish':
                prompt = f"""{system_prompt}

Caller says: "{user_input}"

Respond in Tanglish (mix of Tamil and English). Use words like:
- enga irukinga (where are you)
- purinjuthu (understood)
- odane (immediately)
- help varanga (help is coming)
- bayapadathinga (don't panic)
- location sollunga (tell location)

Keep it SHORT (1-2 sentences)."""
            else:
                prompt = f"""{system_prompt}

Caller says: "{user_input}"

Respond in 1-2 SHORT sentences."""
            
            response = gemini_model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"[Gemini Error: {e}]")
    
    # Fallback to local logic
    return None

# ============================================================================
# EMERGENCY OPERATOR
# ============================================================================

class EmergencyOperator:
    def __init__(self):
        self.conversation = []
        self.category = None
        self.location = None
        self.severity = 0
        self.user_language = None
        self.call_ended = False
    
    def ask_question(self):
        """Generate contextual question using AI or local logic"""
        
        # Try AI first
        context = {
            'category': self.category,
            'location': self.location,
            'language': self.user_language
        }
        
        if not self.category:
            question = "What is your emergency? Please describe the situation."
        elif not self.location or self.location == "Unknown":
            question = "What is your location? Please provide your address."
        elif self.category == "medical":
            question = "Is the person conscious? Are they breathing?"
        elif self.category == "fire":
            question = "Is anyone trapped inside? How big is the fire?"
        elif self.category == "police":
            question = "Are you in immediate danger right now?"
        else:
            question = "Stay calm. Help is on the way."
        
        return question
    
    def process_input(self, user_input):
        """Process caller input with AI enhancement"""
        if not user_input:
            return None
        
        # Detect language
        lang = detect_language(user_input)
        
        if not self.user_language:
            self.user_language = lang
            print(f"[Language: {lang.upper()}]")
        
        # Translate to English for processing
        if lang != "english":
            text_for_ai = translate_to_english(user_input)
        else:
            text_for_ai = user_input
        
        self.conversation.append(text_for_ai)
        
        # First message - classify
        if not self.category:
            self.category, confidence = classify_emergency(text_for_ai)
            self.severity = calculate_severity(self.category, text_for_ai)
            print(f"[Category: {self.category.upper()} ({confidence:.0%})]")
            print(f"[Severity: {self.severity}/100]")
        
        # Extract location
        if not self.location or self.location == "Unknown":
            self.location = extract_location(text_for_ai)
        
        # Check if ready to dispatch
        if self.location != "Unknown" and len(self.conversation) >= 2:
            response = self.generate_dispatch_message()
            self.call_ended = True
            
            # Log call
            log_call({
                'input': user_input,
                'category': self.category,
                'severity': self.severity,
                'location': self.location,
                'language': self.user_language
            })
            
            return translate_from_english(response, self.user_language)
        
        # Try AI response first
        context = {
            'category': self.category,
            'location': self.location,
            'language': self.user_language
        }
        
        ai_response = generate_ai_response(text_for_ai, context)
        
        if ai_response:
            # Use AI response
            question = ai_response
            print(f"[AI Response: {ai_provider.upper()}]")
        else:
            # Fallback to local logic
            question = self.ask_question()
            print(f"[Local Response]")
        
        return translate_from_english(question, self.user_language)
    
    def generate_dispatch_message(self):
        """Generate final dispatch message"""
        service_map = {
            'medical': '108 Ambulance',
            'fire': '101 Fire Station',
            'police': '100 Police',
            'distress': 'Emergency Services'
        }
        
        service = service_map.get(self.category, 'Emergency Services')
        
        response = (
            f"Understood. {self.category.upper()} emergency at {self.location}. "
            f"Severity: {self.severity}/100. "
            f"Dispatching {service} immediately. "
        )
        
        if self.category == "medical":
            response += "Keep the person still. Do not move them. "
        elif self.category == "fire":
            response += "Evacuate immediately. Do not use elevators. "
        elif self.category == "police":
            response += "Lock yourself in a safe room. "
        
        response += "Don't panic. Help is on the way. Stay safe."
        
        return response

# ============================================================================
# MAIN SYSTEM
# ============================================================================

def main():
    print("="*70)
    print("    EMERGENCY AI - VOICE RESPONSE SYSTEM")
    print("="*70)
    print("Voice-optimized ML | Multi-language | Real-time")
    if ai_provider != 'local':
        print(f"Enhanced with: {ai_provider.upper()} AI")
    print("Say 'exit' or 'quit' to end call")
    print("="*70)
    
    speak("Emergency services. How can I help you?")
    
    operator = EmergencyOperator()
    
    while True:
        user_input = listen()
        
        if user_input and user_input.lower() in ["exit", "quit", "bye"]:
            speak("Call ended. Stay safe.")
            print("\n[Call ended]")
            break
        
        response = operator.process_input(user_input)
        
        if response:
            speak(response)
            
            if operator.call_ended:
                print("\n[Emergency dispatched - Call ending]")
                break
    
    print("\nThank you for using Emergency AI")
    print(f"Calls logged to: {LOG_FILE}")

if __name__ == "__main__":
    main()
