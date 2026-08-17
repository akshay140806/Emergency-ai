import pandas as pd
import random
import os

script_dir = os.path.dirname(os.path.abspath(__file__))

# Load existing dataset
df_existing = pd.read_csv(os.path.join(script_dir, "dataset.csv"))

# Noise patterns that might occur in real calls
noise_words = ["um", "uh", "like", "you know", "please", "sir", "madam"]
filler_words_tamil = ["antha", "ithu", "enna", "konjam"]
background_noise = ["[background noise]", "[crying]", "[sirens]", ""]

# Common speech variations
variations = {
    "fire": ["fire", "fires", "burning", "flame", "flames"],
    "help": ["help", "helps", "helping", "save", "rescue"],
    "accident": ["accident", "crash", "collision", "hit"],
    "bleeding": ["bleeding", "blood", "wounded"],
    "attack": ["attack", "attacking", "attacked", "assault"],
}

data = []

# Add existing data
for _, row in df_existing.iterrows():
    data.append([row['text'], row['label']])

# Generate noisy variations
print("Generating noisy variations...")

for _, row in df_existing.head(50).iterrows():  # Take first 50 for variations
    text = row['text']
    label = row['label']
    
    # Variation 1: Add filler words
    words = text.split()
    if len(words) > 1:
        insert_pos = random.randint(0, len(words))
        words.insert(insert_pos, random.choice(noise_words))
        noisy_text = " ".join(words)
        data.append([noisy_text, label])
    
    # Variation 2: Repeat words (panic)
    if len(words) > 0:
        repeat_word = random.choice(words)
        noisy_text = f"{repeat_word} {repeat_word} {text}"
        data.append([noisy_text, label])
    
    # Variation 3: Add background context
    bg = random.choice(background_noise)
    if bg:
        noisy_text = f"{text} {bg}"
        data.append([noisy_text, label])

# Add common real-world phrases
real_world_phrases = [
    # Fire emergencies
    ("there is smoke everywhere", "fire"),
    ("building is on fire", "fire"),
    ("kitchen fire spreading", "fire"),
    ("gas cylinder leaking", "fire"),
    ("electrical fire", "fire"),
    
    # Medical emergencies
    ("person not breathing", "medical"),
    ("heart attack symptoms", "medical"),
    ("severe chest pain", "medical"),
    ("unconscious not responding", "medical"),
    ("heavy bleeding wound", "medical"),
    ("baby not breathing", "medical"),
    
    # Police emergencies
    ("someone breaking in", "police"),
    ("robbery in progress", "police"),
    ("domestic violence", "police"),
    ("suspicious person with weapon", "police"),
    ("car theft happening now", "police"),
    
    # Distress
    ("need help urgently", "distress"),
    ("trapped cannot move", "distress"),
    ("lost in forest", "distress"),
    ("child missing", "distress"),
    ("scared alone", "distress"),
]

for phrase, label in real_world_phrases:
    data.append([phrase, label])

# Create DataFrame
df_enhanced = pd.DataFrame(data, columns=["text", "label"])

# Remove duplicates
df_enhanced = df_enhanced.drop_duplicates(subset=['text'])

# Shuffle
df_enhanced = df_enhanced.sample(frac=1, random_state=42).reset_index(drop=True)

# Save
output_path = os.path.join(script_dir, "dataset_enhanced.csv")
df_enhanced.to_csv(output_path, index=False)

print(f"\n✅ Enhanced dataset created!")
print(f"Original samples: {len(df_existing)}")
print(f"Enhanced samples: {len(df_enhanced)}")
print(f"New samples added: {len(df_enhanced) - len(df_existing)}")
print(f"\nClass distribution:")
print(df_enhanced['label'].value_counts())
print(f"\nSaved to: dataset_enhanced.csv")
