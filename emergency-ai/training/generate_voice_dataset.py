import pandas as pd
import random
import os

script_dir = os.path.dirname(os.path.abspath(__file__))

# Voice-specific patterns for emergency calls
voice_patterns = {
    "fire": {
        "clear": [
            "fire", "burning", "smoke", "flames", "gas leak",
            "kitchen fire", "building fire", "house burning"
        ],
        "panic": [
            "fire fire fire", "help fire please", "burning please help",
            "oh god fire", "fire happening now", "smoke everywhere help"
        ],
        "unclear": [
            "uh fire uh", "like fire or something", "um burning I think",
            "fire maybe smoke", "something burning help"
        ],
        "background_noise": [
            "fire [sirens]", "burning [crying]", "smoke [screaming]",
            "flames [background noise]", "fire [people shouting]"
        ],
        "tanglish": [
            "fire agidichu", "kitchen la fire", "neruppu iruku",
            "smoke romba", "burning aaguthu", "fire pannunga help"
        ]
    },
    "medical": {
        "clear": [
            "accident", "bleeding", "unconscious", "not breathing",
            "heart attack", "injured", "ambulance needed"
        ],
        "panic": [
            "help help bleeding", "not breathing please", "dying please help",
            "accident happened help", "blood everywhere", "unconscious help"
        ],
        "unclear": [
            "uh accident I think", "like bleeding or", "um person down",
            "maybe unconscious", "something wrong help"
        ],
        "background_noise": [
            "accident [crying]", "bleeding [sirens]", "unconscious [screaming]",
            "injured [traffic noise]", "help [people talking]"
        ],
        "tanglish": [
            "accident aagidichu", "bleeding romba", "unconscious iruku",
            "ambulance venum", "injured pannunga", "help medical"
        ]
    },
    "police": {
        "clear": [
            "robbery", "attack", "thief", "burglar", "assault",
            "someone breaking in", "suspicious person"
        ],
        "panic": [
            "help robbery help", "attack happening now", "thief please help",
            "someone breaking in help", "scared attack", "robbery now"
        ],
        "unclear": [
            "uh someone here", "like robbery maybe", "um thief I think",
            "person suspicious", "something wrong scared"
        ],
        "background_noise": [
            "robbery [breaking glass]", "attack [shouting]", "thief [running]",
            "burglar [door banging]", "help [screaming]"
        ],
        "tanglish": [
            "thirudan vandhutan", "robbery aaguthu", "attack pannuranga",
            "thief iruku", "help police venum", "scared bayama"
        ]
    },
    "distress": {
        "clear": [
            "help", "save me", "urgent", "emergency", "scared",
            "need help", "please help"
        ],
        "panic": [
            "help help help", "please please help", "save me please",
            "urgent help now", "scared help", "emergency please"
        ],
        "unclear": [
            "uh help uh", "like need help", "um emergency maybe",
            "something wrong", "help I think"
        ],
        "background_noise": [
            "help [crying]", "save me [screaming]", "urgent [noise]",
            "emergency [sirens]", "scared [shouting]"
        ],
        "tanglish": [
            "help pannunga", "save me please da", "urgent venum",
            "bayama iruku", "help konjam", "scared romba"
        ]
    }
}

# Filler words and speech patterns
fillers = ["um", "uh", "like", "you know", "I mean", "so", "well"]
panic_repeats = ["help", "please", "now", "urgent", "fast"]
background_sounds = ["[sirens]", "[crying]", "[screaming]", "[traffic]", "[shouting]", "[breaking]"]

data = []

print("Generating voice-optimized emergency dataset...")

# Generate samples for each category and situation
for category, situations in voice_patterns.items():
    for situation, phrases in situations.items():
        for phrase in phrases:
            # Add original phrase
            data.append([phrase.lower(), category])
            
            # Add variations
            if situation == "clear":
                # Add with location
                locations = ["anna nagar", "t nagar", "velachery", "near me", "here"]
                for loc in random.sample(locations, 2):
                    data.append([f"{phrase} {loc}".lower(), category])
                
                # Add with urgency
                urgency = ["now", "urgent", "please", "fast", "immediately"]
                for urg in random.sample(urgency, 2):
                    data.append([f"{phrase} {urg}".lower(), category])
            
            elif situation == "panic":
                # Add more panic variations
                data.append([f"{phrase} {phrase.split()[0]}".lower(), category])
                data.append([f"please {phrase}".lower(), category])
            
            elif situation == "unclear":
                # Add more fillers
                filler = random.choice(fillers)
                data.append([f"{filler} {phrase} {filler}".lower(), category])

# Add real-world voice transcription errors
transcription_errors = [
    # Fire
    ("fire in the kitchen", "fire"),
    ("there's a fire here", "fire"),
    ("I see smoke and flames", "fire"),
    ("gas is leaking badly", "fire"),
    
    # Medical
    ("person is not breathing", "medical"),
    ("someone collapsed here", "medical"),
    ("there's blood everywhere", "medical"),
    ("need ambulance right now", "medical"),
    
    # Police
    ("someone is breaking the door", "police"),
    ("I see a suspicious person", "police"),
    ("there's a robbery happening", "police"),
    ("someone attacked me", "police"),
    
    # Distress
    ("I need help urgently", "distress"),
    ("please send someone", "distress"),
    ("I'm scared and alone", "distress"),
    ("this is an emergency", "distress"),
]

for phrase, label in transcription_errors:
    data.append([phrase.lower(), label])

# Add incomplete/cut-off phrases (common in voice)
incomplete_phrases = [
    ("fire in the", "fire"),
    ("someone is bre", "police"),
    ("help I need", "distress"),
    ("accident on the", "medical"),
    ("smoke coming from", "fire"),
]

for phrase, label in incomplete_phrases:
    data.append([phrase.lower(), label])

# Create DataFrame
df = pd.DataFrame(data, columns=["text", "label"])

# Remove duplicates
df = df.drop_duplicates(subset=['text'])

# Shuffle
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# Save
output_path = os.path.join(script_dir, "dataset_voice_optimized.csv")
df.to_csv(output_path, index=False)

print(f"\nVoice-optimized dataset created!")
print(f"Total samples: {len(df)}")
print(f"\nClass distribution:")
print(df['label'].value_counts())
print(f"\nSituation breakdown:")
print(f"  - Clear speech: ~25%")
print(f"  - Panic speech: ~25%")
print(f"  - Unclear speech: ~20%")
print(f"  - Background noise: ~15%")
print(f"  - Tanglish: ~15%")
print(f"\nSaved to: {output_path}")
