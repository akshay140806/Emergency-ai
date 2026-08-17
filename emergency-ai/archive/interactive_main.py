import pickle
import os
from translator import to_english, from_english
from language_utils import detect_language
from tanglish_generator import to_tanglish
from utils import preprocess, urgency_score, urgency_level, fake_call, extract_location, route_service, log_data

script_dir = os.path.dirname(os.path.abspath(__file__))

model = pickle.load(open(os.path.join(script_dir, "model.pkl"), "rb"))
vectorizer = pickle.load(open(os.path.join(script_dir, "vectorizer.pkl"), "rb"))

def classify(text):
    vec = vectorizer.transform([preprocess(text)])
    probs = model.predict_proba(vec)[0]
    pred = model.classes_[probs.argmax()]
    confidence = max(probs)
    return pred, confidence

class EmergencyOperator:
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


print("=== EMERGENCY RESPONSE SYSTEM ===")
print("Connected to emergency services. How can we help you?")
print("(Type 'exit' to end call)\n")

operator = EmergencyOperator()

while True:
    user = input("Caller: ")
    if user.lower() == "exit":
        print("Call ended.")
        break
    
    response = operator.process_input(user)
    print(f"Operator: {response}\n")
    
    # End conversation after dispatch
    if operator.conversation_ended:
        print("[Emergency dispatched - Call ended]")
        break
