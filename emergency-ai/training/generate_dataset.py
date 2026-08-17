import pandas as pd
import random
import os

script_dir = os.path.dirname(os.path.abspath(__file__))

categories = {
    "fire": [
        ("fire", "thi"),
        ("burning", "erikirathu"),
        ("smoke", "pugai"),
        ("gas leak", "vayu kasivu"),
        ("flames", "neruppu")
    ],
    "medical": [
        ("accident", "vibathu"),
        ("bleeding", "iratham"),
        ("unconscious", "mayakkam"),
        ("injury", "kayam"),
        ("ambulance", "ambulance")
    ],
    "police": [
        ("robbery", "thiruttu"),
        ("attack", "thakkuthal"),
        ("thief", "kalvan"),
        ("danger", "abayam"),
        ("fight", "sandai")
    ],
    "distress": [
        ("help", "utavi"),
        ("save me", "ennai kaappatrunga"),
        ("scared", "bayama iruku"),
        ("urgent", "avasaram"),
        ("danger", "abayam")
    ]
}

tanglish_words = [
    "aayiduchu", "venum", "pannunga", "iruku",
    "romba", "bayama", "help pannunga"
]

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

# Custom sentences
custom_data = [
    ("fire in kitchen", "fire"),
    ("kitchen la fire iruku", "fire"),
    ("ambulance venum fast", "medical"),
    ("thirudan veetuku vandhutan", "police"),
    ("help help please", "distress"),
]

custom_df = pd.DataFrame(custom_data, columns=["text", "label"])
df = pd.concat([df, custom_df], ignore_index=True)
df = df.sample(frac=1).reset_index(drop=True)

df.to_csv(output_path, index=False)
print("Custom sentences added! Total samples:", len(df))
