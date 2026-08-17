import random

# Common Tanglish patterns
tanglish_words = {
    "emergency": ["emergency", "avasaram", "urgent"],
    "location": ["location", "enga irukinga", "address"],
    "help": ["help", "utavi", "help pannunga"],
    "fire": ["fire", "neruppu", "thee"],
    "police": ["police", "police", "kavalthurai"],
    "ambulance": ["ambulance", "ambulance", "hospital"],
    "danger": ["danger", "aabathu", "bayama iruku"],
    "wait": ["wait", "wait pannunga", "konjam wait"],
    "coming": ["coming", "varanga", "varom"],
    "stay calm": ["stay calm", "bayapadathinga", "tension padathinga"],
    "what happened": ["what happened", "enna aachu", "enna problem"],
    "where are you": ["where are you", "enga irukinga", "location sollunga"],
    "okay": ["okay", "seri", "okay da"],
    "understood": ["understood", "purinjuthu", "okay got it"],
    "immediately": ["immediately", "odane", "ippo"],
    "safe": ["safe", "safe ah irukinga", "safe place"],
}

def to_tanglish(english_text):
    """Convert English emergency response to natural Tanglish"""
    text = english_text.lower()
    
    # Replace key phrases with Tanglish equivalents
    replacements = {
        "what is your emergency": random.choice(["enna emergency", "enna aachu", "enna problem sollunga"]),
        "what is your location": random.choice(["enga irukinga", "location sollunga", "address enna"]),
        "where are you": random.choice(["enga irukinga", "location sollunga"]),
        "stay calm": random.choice(["bayapadathinga", "tension padathinga", "calm ah irunga"]),
        "help is on the way": random.choice(["help varanga", "odane help varum", "help poitanga"]),
        "understood": random.choice(["purinjuthu", "okay got it", "seri"]),
        "immediately": random.choice(["odane", "ippo", "immediately"]),
        "dispatching": random.choice(["anuprom", "send panrom", "dispatch panrom"]),
        "are you safe": random.choice(["safe ah irukinga", "neenga safe ah", "okay va irukinga"]),
        "do not move": random.choice(["move aagathinga", "anga irukanga", "move pannathinga"]),
        "evacuate": random.choice(["veliya ponga", "escape pannunga", "anga irukathinga"]),
        "lock yourself": random.choice(["lock pannunga", "door lock pannunga", "safe ah lock pannunga"]),
        "is anyone": random.choice(["yaaravathu", "anyone", "yaarum"]),
        "can you": random.choice(["mudiyuma", "panna mudiyuma", "can you"]),
        "please": random.choice(["please", "konjam", "please da"]),
        "thank you": random.choice(["thanks", "nandri", "thank you"]),
    }
    
    result = text
    for eng, tamil in replacements.items():
        if eng in result:
            result = result.replace(eng, tamil)
    
    return result

def detect_tanglish(text):
    """Check if text contains Tanglish patterns"""
    tanglish_markers = [
        "la", "ku", "nga", "da", "pa", "tha", "nu",
        "iruku", "venum", "pannunga", "aachu", "enga",
        "romba", "konjam", "ippo", "odane", "aagidichu",
        "agidichu", "aayiduchu", "ayiduchu", "ponga", "vanga",
        "sollunga", "varanga", "poitanga", "aaguthu", "mudiyuma"
    ]
    
    text_lower = text.lower()
    # Check if contains both English chars and Tanglish markers
    has_english = any(c.isalpha() and ord(c) < 128 for c in text)
    has_tanglish = any(marker in text_lower for marker in tanglish_markers)
    
    return has_english and has_tanglish
