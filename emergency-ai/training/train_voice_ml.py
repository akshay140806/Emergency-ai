import pandas as pd
import pickle
import os
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, confusion_matrix
import numpy as np

script_dir = os.path.dirname(os.path.abspath(__file__))

def preprocess_voice_text(text):
    """
    Advanced preprocessing for voice transcriptions
    Handles noise, fillers, background sounds
    """
    text = str(text).lower()
    
    # Remove background noise markers
    text = re.sub(r'\[.*?\]', '', text)
    
    # Remove excessive punctuation
    text = re.sub(r'[!?]{2,}', ' ', text)
    
    # Remove filler words (but keep important ones)
    fillers = ['um', 'uh', 'like', 'you know', 'i mean', 'so', 'well']
    for filler in fillers:
        text = text.replace(f' {filler} ', ' ')
    
    # Normalize repeated words (panic speech)
    words = text.split()
    cleaned_words = []
    prev_word = None
    repeat_count = 0
    
    for word in words:
        if word == prev_word:
            repeat_count += 1
            if repeat_count <= 2:  # Keep up to 2 repeats
                cleaned_words.append(word)
        else:
            cleaned_words.append(word)
            repeat_count = 0
        prev_word = word
    
    text = ' '.join(cleaned_words)
    
    # Remove special characters but keep Tamil
    text = re.sub(r'[^a-zA-Z\u0B80-\u0BFF ]', '', text)
    
    # Remove extra spaces
    text = ' '.join(text.split())
    
    return text

# Load voice-optimized dataset
print("Loading voice-optimized dataset...")
df = pd.read_csv(os.path.join(script_dir, "dataset_voice_optimized.csv"))

print(f"Original samples: {len(df)}")

# Preprocess
print("Preprocessing voice transcriptions...")
df["text"] = df["text"].apply(preprocess_voice_text)

# Remove empty or very short texts
df = df[df["text"].str.len() >= 3]

# Remove duplicates after preprocessing
df = df.drop_duplicates(subset=['text'])

print(f"After preprocessing: {len(df)} samples")
print(f"\nClass distribution:")
print(df['label'].value_counts())

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    df["text"], df["label"], 
    test_size=0.2, 
    random_state=42, 
    stratify=df["label"]
)

print(f"\nTraining set: {len(X_train)} samples")
print(f"Test set: {len(X_test)} samples")

# Voice-optimized TF-IDF
print("\nExtracting features...")
vectorizer = TfidfVectorizer(
    max_features=600,
    ngram_range=(1, 4),  # Up to 4-grams for voice patterns
    min_df=1,  # Keep rare words (voice variations)
    max_df=0.9,
    sublinear_tf=True,
    analyzer='word',
    token_pattern=r'\b\w+\b'
)

X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

print(f"Features extracted: {X_train_vec.shape[1]}")

# Train multiple models
print("\n" + "="*70)
print("Training Voice-Optimized Models...")
print("="*70)

# Model 1: Random Forest (best for noisy data)
print("\n1. Random Forest...")
rf = RandomForestClassifier(
    n_estimators=200,
    max_depth=30,
    min_samples_split=2,
    min_samples_leaf=1,
    random_state=42,
    class_weight='balanced',
    n_jobs=-1
)
rf.fit(X_train_vec, y_train)
rf_score = rf.score(X_test_vec, y_test)
print(f"   Accuracy: {rf_score:.3f}")

# Model 2: Gradient Boosting (handles noise well)
print("\n2. Gradient Boosting...")
gb = GradientBoostingClassifier(
    n_estimators=150,
    learning_rate=0.1,
    max_depth=5,
    random_state=42
)
gb.fit(X_train_vec, y_train)
gb_score = gb.score(X_test_vec, y_test)
print(f"   Accuracy: {gb_score:.3f}")

# Choose best model
if rf_score >= gb_score:
    best_model = rf
    best_score = rf_score
    best_name = "Random Forest"
else:
    best_model = gb
    best_score = gb_score
    best_name = "Gradient Boosting"

print(f"\n{'='*70}")
print(f"BEST MODEL: {best_name} ({best_score:.3f})")
print(f"{'='*70}")

# Detailed evaluation
y_pred = best_model.predict(X_test_vec)

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:")
cm = confusion_matrix(y_test, y_pred)
print(cm)

# Cross-validation
print("\nCross-Validation (5-fold)...")
cv_scores = cross_val_score(best_model, X_train_vec, y_train, cv=5)
print(f"CV Scores: {cv_scores}")
print(f"Mean: {cv_scores.mean():.3f} (+/- {cv_scores.std():.3f})")

# Test on voice-specific scenarios
print("\n" + "="*70)
print("Testing Voice-Specific Scenarios")
print("="*70)

test_scenarios = [
    ("help help fire please", "fire"),
    ("um accident I think", "medical"),
    ("fire agidichu kitchen la", "fire"),
    ("someone breaking in help", "police"),
    ("uh like robbery maybe", "police"),
    ("bleeding romba help", "medical"),
    ("scared bayama help", "distress"),
    ("fire [sirens] help", "fire"),
]

correct = 0
for text, expected in test_scenarios:
    processed = preprocess_voice_text(text)
    vec = vectorizer.transform([processed])
    pred = best_model.predict(vec)[0]
    conf = best_model.predict_proba(vec)[0].max()
    
    status = "✓" if pred == expected else "✗"
    print(f"{status} '{text}' → {pred.upper()} ({conf:.0%}) [Expected: {expected.upper()}]")
    
    if pred == expected:
        correct += 1

print(f"\nVoice Scenario Accuracy: {correct}/{len(test_scenarios)} ({correct/len(test_scenarios):.0%})")

# Save models
print("\n" + "="*70)
print("Saving Models...")
print("="*70)

pickle.dump(best_model, open(os.path.join(script_dir, "model_voice.pkl"), "wb"))
pickle.dump(vectorizer, open(os.path.join(script_dir, "vectorizer_voice.pkl"), "wb"))

# Save model info
with open(os.path.join(script_dir, "model_voice_info.txt"), "w") as f:
    f.write(f"Model: {best_name}\n")
    f.write(f"Test Accuracy: {best_score:.3f}\n")
    f.write(f"CV Mean: {cv_scores.mean():.3f}\n")
    f.write(f"Features: {X_train_vec.shape[1]}\n")
    f.write(f"Training Samples: {len(X_train)}\n")
    f.write(f"Optimized for: Voice transcriptions with noise\n")
    f.write(f"Classes: {list(best_model.classes_)}\n")

print(f"✓ Model saved: model_voice.pkl")
print(f"✓ Vectorizer saved: vectorizer_voice.pkl")
print(f"✓ Info saved: model_voice_info.txt")

print("\n" + "="*70)
print("VOICE-OPTIMIZED ML TRAINING COMPLETE")
print("="*70)
print(f"Model: {best_name}")
print(f"Accuracy: {best_score:.1%}")
print(f"Handles: Panic speech, noise, fillers, Tanglish, incomplete phrases")
print("="*70)
