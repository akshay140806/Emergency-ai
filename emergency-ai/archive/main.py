import pickle
import os
from gpt2_chat import generate_reply
from translator import to_english, from_english
from language_utils import detect_language
from utils import preprocess, urgency_score, urgency_level, fake_call, extract_location, route_service, log_data

script_dir = os.path.dirname(os.path.abspath(__file__))

model = pickle.load(open(os.path.join(script_dir, "model.pkl"), "rb"))
vectorizer = pickle.load(open(os.path.join(script_dir, "vectorizer.pkl"), "rb"))

def classify(text):
    vec = vectorizer.transform([preprocess(text)])
    probs = model.predict_proba(vec)[0]
    pred = model.classes_[probs.argmax()]
    confidence = max(probs)
    return pred, confidence

def smart_system(user_input):
    lang = detect_language(user_input)

    # Translate any language to English for processing
    if lang != "english":
        text_for_ai = to_english(user_input)
    else:
        text_for_ai = user_input

    reply = generate_reply(text_for_ai)
    category, confidence = classify(text_for_ai)
    score = urgency_score(text_for_ai)
    urgency = urgency_level(score)

    if fake_call(text_for_ai, confidence):
        msg = "Warning: Invalid or fake request detected."
        return from_english(msg, lang)

    location = extract_location(text_for_ai)
    service = route_service(category, urgency)

    final_output = (
        "\n=== EMERGENCY ANALYSIS REPORT ===\n"
        f"Input       : {user_input}\n"
        f"Category    : {category}\n"
        f"Confidence  : {round(confidence, 2)}\n"
        f"Urgency     : {urgency}\n"
        f"Location    : {location}\n"
        f"Service     : {service}\n"
        f"\nAssistant: {reply}\n"
    )

    log_data({
        "input": user_input,
        "category": category,
        "urgency": urgency
    })

    # Translate output back to user language
    if lang != "english":
        final_output = from_english(final_output, lang)

    return final_output


print("Emergency AI System Started. Type 'exit' to quit.")

while True:
    user = input("\nUser: ")
    if user.lower() == "exit":
        break
    print(smart_system(user))
