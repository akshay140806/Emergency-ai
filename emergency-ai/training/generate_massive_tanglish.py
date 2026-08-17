import pandas as pd
import os
import random

script_dir = os.path.dirname(os.path.abspath(__file__))

# MASSIVE Tanglish emergency dataset
massive_data = {
    "medical": [
        # Pain & Symptoms (100+ variations)
        "stomach valikuthu", "vayiru valikuthu", "vayiru romba valikuthu",
        "thalai valikuthu", "head pain romba", "migraine valikuthu",
        "chest pain iruku", "heart pain valikuthu", "heart attack iruku",
        "back pain romba", "waist pain agidichu", "neck pain valikuthu",
        "kai valikuthu", "leg pain romba", "kaal valikuthu",
        "tooth pain romba", "ear pain valikuthu", "eye pain iruku",
        
        # Breathing
        "moochu vidala", "breathe panna mudiyala", "suffocate aguthu",
        "oxygen venum", "breathing problem romba", "asthma attack iruku",
        "cough romba varuthu", "throat block agidichu",
        
        # Consciousness
        "faint agidichu", "faint aaguthu", "dizzy iruku", "dizzy romba",
        "unconscious agidichu", "mayakkam varuthu", "mayakkam agidichu",
        "head spinning iruku", "balance illa", "collapse agidichu",
        
        # Injuries & Accidents
        "accident agidichu", "bike accident aaguthu", "car accident iruku",
        "road accident agidichu", "vehicle accident romba",
        "bleeding romba", "blood varuthu", "cut agidichu", "wound iruku",
        "bone break agidichu", "fracture iruku", "leg break agidichu",
        "hand break agidichu", "head injury romba", "face injury agidichu",
        "fall down agidichu", "slip and fall iruku",
        
        # Serious Medical
        "heart attack agidichu", "cardiac arrest iruku", "stroke agidichu",
        "paralysis aguthu", "seizure varuthu", "fits varuthu",
        "diabetic problem", "sugar low agidichu", "sugar high romba",
        "BP high romba", "BP low agidichu", "pressure problem iruku",
        "kidney pain valikuthu", "liver problem iruku",
        
        # Pregnancy & Children
        "pregnant lady problem", "delivery time agidichu", "labor pain varuthu",
        "baby valikuthu", "child sick iruku", "child fever romba",
        "baby breathing problem", "newborn emergency iruku",
        
        # Poisoning & Allergies
        "poison kudichitanga", "food poison agidichu", "allergy reaction romba",
        "insect bite agidichu", "snake bite iruku", "dog bite agidichu",
        
        # Burns & Scalds
        "burn agidichu", "hot water vizhunthuthu", "oil splash agidichu",
        "skin burn romba", "hand burn agidichu",
        
        # Choking & Drowning
        "choking aguthu", "throat la stuck agidichu", "swallow panna mudiyala",
        "drowning aguthu", "water la vizhunthutanga",
        
        # Fever & Infection
        "fever romba", "temperature high agidichu", "infection iruku",
        "vomit aguthu", "diarrhea romba", "stomach upset agidichu",
        
        # Ambulance requests
        "ambulance venum", "ambulance venum fast", "ambulance venum urgent",
        "hospital venum", "doctor venum", "medical help venum",
        "108 call pannunga", "emergency medical", "ICU venum",
        
        # Combined symptoms
        "fever and vomit aguthu", "chest pain and breathless",
        "unconscious and bleeding", "accident and bone break",
        "stomach pain and vomit", "headache and dizzy iruku",
    ],
    
    "fire": [
        # Fire incidents (80+ variations)
        "fire agidichu", "fire aaguthu", "fire iruku", "fire romba",
        "neruppu agidichu", "neruppu iruku", "neruppu romba",
        "burning aguthu", "burning iruku", "burn aaguthu",
        
        # Location specific
        "kitchen fire agidichu", "kitchen la fire", "stove fire iruku",
        "bedroom fire agidichu", "hall la fire", "terrace fire iruku",
        "building fire romba", "house fire agidichu", "flat fire iruku",
        "shop fire agidichu", "office fire iruku", "factory fire romba",
        
        # Smoke
        "smoke romba", "smoke everywhere", "smoke varuthu",
        "pugai romba", "pugai agidichu", "smoke inhale agidichu",
        
        # Gas & Electrical
        "gas leak iruku", "gas leak agidichu", "gas smell varuthu",
        "cylinder blast agidichu", "cylinder leak iruku",
        "electrical fire agidichu", "wire short circuit",
        "transformer blast agidichu", "current problem fire",
        
        # Spreading
        "fire spreading fast", "fire control panna mudiyala",
        "flames romba", "flames high aguthu", "fire big agidichu",
        
        # People trapped
        "people trapped fire", "inside stuck fire", "escape panna mudiyala",
        "door lock fire inside", "window jump venum",
        
        # Fire department
        "fire department venum", "fire station call pannunga",
        "101 call pannunga", "fire engine venum", "fire brigade venum",
        
        # Causes
        "matchstick fire agidichu", "candle fire iruku",
        "cigarette fire agidichu", "cooking fire aaguthu",
        "heater fire iruku", "AC fire agidichu",
        
        # Combined
        "fire and smoke romba", "gas leak and fire",
        "electrical fire and smoke", "kitchen fire spreading",
    ],
    
    "police": [
        # Theft & Robbery (80+ variations)
        "thirudan vandhutan", "thirudan iruku", "thief vandhutan",
        "kalvan vandhutan", "kalvan iruku", "burglar vandhutan",
        "robbery agidichu", "robbery aaguthu", "robbery iruku",
        "theft agidichu", "chain snatch agidichu", "purse snatch iruku",
        "mobile theft agidichu", "bike theft iruku", "car theft agidichu",
        "house theft iruku", "break in agidichu", "break in aaguthu",
        
        # Violence & Attack
        "attack agidichu", "attack aaguthu", "attack pannuranga",
        "beating aguthu", "adikuranga", "fight iruku", "sandai agidichu",
        "knife attack iruku", "knife iruku", "weapon iruku",
        "gun iruku", "gun point la", "shooting agidichu",
        "stab agidichu", "cut pannuranga",
        
        # Threats & Harassment
        "threat panranga", "threaten pannuranga", "blackmail aguthu",
        "harass pannuranga", "torture aguthu", "kidnap agidichu",
        "abduct pannuranga", "force pannuranga",
        
        # Domestic
        "domestic violence iruku", "wife beating aguthu",
        "husband attack pannuran", "family problem romba",
        
        # Suspicious
        "suspicious person iruku", "stranger vandhutan",
        "someone following", "stalker iruku", "peeping tom iruku",
        "trespassing aguthu", "unauthorized entry iruku",
        
        # Vandalism
        "property damage aguthu", "glass break pannuranga",
        "vehicle damage iruku", "vandalism agidichu",
        
        # Drugs & Illegal
        "drugs selling iruku", "illegal activity aguthu",
        "gambling iruku", "rowdy iruku",
        
        # Missing
        "missing person iruku", "child missing agidichu",
        "kidnap agidichu", "abduction iruku",
        
        # Police requests
        "police venum", "police venum fast", "police venum urgent",
        "100 call pannunga", "cops venum", "police station venum",
        "arrest pannunga", "complaint kudukanum",
        
        # Combined
        "robbery and attack", "theft and violence",
        "break in and threat", "knife attack and robbery",
    ],
    
    "distress": [
        # General help (60+ variations)
        "help pannunga", "help venum", "help venum please",
        "utavi venum", "utavi pannunga", "save me pannunga",
        "rescue venum", "rescue pannunga", "kaapathunnga",
        
        # Emotional distress
        "bayama iruku", "bayama romba", "scared iruku", "scared romba",
        "tension agidichu", "tension romba", "panic aguthu",
        "stress romba", "depression iruku", "suicide thought varuthu",
        
        # Lost & Trapped
        "lost agidichu", "lost aagiten", "way theriyala",
        "road theriyala", "address theriyala", "place theriyala",
        "trapped iruku", "stuck agidichu", "escape panna mudiyala",
        "lift stuck agidichu", "elevator problem iruku",
        
        # Alone & Vulnerable
        "alone iruku scared", "yaarum illa bayama",
        "dark la iruku", "night time alone",
        "elderly person alone", "child alone iruku",
        
        # Natural disasters
        "flood agidichu", "water everywhere", "rain romba problem",
        "tree fall agidichu", "wall collapse iruku",
        "building crack agidichu", "earthquake feel aguthu",
        
        # Animal attacks
        "dog attack aguthu", "stray dog iruku", "snake iruku",
        "monkey problem romba", "animal attack agidichu",
        
        # Accidents (non-injury)
        "vehicle breakdown agidichu", "car problem iruku",
        "bike puncture agidichu", "stuck in traffic",
        
        # Communication
        "phone battery low", "phone off agidichu", "network illa",
        "contact panna mudiyala", "call panna mudiyala",
        
        # General emergency
        "emergency iruku", "urgent help venum", "problem romba",
        "situation bad agidichu", "danger iruku", "risk iruku",
        
        # Combined
        "lost and scared", "alone and bayama",
        "trapped and help venum", "stuck and phone dead",
    ]
}

# Generate massive dataset
data = []

print("Generating MASSIVE Tanglish emergency dataset...")
print("="*70)

# Add all base phrases
for category, phrases in massive_data.items():
    for phrase in phrases:
        data.append([phrase.lower(), category])

# Add location variations (major Chennai locations)
locations = [
    "anna nagar", "t nagar", "velachery", "adyar", "tambaram",
    "guindy", "porur", "chrompet", "mylapore", "triplicane",
    "egmore", "central", "koyambedu", "vadapalani", "ashok nagar"
]

for category, phrases in massive_data.items():
    sample_phrases = random.sample(phrases, min(30, len(phrases)))
    for phrase in sample_phrases:
        for loc in random.sample(locations, 3):
            data.append([f"{phrase} {loc} la".lower(), category])
            data.append([f"{loc} la {phrase}".lower(), category])

# Add urgency variations
urgency_words = ["fast", "urgent", "now", "please", "romba", "odane", "ippo", "immediately"]

for category, phrases in massive_data.items():
    sample_phrases = random.sample(phrases, min(30, len(phrases)))
    for phrase in sample_phrases:
        for urg in random.sample(urgency_words, 2):
            data.append([f"{phrase} {urg}".lower(), category])

# Add person count variations
person_counts = ["one person", "two people", "rendu per", "moonu per", "family"]

for category in ["medical", "fire"]:
    sample_phrases = random.sample(massive_data[category], min(20, len(massive_data[category])))
    for phrase in sample_phrases:
        for count in random.sample(person_counts, 2):
            data.append([f"{phrase} {count}".lower(), category])

# Add time variations
time_words = ["just now", "ippo", "5 minutes munadi", "now happening"]

for category, phrases in massive_data.items():
    sample_phrases = random.sample(phrases, min(15, len(phrases)))
    for phrase in sample_phrases:
        for time in random.sample(time_words, 1):
            data.append([f"{phrase} {time}".lower(), category])

# Create DataFrame
df = pd.DataFrame(data, columns=["text", "label"])
df = df.drop_duplicates(subset=['text'])
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# Save
output_path = os.path.join(script_dir, "dataset_massive_tanglish.csv")
df.to_csv(output_path, index=False)

print(f"\nMASSIVE Tanglish dataset created!")
print(f"Total samples: {len(df)}")
print(f"\nClass distribution:")
print(df['label'].value_counts())

print(f"\nSample coverage:")
for category in ['medical', 'fire', 'police', 'distress']:
    count = len(df[df['label'] == category])
    base_count = len(massive_data[category])
    print(f"  {category.upper()}: {count} samples (from {base_count} base phrases)")

print(f"\nSaved to: {output_path}")
print("="*70)
print("Ready for training!")
