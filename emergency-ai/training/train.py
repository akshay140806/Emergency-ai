import pandas as pd
import pickle
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import re

script_dir = os.path.dirname(os.path.abspath(__file__))

def preprocess(text):
    return re.sub(r'[^a-zA-Z\u0B80-\u0BFF ]', '', str(text).lower())

df = pd.read_csv(os.path.join(script_dir, "dataset.csv"))
df["text"] = df["text"].apply(preprocess)

vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(df["text"])
y = df["label"]

model = LogisticRegression(max_iter=1000)
model.fit(X, y)

pickle.dump(model, open(os.path.join(script_dir, "model.pkl"), "wb"))
pickle.dump(vectorizer, open(os.path.join(script_dir, "vectorizer.pkl"), "wb"))

print("Model trained and saved!")
print("Classes:", model.classes_)
