import re

# Add any English or Vietnamese words you want censored with ####
BAD_WORDS = [
    "fuck", "shit", "bitch", "asshole", "bastard", "dick", "pussy",
    "nigger", "nigga", "faggot", "retard", "slut", "whore", "cunt",
    "motherfucker", "bullshit", "dumbass", "idiot", "stfu", "kys",
    "dit", "lon", "cac", "buoi", "cho de", "ngu", "vcl", "vl", "dm", "dcm"
]

def roblox_filter(text):
    if not text:
        return text
    cleaned = text
    for word in BAD_WORDS:
        # Match whole word (case-insensitive) and replace with exact number of #
        pattern = re.compile(r'\b' + re.escape(word) + r'\b', re.IGNORECASE)
        cleaned = pattern.sub(lambda m: '#' * len(m.group(0)), cleaned)
    return cleaned
