import re
import pandas as pd
import os
from datetime import datetime
import json

script_dir = os.path.dirname(os.path.abspath(__file__))

def preprocess(text):
    return re.sub(r'[^a-zA-Z\u0B80-\u0BFF ]', '', text.lower())

# Enhanced urgency with more keywords
def urgency_score(text):
    weights = {
        "bleeding": 5, "blood": 5, "dying": 10, "dead": 10,
        "fire": 7, "burning": 6, "smoke": 4, "explosion": 10,
        "attack": 6, "gun": 9, "knife": 8, "shooting": 10,
        "help": 2, "urgent": 3, "emergency": 4,
        "accident": 5, "crash": 6, "collision": 5,
        "robbery": 5, "thief": 4, "burglar": 5,
        "unconscious": 7, "not breathing": 10, "chest pain": 8,
        "ambulance": 5, "hospital": 4,
        "trapped": 7, "stuck": 5, "drowning": 10,
        "child": 3, "baby": 3, "pregnant": 4
    }
    score = sum(weights.get(w, 0) for w in text.lower().split())
    
    # Boost for repeated words (panic indicator)
    words = text.lower().split()
    if len(words) != len(set(words)):
        score += 2
    
    # Boost for exclamation marks
    score += text.count('!') * 2
    
    return score

def urgency_level(score):
    if score >= 10:
        return "CRITICAL"
    elif score >= 5:
        return "HIGH"
    elif score >= 2:
        return "MEDIUM"
    else:
        return "LOW"

# Sentiment-based panic detection
def detect_panic_level(text):
    panic_words = ["help", "please", "dying", "scared", "panic", "afraid", "terrified"]
    panic_count = sum(1 for word in panic_words if word in text.lower())
    
    if panic_count >= 3 or text.count('!') >= 2:
        return "HIGH_PANIC"
    elif panic_count >= 1:
        return "MODERATE_PANIC"
    return "CALM"

def fake_call(text, confidence):
    if confidence < 0.15:
        return True
    if any(w in text.lower() for w in ["joke", "test", "haha", "lol", "prank", "kidding"]):
        return True
    return False

# Enhanced location extraction with regex patterns
def extract_location(text):
    # Predefined locations
    locations = ["chennai", "anna nagar", "t nagar", "velachery", "adyar", "tambaram", 
                 "mylapore", "guindy", "porur", "chrompet"]
    
    for loc in locations:
        if loc in text.lower():
            return loc
    
    # Pattern matching for addresses
    address_pattern = r'\b\d+[a-zA-Z]?\s+[A-Z][a-z]+\s+(Street|Road|Avenue|St|Rd|Ave)\b'
    match = re.search(address_pattern, text)
    if match:
        return match.group(0)
    
    return "unknown"

def route_service(category, urgency):
    services = {
        "medical": {
            "CRITICAL": "108 Ambulance + Nearest Trauma Center",
            "HIGH": "108 Ambulance + Nearest Hospital",
            "MEDIUM": "Nearest Clinic",
            "LOW": "Medical Helpline"
        },
        "fire": {
            "CRITICAL": "101 Fire + Multiple Units",
            "HIGH": "101 Fire Station",
            "MEDIUM": "Fire Station",
            "LOW": "Fire Safety Helpline"
        },
        "police": {
            "CRITICAL": "100 Police + SWAT",
            "HIGH": "100 Police Station",
            "MEDIUM": "Police Station",
            "LOW": "Police Helpline"
        },
        "distress": {
            "CRITICAL": "All Emergency Services",
            "HIGH": "Emergency Helpline",
            "MEDIUM": "Support Services",
            "LOW": "Counseling Helpline"
        }
    }
    
    return services.get(category, {}).get(urgency, "Emergency Helpline")

# Enhanced logging with timestamps and panic levels
def log_data(data):
    log_path = os.path.join(script_dir, "logs.csv")
    data['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    df = pd.DataFrame([data])
    df.to_csv(log_path, mode='a', header=not os.path.exists(log_path), index=False)

# Save detailed incident report
def save_incident_report(incident_data):
    report_path = os.path.join(script_dir, "incidents", f"incident_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(incident_data, f, indent=2, ensure_ascii=False)
    
    return report_path

# Extract caller details from conversation
def extract_caller_info(conversation_history):
    info = {
        "name": None,
        "phone": None,
        "age": None,
        "medical_condition": None
    }
    
    full_text = " ".join(conversation_history)
    
    # Extract phone number
    phone_pattern = r'\b\d{10}\b|\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b'
    phone_match = re.search(phone_pattern, full_text)
    if phone_match:
        info["phone"] = phone_match.group(0)
    
    # Extract age
    age_pattern = r'\b(\d{1,2})\s*(?:years?|yrs?)\s*old\b'
    age_match = re.search(age_pattern, full_text, re.IGNORECASE)
    if age_match:
        info["age"] = age_match.group(1)
    
    return info
