import pickle
import os
import speech_recognition as sr
import pyttsx3
from translator import to_english, from_english
from language_utils import detect_language
from tanglish_generator import to_tanglish
from utils import preprocess, urgency_score, urgency_level, fake_call, extract_location, route_service, log_data

script_dir = os.path.dirname(os.path.abspath(__file__))

# Load ML model
model = pickle.load(open(os.path.join(script_dir, "model.pkl"), "rb"))
vectorizer = pickle.load(open(os.path.join(script_dir, "vectorizer.pkl"), "rb"))

# Initialize speech recognition and text-to-speech
recognizer = sr.Recognizer()
tts_engine = pyttsx3.init()

# Configure TTS voice (adjust speed and volume)
tts_engine.setProperty('rate', 150)  # Speed
tts_engine.setProperty('volume', 1.0)  # Volume (0.0 to 1.0)

def speak(text):
    """Convert text to speech"""
    print(f"Operator: {text}")
    tts_engine.say(text)
    tts_engine.runAndWait()

def listen():
    """Listen to microphone and convert speech to text"""
    with sr.Microphone() as source:
        print("\n[Listening...]")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        
        try:
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=10)
            print("[Processing...]")
            
            # Try Google Speech Recognition first
            try:
                text = recognizer.recognize_google(audio)
                print(f"Caller: {text}")
                return text
            except sr.RequestError:
                # If Google fails, try offline Sphinx
                try:
                    text = recognizer.recognize_sphinx(audio)
                    print(f"Caller: {text}")
                    return text
                except:
                    # If both fail, ask to type
                    print("[Speech recognition unavailable]")
                    speak("I'm having trouble hearing. Please type your message.")
                    return input("Caller (type): ")
            
        except sr.WaitTimeoutError:
            speak("I didn't hear anything. Please speak again.")
            return None
        except sr.UnknownValueError:
            speak("Sorry, I couldn't understand. Please repeat or type.")
            return input("Caller (type): ")
        except Exception as e:
            print(f"[Error: {e}]")
            speak("Please type your message.")
            return input("Caller (type): ")

def classify(text):
    vec = vectorizer.transform([preprocess(text)])
    probs = model.predict_proba(vec)[0]
    pred = model.classes_[probs.argmax()]
    confidence = max(probs)
    return pred, confidence

class VoiceEmergencyOperator:
    def __init__(self):
        self.conversation_history = []
        self.category = None
        self.location = None
        self.urgency = None
        self.user_language = None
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
            
        lang = detect_language(user_input)
        
        if not self.user_language:
            self.user_language = lang
        
        if lang == "tanglish" or lang == "tamil":
            text_for_ai = to_english(user_input)
        elif lang != "english":
            text_for_ai = to_english(user_input)
        else:
            text_for_ai = user_input
        
        self.conversation_history.append(text_for_ai)
        
        if not self.category:
            category, confidence = classify(text_for_ai)
            
            if fake_call(text_for_ai, confidence):
                msg = "This line is for emergencies only. Please do not misuse emergency services."
                return self.translate_response(msg, self.user_language)
            
            self.category = category
            score = urgency_score(text_for_ai)
            self.urgency = urgency_level(score)
        
        if not self.location or self.location == "unknown":
            self.location = extract_location(text_for_ai)
        
        context = " ".join(self.conversation_history[-3:])
        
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
                "location": self.location
            })
            
            self.conversation_ended = True
            return self.translate_response(response, self.user_language)
        
        question = self.ask_question(context)
        return self.translate_response(question, self.user_language)


print("="*70)
print("    VOICE-ENABLED EMERGENCY RESPONSE SYSTEM")
print("="*70)
print("Connected to emergency services via voice")
print("Speak clearly into your microphone")
print("Say 'exit' or 'quit' to end call")
print("="*70)

speak("Emergency services. How can I help you?")

operator = VoiceEmergencyOperator()

while True:
    user_input = listen()
    
    if user_input and user_input.lower() in ["exit", "quit", "bye", "goodbye"]:
        speak("Call ended. Stay safe.")
        print("\n[Call ended]")
        break
    
    response = operator.process_input(user_input)
    
    if response:
        speak(response)
        
        # End conversation after dispatch
        if operator.conversation_ended:
            print("\n[Emergency dispatched - Call ending]")
            break

print("\nThank you for using the emergency response system.")
