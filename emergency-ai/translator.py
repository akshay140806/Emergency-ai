from deep_translator import GoogleTranslator

def to_english(text):
    try:
        return GoogleTranslator(source='auto', target='en').translate(text)
    except:
        return text

def from_english(text, target_lang):
    lang_map = {
        "tamil": "ta",
        "hindi": "hi",
        "arabic": "ar",
        "chinese": "zh-CN",
        "japanese": "ja",
        "korean": "ko",
        "russian": "ru",
        "english": "en"
    }
    target = lang_map.get(target_lang, "en")
    if target == "en":
        return text
    try:
        return GoogleTranslator(source='en', target=target).translate(text)
    except:
        return text

# keep old names for backward compat
def tamil_to_english(text):
    return to_english(text)

def english_to_tamil(text):
    return from_english(text, "tamil")
