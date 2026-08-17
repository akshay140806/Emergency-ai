import pandas as pd
import pickle
import os
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import numpy as np

script_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(script_dir)

def preprocess_tanglish(text):
    """Minimal preprocessing for Tanglish"""
    text = str(text).lower()
    # Keep everything - Tanglish needs all words
    text = re.sub(r'[^a-zA-Z ]', '', text)
    text = ' '.join(text.split())
    return text

# Load Tanglish dataset
print("Loading Tanglish dataset...")
df = pd.read_csv(os.path.join(script_dir, "dataset_tanglish.csv"))

print(f"Total samples: {len(df)}")
print(f"\nClass distribution:")
print(df['label'].value_counts())

# Preprocess
df["text"] = df["text"].apply(preprocess_tanglish)
df = df[df["text"].str.len() >= 3]
df = df.drop_duplicates(subset=['text'])

print(f"After preprocessing: {len(df)} samples")

# Split
X_train, X_test, y_train, y_test = train_test_split(
    df["text"], df["label"], 
    test_size=0.2, 
    random_state=42, 
    stratify=df["label"]
)

# Tanglish-optimized TF-IDF
print("\nExtracting Tanglish features...")
vectorizer = TfidfVectorizer(
    max_features=800,
    ngram_range=(1, 5),  # Up to 5-grams for Tanglish phrases
    min_df=1,  # Keep all words
    max_df=1.0,  # Keep common Tanglish words
    sublinear_tf=True,
    analyzer='word'
)

X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

print(f"Features: {X_train_vec.shape[1]}")

# Train super-fast model
print("\nTraining Tanglish-optimized model...")
model = RandomForestClassifier(
    n_estimators=300,  # More trees for better accuracy
    max_depth=40,  # Deeper for Tanglish patterns
    min_samples_split=2,
    min_samples_leaf=1,
    random_state=42,
    class_weight='balanced',
    n_jobs=-1
)

model.fit(X_train_vec, y_train)

# Evaluate
train_score = model.score(X_train_vec, y_train)
test_score = model.score(X_test_vec, y_test)

print(f"\nTrain Accuracy: {train_score:.3f}")
print(f"Test Accuracy: {test_score:.3f}")

# Detailed report
y_pred = model.predict(X_test_vec)
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# Test Tanglish phrases
print("\n" + "="*70)
print("Testing Tanglish Phrases")
print("="*70)

test_phrases = [
    ("fire agidichu", "fire"),
    ("accident agidichu", "medical"),
    ("thirudan vandhutan", "police"),
    ("help pannunga", "distress"),
    ("ambulance venum", "medical"),
    ("bleeding romba", "medical"),
    ("fire kitchen la", "fire"),
    ("robbery agidichu", "police"),
    ("bayama iruku", "distress"),
    ("neruppu iruku", "fire"),
    ("fire are you the chew", "fire"),  # Voice error
    ("ambulance when um", "medical"),  # Voice error
]

correct = 0
for text, expected in test_phrases:
    processed = preprocess_tanglish(text)
    vec = vectorizer.transform([processed])
    pred = model.predict(vec)[0]
    conf = model.predict_proba(vec)[0].max()
    
    status = "[OK]" if pred == expected else "[FAIL]"
    print(f"{status} '{text}' -> {pred.upper()} ({conf:.0%}) [Expected: {expected.upper()}]")
    
    if pred == expected:
        correct += 1

print(f"\nTanglish Accuracy: {correct}/{len(test_phrases)} ({correct/len(test_phrases):.0%})")

# Save models
print("\n" + "="*70)
print("Saving Tanglish Model...")
print("="*70)

pickle.dump(model, open(os.path.join(parent_dir, "model_tanglish.pkl"), "wb"))
pickle.dump(vectorizer, open(os.path.join(parent_dir, "vectorizer_tanglish.pkl"), "wb"))

print("[OK] model_tanglish.pkl saved")
print("[OK] vectorizer_tanglish.pkl saved")

print("\n" + "="*70)
print("TANGLISH ML TRAINING COMPLETE")
print("="*70)
print(f"Test Accuracy: {test_score:.1%}")
print(f"Tanglish Phrases: {correct}/{len(test_phrases)} ({correct/len(test_phrases):.0%})")
print("Optimized for: Pure Tanglish emergency calls")
print("="*70)
