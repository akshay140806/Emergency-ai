import pandas as pd
import pickle
import os
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, confusion_matrix
import numpy as np

script_dir = os.path.dirname(os.path.abspath(__file__))

def preprocess(text):
    return re.sub(r'[^a-zA-Z\u0B80-\u0BFF ]', '', str(text).lower())

# Load data
df = pd.read_csv(os.path.join(script_dir, "dataset.csv"))
df["text"] = df["text"].apply(preprocess)

# Remove duplicates
df = df.drop_duplicates(subset=['text'])

print(f"Dataset: {len(df)} samples")
print(f"Classes: {df['label'].value_counts().to_dict()}")

# Split for evaluation
X_train, X_test, y_train, y_test = train_test_split(
    df["text"], df["label"], test_size=0.2, random_state=42, stratify=df["label"]
)

# Enhanced TF-IDF with n-grams
vectorizer = TfidfVectorizer(
    max_features=500,
    ngram_range=(1, 3),  # unigrams, bigrams, trigrams
    min_df=2,
    max_df=0.8,
    sublinear_tf=True
)

X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

print(f"\nFeatures extracted: {X_train_vec.shape[1]}")

# Train multiple models
print("\n" + "="*60)
print("Training Models...")
print("="*60)

# Model 1: Logistic Regression
lr = LogisticRegression(max_iter=1000, C=10, class_weight='balanced')
lr.fit(X_train_vec, y_train)
lr_score = lr.score(X_test_vec, y_test)
print(f"\n1. Logistic Regression: {lr_score:.3f}")

# Model 2: Random Forest
rf = RandomForestClassifier(n_estimators=100, max_depth=20, random_state=42, class_weight='balanced')
rf.fit(X_train_vec, y_train)
rf_score = rf.score(X_test_vec, y_test)
print(f"2. Random Forest: {rf_score:.3f}")

# Model 3: SVM
svm = SVC(kernel='rbf', C=10, gamma='scale', probability=True, class_weight='balanced')
svm.fit(X_train_vec, y_train)
svm_score = svm.score(X_test_vec, y_test)
print(f"3. SVM: {svm_score:.3f}")

# Ensemble: Voting Classifier (combines all 3)
ensemble = VotingClassifier(
    estimators=[('lr', lr), ('rf', rf), ('svm', svm)],
    voting='soft',
    weights=[1, 2, 1]  # Give more weight to Random Forest
)
ensemble.fit(X_train_vec, y_train)
ensemble_score = ensemble.score(X_test_vec, y_test)
print(f"4. Ensemble (Voting): {ensemble_score:.3f}")

# Choose best model
models = {
    'Logistic Regression': (lr, lr_score),
    'Random Forest': (rf, rf_score),
    'SVM': (svm, svm_score),
    'Ensemble': (ensemble, ensemble_score)
}

best_name = max(models, key=lambda k: models[k][1])
best_model, best_score = models[best_name]

print(f"\n{'='*60}")
print(f"BEST MODEL: {best_name} ({best_score:.3f})")
print(f"{'='*60}")

# Detailed evaluation
y_pred = best_model.predict(X_test_vec)
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# Cross-validation
cv_scores = cross_val_score(best_model, X_train_vec, y_train, cv=5)
print(f"\nCross-Validation Scores: {cv_scores}")
print(f"Mean CV Score: {cv_scores.mean():.3f} (+/- {cv_scores.std():.3f})")

# Save best model
pickle.dump(best_model, open(os.path.join(script_dir, "model.pkl"), "wb"))
pickle.dump(vectorizer, open(os.path.join(script_dir, "vectorizer.pkl"), "wb"))

# Save model info
with open(os.path.join(script_dir, "model_info.txt"), "w") as f:
    f.write(f"Model: {best_name}\n")
    f.write(f"Accuracy: {best_score:.3f}\n")
    f.write(f"Features: {X_train_vec.shape[1]}\n")
    f.write(f"Training Samples: {len(X_train)}\n")
    f.write(f"Classes: {list(best_model.classes_)}\n")

print(f"\n✅ Model saved: {best_name}")
print(f"✅ Accuracy: {best_score:.3f}")
print(f"✅ Model info saved to model_info.txt")
