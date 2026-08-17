import re
from tanglish_generator import detect_tanglish

def detect_language(text):
    # Check Tanglish first (before Tamil)
    if detect_tanglish(text):
        return "tanglish"
    
    if re.search(r'[\u0B80-\u0BFF]', text):
        return "tamil"
    if re.search(r'[\u0900-\u097F]', text):
        return "hindi"
    if re.search(r'[\u0600-\u06FF]', text):
        return "arabic"
    if re.search(r'[\u4E00-\u9FFF]', text):
        return "chinese"
    if re.search(r'[\u3040-\u30FF]', text):
        return "japanese"
    if re.search(r'[\uAC00-\uD7AF]', text):
        return "korean"
    if re.search(r'[\u0400-\u04FF]', text):
        return "russian"
    return "english"
