"""
Arabic address text normalization.
Handles diacritics, hamza, tatweel, and common dialect variations
for consistent address parsing across MENA regions.
"""
import re
import unicodedata

DIACRITICS = re.compile(r'[\u0617-\u061A\u064B-\u0652\u0670]')
TATWEEL = re.compile(r'\u0640')
ALEF_VARIANTS = re.compile(r'[\u0622\u0623\u0625\u0671]')
TEH_MARBUTA = re.compile(r'\u0629')

# KSA ShortAddress pattern: 4 letters + 4 digits (e.g., RRAA1234)
KSA_SHORT_ADDRESS = re.compile(r'\b[A-Z]{4}\d{4}\b', re.IGNORECASE)

# Common Arabic address keywords for detection
ADDRESS_KEYWORDS_AR = [
    'شارع', 'حي', 'مدينة', 'منطقة', 'طريق', 'بناية', 'عمارة',
    'شقة', 'دور', 'بلوك', 'قطعة', 'محافظة', 'ولاية', 'رقم',
]


def normalize_arabic(text: str) -> str:
    """Normalize Arabic text for address parsing."""
    if not text:
        return text
    text = DIACRITICS.sub('', text)
    text = TATWEEL.sub('', text)
    text = ALEF_VARIANTS.sub('\u0627', text)
    text = TEH_MARBUTA.sub('\u0647', text)
    text = unicodedata.normalize('NFKC', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def is_address_text(text: str) -> bool:
    """Check if text likely contains an address."""
    normalized = normalize_arabic(text.lower())
    if KSA_SHORT_ADDRESS.search(text):
        return True
    return any(kw in normalized for kw in ADDRESS_KEYWORDS_AR)
