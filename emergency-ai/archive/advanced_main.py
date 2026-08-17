import pickle
import os
from translator import to_english, from_english
from language_utils import detect_language
from tanglish_generator import to_tanglish
from enhanced_utils import (
    preprocess, urgency_score, urgency_level, fake_call, 
    extract_location, route_service, log_data, detect_panic_level,
    save_incident_report, extract_caller_info
)
from datetime import datetime

script_dir = os.path.dirname(os.path.abspath(__file__))

model = pickle.load(open(os.path.join(script_dir, "model.pkl"), "rb"))
vectorizer = pickle.load(open(os.path.join(script_dir, "vectorizer.pkl"), "rb"))

def classify(text):
    vec = vectorizer.transform([preprocess(text)])
    probs = model.predict_proba(vec)[0]
    pred = model.classes_[probs.argmax()]
    confidence = max(probs)
    return pred, confidence, probs

class AdvancedEmergencyOperator:
    def __init__(self):
        self.conversation_history = []
        self.raw_inputs = []
        self.category = None
        self.location = None
        self.urgency = None
        self.panic_level = None
        self.user_language = None
        self.caller_info = {}
        self.start_time = datetime.now()
        self.questions_asked = []
        self.incident_id = datetime.now().strftime("%Y%m%d%H%M%S")
        
    def get_contextual_question(self):
        """Smart question based on category and missing info"""
        
        if not self.category:
            return "What is your emergency? Please describe what happened."
        
        if not self.location or self.location == "unknown":
            if self.panic_level == "HIGH_PANIC":
                return "I understand you're scared. Take a deep breath. Where are you right now?"
            return "What is your exact location? Address or nearest landmark?"
        
        # Category-specific questions
        if self.category == "medical":
            if "conscious" not in " ".join(self.questions_asked):
                self.questions_asked.append("conscious")
                return "Is the person conscious and breathing?"
            if "age" not in " ".join(self.questions_asked):
                self.questions_asked.append("age")
                return "How old is the patient? Any medical conditions?"
            return "Keep them comfortable. Help is arriving. Any severe bleeding?"
            
        elif self.category == "fire":
            if "trapped" not in " ".join(self.questions_asked):
                self.questions_asked.append("trapped")
                return "Is anyone trapped inside? How many people?"
            if "size" not in " ".join(self.questions_asked):
                self.questions_asked.append("size")
                return "How big is the fire? Which room or floor?"
            return "Evacuate now if safe. Stay low. Cover your nose. Are you out?"
            
        elif self.category == "police":
            if "danger" not in " ".join(self.questions_asked):
                self.questions_asked.append("danger")
                return "Are you in immediate danger right now?"
            if "suspect" not in " ".join(self.questions_asked):
                self.questions_asked.append("suspect")
                return "Can you describe the suspect? Are they armed?"
            return "Stay hidden and quiet. Police are on the way. Are you safe?"
            
        else:  # distress
            if "safe" not in " ".join(self.questions_asked):
                self.questions_asked.append("safe")
                return "Are you physically safe right now?"
            return "Help is coming. Stay on the line. What else can you tell me?"
    
    def translate_response(self, english_text, lang):
        if lang == "tanglish":
            return to_tanglish(english_text)
        elif lang == "english":
            return english_text
        else:
            return from_english(english_text, lang)
    
    def generate_dispatch_message(self):
        """Create professional dispatch message"""
        duration = (datetime.now() - self.start_time).seconds
        
        dispatch = {
            "incident_id": self.incident_id,
            "timestamp": self.start_time.strftime("%Y-%m-%d %H:%M:%S"),
            "category": self.category.upper(),
            "urgency": self.urgency,
            "panic_level": self.panic_level,
            "location": self.location,
            "service": route_service(self.category, self.urgency),
            "call_duration": f"{duration}s",
            "conversation": self.raw_inputs,
            "caller_info": self.caller_info
        }
        
        return dispatch
    
    def process_input(self, user_input):
        self.raw_inputs.append(user_input)
        lang = detect_language(user_input)
        
        if not self.user_language:
            self.user_language = lang
        
        # Translate to English for processing
        if lang in ["tanglish", "tamil"] or lang != "english":
            text_for_ai = to_english(user_input)
        else:
            text_for_ai = user_input
        
        self.conversation_history.append(text_for_ai)
        
        # Detect panic level
        self.panic_level = detect_panic_level(text_for_ai)
        
        # First message - classify emergency
        if not self.category:
            category, confidence, probs = classify(text_for_ai)
            
            if fake_call(text_for_ai, confidence):
                msg = "This line is for emergencies only. Misuse is a punishable offense."
                return self.translate_response(msg, self.user_language)
            
            self.category = category
            score = urgency_score(text_for_ai)
            self.urgency = urgency_level(score)
            
            # Show confidence for low confidence cases
            if confidence < 0.6:
                print(f"[SYSTEM: Low confidence {confidence:.2f} - Category: {category}]")
        
        # Extract location
        if not self.location or self.location == "unknown":
            self.location = extract_location(text_for_ai)
        
        # Extract caller info
        self.caller_info = extract_caller_info(self.conversation_history)
        
        # Check if we have enough info to dispatch
        if self.location != "unknown" and len(self.conversation_history) >= 2:
            dispatch_info = self.generate_dispatch_message()
            
            # Save incident report
            report_path = save_incident_report(dispatch_info)
            
            # Log to CSV
            log_data({
                "incident_id": self.incident_id,
                "input": user_input,
                "category": self.category,
                "urgency": self.urgency,
                "panic_level": self.panic_level,
                "location": self.location
            })
            
            service = route_service(self.category, self.urgency)
            
            response = (
                f"CONFIRMED. {self.category.upper()} emergency. "
                f"Location: {self.location}. "
                f"Urgency: {self.urgency}. "
                f"Dispatching {service} NOW. "
                f"Incident ID: {self.incident_id}. "
            )
            
            # Add category-specific instructions
            if self.category == "medical":
                response += "Keep patient still. Monitor breathing. Do not give food or water."
            elif self.category == "fire":
                response += "GET OUT NOW. Do not go back inside. Meet responders outside."
            elif self.category == "police":
                response += "Stay hidden. Lock doors. Do not engage. Police ETA 5-10 minutes."
            else:
                response += "Stay calm. Help is on the way. You're doing great."
            
            print(f"\n[DISPATCH SENT: {service}]")
            print(f"[REPORT SAVED: {report_path}]")
            
            return self.translate_response(response, self.user_language)
        
        # Ask next question
        question = self.get_contextual_question()
        return self.translate_response(question, self.user_language)


print("=" * 60)
print("    ADVANCED EMERGENCY RESPONSE SYSTEM v2.0")
print("=" * 60)
print("Connected to 24/7 Emergency Services")
print("All calls are recorded for quality and training purposes")
print("Type 'exit' to end call\n")

operator = AdvancedEmergencyOperator()

while True:
    user = input("Caller: ")
    if user.lower() in ["exit", "quit", "bye"]:
        print("\n[Call ended]")
        if operator.category:
            print(f"Incident ID: {operator.incident_id}")
            print(f"Category: {operator.category}")
            print(f"Status: {'DISPATCHED' if operator.location != 'unknown' else 'INCOMPLETE'}")
        break
    
    response = operator.process_input(user)
    print(f"Operator: {response}\n")
