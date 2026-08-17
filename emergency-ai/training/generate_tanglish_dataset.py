import pandas as pd
import random
import os

script_dir = os.path.dirname(os.path.abspath(__file__))

# Pure Tanglish emergency phrases
tanglish_data = {
    "fire": [
        # Direct Tanglish
        "fire agidichu", "fire aaguthu", "fire iruku",
        "neruppu agidichu", "neruppu iruku", "burning agidichu",
        "smoke romba", "smoke iruku", "pugai romba",
        "kitchen la fire", "fire kitchen la", "veedu la fire",
        "gas leak agidichu", "gas leak iruku",
        
        # With locations
        "fire agidichu anna nagar la", "fire iruku t nagar la",
        "kitchen la fire agidichu", "veedu la fire romba",
        
        # With urgency
        "fire agidichu help pannunga", "fire romba help venum",
        "neruppu agidichu odane vaanga", "fire iruku fast vaanga",
        
        # Panic
        "fire fire agidichu", "help fire agidichu please",
        "fire romba romba", "neruppu bayama iruku",
        
        # Mixed with English
        "fire accident agidichu", "kitchen fire agidichu",
        "building fire iruku", "house burning agidichu",
        
        # Voice transcription errors (what Google hears)
        "fire are you the chew", "fire i did you", "fire ear you do",
        "neruppu are you the chew", "smoke room bar",
    ],
    
    "medical": [
        # Direct Tanglish
        "accident agidichu", "accident aaguthu", "accident iruku",
        "bleeding romba", "bleeding agidichu", "blood romba",
        "injured agidichu", "kayam agidichu", "hurt agidichu",
        "unconscious iruku", "mayakkam agidichu",
        "ambulance venum", "ambulance venum fast", "hospital venum",
        
        # With details
        "bike accident agidichu", "car accident aaguthu",
        "two people injured agidichu", "person bleeding romba",
        
        # With locations
        "accident agidichu anna nagar la", "accident iruku signal la",
        "bleeding romba velachery la",
        
        # With urgency
        "accident agidichu help pannunga", "bleeding romba ambulance venum",
        "injured person iruku help venum", "unconscious agidichu fast vaanga",
        
        # Panic
        "accident accident agidichu", "help bleeding romba please",
        "ambulance venum ambulance venum", "bayama iruku injured",
        
        # Mixed
        "bike crash agidichu", "person fell down agidichu",
        "head injury iruku", "chest pain romba",
        
        # Voice errors
        "accident are you the chew", "bleeding room bar",
        "ambulance when um", "ambulance we know",
    ],
    
    "police": [
        # Direct Tanglish
        "thirudan vandhutan", "thief iruku", "robbery agidichu",
        "attack agidichu", "fight agidichu", "sandai iruku",
        "kalvan vandhutan", "danger iruku",
        
        # With details
        "someone breaking in agidichu", "thief veetuku vandhutan",
        "robbery aaguthu help", "attack pannuranga",
        
        # With locations
        "thirudan anna nagar la", "robbery velachery la iruku",
        "thief veetuku vandhutan",
        
        # With urgency
        "thirudan vandhutan help pannunga", "robbery agidichu police venum",
        "attack aaguthu fast vaanga", "danger iruku help venum",
        
        # Panic
        "help help thirudan", "robbery robbery agidichu",
        "bayama iruku thief", "scared romba attack",
        
        # Mixed
        "someone suspicious iruku", "burglar vandhutan",
        "knife attack agidichu", "gun iruku bayama",
        
        # Voice errors
        "thief ear you do", "robbery are you the chew",
        "attack i did you",
    ],
    
    "distress": [
        # Direct Tanglish
        "help pannunga", "help venum", "utavi venum",
        "bayama iruku", "scared romba", "tension agidichu",
        "save me pannunga", "rescue venum",
        
        # With urgency
        "help pannunga please", "help venum fast",
        "bayama iruku help", "scared romba help pannunga",
        
        # Panic
        "help help pannunga", "please please help venum",
        "bayama bayama iruku", "scared scared romba",
        
        # Mixed
        "emergency iruku", "urgent help venum",
        "danger agidichu", "problem romba",
        
        # Voice errors
        "help pan unga", "help when um",
        "bayama ear you do",
    ]
}

data = []

print("Generating Tanglish-only dataset...")

# Generate base samples
for category, phrases in tanglish_data.items():
    for phrase in phrases:
        data.append([phrase.lower(), category])

# Add variations with common words
common_additions = ["please", "fast", "now", "urgent", "help", "konjam", "odane", "ippo"]

for category, phrases in tanglish_data.items():
    for phrase in random.sample(phrases, min(10, len(phrases))):
        for addition in random.sample(common_additions, 2):
            data.append([f"{phrase} {addition}".lower(), category])

# Add location variations
locations = ["anna nagar", "t nagar", "velachery", "adyar", "tambaram"]

for category, phrases in tanglish_data.items():
    for phrase in random.sample(phrases, min(5, len(phrases))):
        for loc in random.sample(locations, 2):
            data.append([f"{phrase} {loc} la".lower(), category])

# Create DataFrame
df = pd.DataFrame(data, columns=["text", "label"])

# Remove duplicates
df = df.drop_duplicates(subset=['text'])

# Shuffle
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# Save
output_path = os.path.join(script_dir, "dataset_tanglish.csv")
df.to_csv(output_path, index=False)

print(f"\nTanglish dataset created!")
print(f"Total samples: {len(df)}")
print(f"\nClass distribution:")
print(df['label'].value_counts())
print(f"\nSample phrases:")
for category in ['fire', 'medical', 'police', 'distress']:
    samples = df[df['label'] == category].head(3)['text'].tolist()
    print(f"\n{category.upper()}:")
    for s in samples:
        print(f"  - {s}")

print(f"\nSaved to: {output_path}")
