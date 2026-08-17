import pickle
import os
from sklearn.feature_extraction.text import TfidfVectorizer
import re

script_dir = os.path.dirname(os.path.abspath(__file__))

def preprocess(text):
    return re.sub(r'[^a-zA-Z\u0B80-\u0BFF ]', '', str(text).lower())

# Load model
model = pickle.load(open(os.path.join(script_dir, "model.pkl"), "rb"))
vectorizer = pickle.load(open(os.path.join(script_dir, "vectorizer.pkl"), "rb"))

print("="*70)
print("ML MODEL IMPROVEMENT TEST")
print("="*70)

# Read model info
with open(os.path.join(script_dir, "model_info.txt"), "r") as f:
    print("\n" + f.read())

print("="*70)
print("TESTING ON REAL EXAMPLES")
print("="*70)

test_cases = [
    "fire agidichu kitchen la",
    "ambulance venum fast",
    "thirudan veetuku vandhutan",
    "help help please",
    "bleeding romba",
    "smoke iruku",
    "attack happening",
    "scared bayama",
    "gas leak urgent",
    "accident happened",
    "robbery now",
    "save me please",
    "burning house",
    "unconscious person",
    "fight going on"
]

print("\nPredictions:")
print("-"*70)

for text in test_cases:
    processed = preprocess(text)
    vec = vectorizer.transform([processed])
    pred = model.predict(vec)[0]
    probs = model.predict_proba(vec)[0]
    confidence = max(probs)
    
    print(f"\nInput: '{text}'")
    print(f"  → Category: {pred.upper()} (confidence: {confidence:.2%})")
    
    # Show all probabilities
    prob_dict = {cls: prob for cls, prob in zip(model.classes_, probs)}
    sorted_probs = sorted(prob_dict.items(), key=lambda x: x[1], reverse=True)
    print(f"  → All: {', '.join([f'{k}:{v:.2%}' for k, v in sorted_probs])}")

print("\n" + "="*70)
print("✅ ML MODEL TESTING COMPLETE")
print("="*70)
