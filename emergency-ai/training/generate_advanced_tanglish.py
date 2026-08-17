import pandas as pd
import os

script_dir = os.path.dirname(os.path.abspath(__file__))

# Advanced Tanglish with medical symptoms
advanced_data = {
    "medical": [
        # Pain symptoms
        "stomach valikuthu", "vayiru valikuthu", "thalai valikuthu",
        "chest pain iruku", "heart pain valikuthu", "kai valikuthu",
        "kaal valikuthu", "back pain romba", "neck pain agidichu",
        
        # Breathing issues
        "moochu vidala", "breathing problem iruku", "suffocate aguthu",
        "oxygen venum", "breathe panna mudiyala",
        
        # Consciousness
        "faint agidichu", "dizzy iruku", "unconscious agidichu",
        "mayakkam varuthu", "head spinning iruku",
        
        # Injuries
        "accident agidichu", "bleeding romba", "bone break agidichu",
        "cut agidichu", "wound iruku", "injury romba",
        "head injury agidichu", "leg break agidichu",
        
        # Serious conditions
        "heart attack iruku", "stroke agidichu", "seizure varuthu",
        "diabetic problem", "sugar low agidichu", "BP high romba",
        
        # Pregnancy/children
        "pregnant lady problem", "baby valikuthu", "delivery time agidichu",
        "child sick iruku", "fever romba",
        
        # Ambulance requests
        "ambulance venum", "hospital venum fast", "doctor venum urgent",
        "emergency medical help", "108 call pannunga",
        
        # Mixed symptoms
        "vomit aguthu stomach pain", "fever and headache iruku",
        "chest pain breathing problem", "unconscious and bleeding",
    ],
    
    "fire": [
        # Fire incidents
        "fire agidichu", "neruppu iruku", "burning aguthu",
        "smoke romba", "kitchen fire agidichu", "gas leak iruku",
        "cylinder blast agidichu", "electrical fire iruku",
        "building fire romba", "house burning agidichu",
        
        # Fire details
        "flames romba", "smoke everywhere", "gas smell varuthu",
        "wire short circuit", "stove fire agidichu",
        
        # Fire urgency
        "fire spreading fast", "people trapped fire",
        "fire department venum", "101 call pannunga",
    ],
    
    "police": [
        # Crime
        "thirudan vandhutan", "robbery agidichu", "thief iruku",
        "kalvan veetuku vandhutan", "break in aguthu",
        
        # Violence
        "attack agidichu", "fight iruku", "sandai romba",
        "beating aguthu", "knife attack iruku", "gun iruku",
        
        # Threats
        "danger iruku", "threat panranga", "scared romba",
        "someone following", "suspicious person iruku",
        
        # Police requests
        "police venum", "100 call pannunga", "cops venum fast",
    ],
    
    "distress": [
        # General help
        "help pannunga", "help venum", "utavi venum",
        "save me pannunga", "rescue venum",
        
        # Emotional
        "bayama iruku", "scared romba", "tension agidichu",
        "panic aguthu", "alone iruku scared",
        
        # Lost/trapped
        "lost agidichu", "trapped iruku", "stuck agidichu",
        "way theriyala", "phone battery low",
        
        # General emergency
        "emergency iruku", "urgent help", "problem romba",
    ]
}

data = []

print("Generating advanced Tanglish dataset with medical logic...")

# Add all base phrases
for category, phrases in advanced_data.items():
    for phrase in phrases:
        data.append([phrase.lower(), category])

# Add location variations
locations = ["anna nagar", "t nagar", "velachery", "adyar"]

for category, phrases in advanced_data.items():
    for phrase in phrases[:10]:  # First 10 of each
        for loc in locations[:2]:
            data.append([f"{phrase} {loc} la".lower(), category])

# Add urgency variations
urgency_words = ["fast", "urgent", "now", "please", "romba", "odane"]

for category, phrases in advanced_data.items():
    for phrase in phrases[:10]:
        for urg in urgency_words[:2]:
            data.append([f"{phrase} {urg}".lower(), category])

# Create DataFrame
df = pd.DataFrame(data, columns=["text", "label"])
df = df.drop_duplicates(subset=['text'])
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# Save
output_path = os.path.join(script_dir, "dataset_advanced_tanglish.csv")
df.to_csv(output_path, index=False)

print(f"\nAdvanced Tanglish dataset created!")
print(f"Total samples: {len(df)}")
print(f"\nClass distribution:")
print(df['label'].value_counts())

print(f"\nMedical symptoms included:")
medical_samples = df[df['label'] == 'medical']['text'].head(10).tolist()
for s in medical_samples:
    print(f"  - {s}")

print(f"\nSaved to: {output_path}")
