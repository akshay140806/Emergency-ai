import re
from langdetect import detect, DetectorFactory
from langdetect.lang_detect_exception import LangDetectException

# Set seed for consistent results
DetectorFactory.seed = 0

def detect_language_robust(text):
    """
    Robust language detection with multiple fallbacks
    Returns: language code (english, tamil, tanglish, hindi, etc.)
    """
    
    if not text or len(text.strip()) < 2:
        return "english"  # Default
    
    text_clean = text.strip().lower()
    
    # Step 1: Check for Tanglish markers (highest priority)
    tanglish_markers = [
        "la", "ku", "nga", "da", "pa", "tha", "nu",
        "iruku", "venum", "pannunga", "aachu", "enga",
        "romba", "konjam", "ippo", "odane", "aagidichu",
        "agidichu", "aayiduchu", "ayiduchu", "ponga", "vanga",
        "sollunga", "varanga", "poitanga", "aaguthu", "mudiyuma",
        "bayama", "utavi", "help pannunga", "fire agidichu"
    ]
    
    # Check if text has both English and Tanglish markers
    has_english = any(c.isalpha() and ord(c) < 128 for c in text_clean)
    has_tanglish = any(marker in text_clean for marker in tanglish_markers)
    
    if has_english and has_tanglish:
        return "tanglish"
    
    # Step 2: Check for Tamil script (Unicode range)
    if re.search(r'[\u0B80-\u0BFF]', text):
        return "tamil"
    
    # Step 3: Check for other Indian scripts
    if re.search(r'[\u0900-\u097F]', text):
        return "hindi"
    if re.search(r'[\u0C80-\u0CFF]', text):
        return "kannada"
    if re.search(r'[\u0C00-\u0C7F]', text):
        return "telugu"
    if re.search(r'[\u0A80-\u0AFF]', text):
        return "gujarati"
    
    # Step 4: Use langdetect library for other languages
    try:
        detected = detect(text_clean)
        
        # Map langdetect codes to our codes
        lang_map = {
            'en': 'english',
            'ta': 'tamil',
            'hi': 'hindi',
            'ar': 'arabic',
            'zh-cn': 'chinese',
            'zh-tw': 'chinese',
            'ja': 'japanese',
            'ko': 'korean',
            'ru': 'russian',
            'es': 'spanish',
            'fr': 'french',
            'de': 'german'
        }
        
        return lang_map.get(detected, 'english')
        
    except LangDetectException:
        # If detection fails, default to English
        return "english"

def get_language_confidence(text):
    """
    Get confidence score for language detection
    Returns: (language, confidence_score)
    """
    
    if not text or len(text.strip()) < 2:
        return ("english", 0.5)
    
    text_clean = text.strip().lower()
    
    # Tanglish detection with confidence
    tanglish_markers = [
        "la", "ku", "nga", "da", "pa", "tha", "nu",
        "iruku", "venum", "pannunga", "aachu", "enga",
        "romba", "konjam", "ippo", "odane", "aagidichu"
    ]
    
    marker_count = sum(1 for marker in tanglish_markers if marker in text_clean)
    has_english = any(c.isalpha() and ord(c) < 128 for c in text_clean)
    
    if has_english and marker_count >= 1:
        confidence = min(0.7 + (marker_count * 0.1), 1.0)
        return ("tanglish", confidence)
    
    # Tamil script detection
    tamil_chars = len(re.findall(r'[\u0B80-\u0BFF]', text))
    if tamil_chars > 0:
        confidence = min(0.8 + (tamil_chars * 0.02), 1.0)
        return ("tamil", confidence)
    
    # Use langdetect with confidence
    try:
        from langdetect import detect_langs
        results = detect_langs(text_clean)
        
        if results:
            top_result = results[0]
            lang_map = {
                'en': 'english', 'ta': 'tamil', 'hi': 'hindi',
                'ar': 'arabic', 'zh-cn': 'chinese', 'ja': 'japanese'
            }
            lang = lang_map.get(top_result.lang, 'english')
            return (lang, top_result.prob)
    except:
        pass
    
    return ("english", 0.6)

def test_language_detection():
    """Test the language detector"""
    test_cases = [
        "fire agidichu kitchen la",
        "bike accident aagidichu",
        "help pannunga please",
        "ambulance venum fast",
        "fire in kitchen",
        "help please",
        "தீ விபத்து",
        "உதவி வேண்டும்",
        "मदद चाहिए",
        "помогите пожалуйста"
    ]
    
    print("Language Detection Test")
    print("="*60)
    
    for text in test_cases:
        lang, conf = get_language_confidence(text)
        print(f"{text:30} → {lang:10} ({conf:.2%})")

if __name__ == "__main__":
    test_language_detection()
