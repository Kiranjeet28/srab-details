import re
def normalize_phone(p):
    digits = re.sub(r'\D','', p)
    if len(digits) >= 10:
        return digits[-10:]  # last 10 digits (India-centric), but keep full if you want international
    return digits
