import pickle
import os
import speech_recognition as sr
import pyttsx3
from translator import to_english, from_english
from robust_language_detector import detect_language_robust, get_language_confidence
from tanglish_generator import to_tanglish
from utils import preprocess, urgency_score, urgency_level, fake_call, extract_location, route_service, log_data

script_dir = os.path.dirname(os.path.abspath(__file__))

# Load voice-optimized ML model
try:
    model = pickle.load(open(os.path.join(script_dir, "model_voice.pkl"), "rb"))
    vectorizer = pickle.load(open(os.path.join(script_dir, "vectorizer_voice.pkl"), "rb"))
    print("[Using voice-optimized ML model]")
except:
    model = pickle.load(open(os.path.join(script_dir, "model.pkl"), "rb"))
    vectorizer = pickle.load(open(os.path.join(script_dir, "vectorizer.pkl"), "rb"))
    print("[Using standard ML model]")

recognizer = sr.Recognizer()
tts_engine = pyttsx3.init()

# Optimize for noisy environments
recognizer.energy_threshold = 4000  # Higher threshold for noise
recognizer.dynamic_energy_threshold = True
recognizer.pause_threshold = 0.8  # Shorter pause detection

tts_engine.setProperty('rate', 140)
tts_engine.setProperty('volume', 1.0)

def speak(text):
    """Convert text to speech"""
    print(f"Operator: {text}")
    tts_engine.say(text)
    tts_engine.runAndWait()

def listen_robust():
    """Noise-robust speech recognition with multiple attempts"""
    
    attempts = 0
    max_attempts = 3
    
    while attempts < max_attempts:
        try:
            with sr.Microphone() as source:
                if attempts == 0:
                    print("\n[Listening... Speak clearly]")
                else:
                    print(f"\n[Attempt {attempts + 1}/{max_attempts}... Speak louder]")
                
                # Adjust for ambient noise (longer for first attempt)
                recognizer.adjust_for_ambient_noise(source, duration=1.0 if attempts == 0 else 0.5)
                
                # Listen with timeout
                audio = recognizer.listen(source, timeout=8, phrase_time_limit=10)
                print("[Processing speech...]")
                
                # Try multiple recognition methods
                recognized_text = None
                
                # Method 1: Google (best accuracy)
                try:
                    recognized_text = recognizer.recognize_google(audio, language='en-IN')
                    print(f"Caller: {recognized_text}")
                    return recognized_text
                except sr.RequestError:
                    print("[Google API unavailable, trying offline...]")
                except sr.UnknownValueError:
                    pass
                
                # Method 2: Google with Tamil
                try:
                    recognized_text = recognizer.recognize_google(audio, language='ta-IN')
                    print(f"Caller: {recognized_text}")
                    return recognized_text
                except:
                    pass
                
                # If all methods fail, increment attempt
                attempts += 1
                
                if attempts < max_attempts:
                    speak("I couldn't hear clearly. Please speak louder and closer to the microphone.")
                
        except sr.WaitTimeoutError:
            attempts += 1
            if attempts < max_attempts:
                speak("I didn't hear anything. Please speak now.")
        except Exception as e:
            print(f"[Error: {e}]")
            attempts += 1
    
    # After max attempts, ask to type
    speak("I'm having trouble with audio. Please type your message.")
    return input("Caller (type): ")

def classify(text):
    vec = vectorizer.transform([preprocess(text)])
    probs = model.predict_proba(vec)[0]
    pred = model.classes_[probs.argmax()]
    confidence = max(probs)
    return pred, confidence

class NoiseRobustOperator:
    def __init__(self):
        self.conversation_history = []
        self.category = None
        self.location = None
        self.urgency = None
        self.user_language = None
        self.language_confidence = 0.0
        self.conversation_ended = False
        
    def ask_question(self, context):
        if not self.category:
            return "What is your emergency? Please describe the situation."
        
        if not self.location or self.location == "unknown":
            return "What is your location? Please provide your address or nearest landmark."
        
        if self.category == "medical":
            return "Is the person conscious? Are they breathing?"
        elif self.category == "fire":
            return "Is anyone trapped inside? How big is the fire?"
        elif self.category == "police":
            return "Are you in immediate danger? Can you describe the suspect?"
        else:
            return "Stay calm. Help is on the way. Can you provide more details?"
    
    def translate_response(self, english_text, lang):
        if lang == "tanglish":
            return to_tanglish(english_text)
        elif lang == "english":
            return english_text
        else:
            return from_english(english_text, lang)
    
    def process_input(self, user_input):
        if not user_input:
            return None
        
        # Robust language detection with confidence
        lang, conf = get_language_confidence(user_input)
        
        print(f"[Detected: {lang} ({conf:.0%} confidence)]")
        
        if not self.user_language:
            self.user_language = lang
            self.language_confidence = conf
        
        # Translate to English for processing
        if lang in ["tanglish", "tamil"] or lang != "english":
            text_for_ai = to_english(user_input)
        else:
            text_for_ai = user_input
        
        self.conversation_history.append(text_for_ai)
        
        # First message - classify
        if not self.category:
            category, ml_confidence = classify(text_for_ai)
            
            print(f"[Category: {category} ({ml_confidence:.0%} confidence)]")
            
            if fake_call(text_for_ai, ml_confidence):
                msg = "This line is for emergencies only. Please do not misuse emergency services."
                return self.translate_response(msg, self.user_language)
            
            self.category = category
            score = urgency_score(text_for_ai)
            self.urgency = urgency_level(score)
        
        # Extract location
        if not self.location or self.location == "unknown":
            self.location = extract_location(text_for_ai)
        
        # Check if ready to dispatch
        if self.location != "unknown" and len(self.conversation_history) >= 2:
            service = route_service(self.category, self.urgency)
            
            response = (
                f"Understood. {self.category.upper()} emergency at {self.location}. "
                f"Urgency level: {self.urgency}. "
                f"Dispatching {service} immediately. "
            )
            
            if self.category == "medical":
                response += "Keep the person still. Do not move them unless there is immediate danger. "
            elif self.category == "fire":
                response += "Evacuate immediately. Do not use elevators. Cover your mouth with cloth. "
            elif self.category == "police":
                response += "Lock yourself in a safe room if possible. Do not confront the suspect. "
            else:
                response += "Stay calm. "
            
            response += "Don't panic. Help is on the way. We will send assistance immediately. Stay safe."
            
            log_data({
                "input": user_input,
                "category": self.category,
                "urgency": self.urgency,
                "location": self.location,
                "language": self.user_language,
                "lang_confidence": self.language_confidence
            })
            
            self.conversation_ended = True
            return self.translate_response(response, self.user_language)
        
        question = self.ask_question(" ".join(self.conversation_history[-3:]))
        return self.translate_response(question, self.user_language)


print("="*70)
print("    NOISE-ROBUST EMERGENCY RESPONSE SYSTEM")
print("="*70)
print("✅ Optimized for noisy environments")
print("✅ Multi-language detection with confidence scoring")
print("✅ Multiple speech recognition attempts")
print("✅ Automatic fallback to typing")
print("="*70)

speak("Emergency services. How can I help you?")

operator = NoiseRobustOperator()

while True:
    user_input = listen_robust()
    
    if user_input and user_input.lower() in ["exit", "quit", "bye", "goodbye"]:
        speak("Call ended. Stay safe.")
        print("\n[Call ended]")
        break
    
    response = operator.process_input(user_input)
    
    if response:
        speak(response)
        
        if operator.conversation_ended:
            print("\n[Emergency dispatched - Call ending]")
            break

print("\nThank you for using the emergency response system.")
