import pandas as pd
import random
import os

# Ensure output goes to the same folder as this script
script_dir = os.path.dirname(os.path.abspath(__file__))

# Categories with English + Tamil
categories = {
    "fire": [
        ("fire", "தீ"),
        ("burning", "எரிகிறது"),
        ("smoke", "புகை"),
        ("gas leak", "வாயு கசிவு"),
        ("flames", "நெருப்பு")
    ],
    "medical": [
        ("accident", "விபத்து"),
        ("bleeding", "இரத்தம்"),
        ("unconscious", "மயக்கம்"),
        ("injury", "காயம்"),
        ("ambulance", "ஆம்புலன்ஸ்")
    ],
    "police": [
        ("robbery", "திருட்டு"),
        ("attack", "தாக்குதல்"),
        ("thief", "கள்வன்"),
        ("danger", "அபாயம்"),
        ("fight", "சண்டை")
    ],
    "distress": [
        ("help", "உதவி"),
        ("save me", "என்னை காப்பாற்றுங்கள்"),
        ("scared", "பயமாக உள்ளது"),
        ("urgent", "அவசரம்"),
        ("danger", "அபாயம்")
    ]
}

# Tanglish add-ons
tanglish_words = [
    "aayiduchu", "venum", "pannunga", "iruku",
    "romba", "bayama", "help pannunga"
]

# Templates
templates = [
    "{word}",
    "please {word}",
    "{word} help",
    "{word} urgent",
    "there is {word}",
    "{word} happened",
    "{word} problem",
    "need {word}",
    "{word} now",
]

data = []

for label, words in categories.items():
    for _ in range(30):
        eng, tam = random.choice(words)
        template = random.choice(templates)

        eng_sentence = template.replace("{word}", eng)
        tam_sentence = template.replace("{word}", tam)
        tanglish_sentence = eng + " " + random.choice(tanglish_words)

        data.append([eng_sentence.lower(), label])
        data.append([tam_sentence, label])
        data.append([tanglish_sentence.lower(), label])

df = pd.DataFrame(data, columns=["text", "label"])
df = df.sample(frac=1).reset_index(drop=True)

output_path = os.path.join(script_dir, "dataset.csv")
df.to_csv(output_path, index=False)

print("Dataset generated successfully!")
print("Total samples:", len(df))
print("Saved to:", output_path)
print(df.head())
