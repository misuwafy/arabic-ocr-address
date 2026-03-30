"""
Arabic Address Parser — Extracts structured address components
from raw OCR text using regex patterns and keyword matching.
"""
import re
from app.arabic_normalizer import normalize_arabic, KSA_SHORT_ADDRESS

# Patterns for address components
PATTERNS = {
    "street": re.compile(r'(?:شارع|ش[\.:]?)\s*([\u0600-\u06FF\s]+?)(?=،|,|\n|حي|$)'),
    "district": re.compile(r'(?:حي|منطقه|منطقة)\s*([\u0600-\u06FF\s]+?)(?=،|,|\n|مدين|$)'),
    "city": re.compile(r'(?:مدينه|مدينة)\s*([\u0600-\u06FF\s]+?)(?=،|,|\n|$)'),
    "building": re.compile(r'(?:بنايه|بناية|عماره|عمارة)\s*([\u0600-\u06FF0-9\s]+?)(?=،|,|\n|$)'),
    "apartment": re.compile(r'(?:شقه|شقة|وحده|وحدة)\s*[#]?\s*(\d+)'),
    "floor": re.compile(r'(?:دور|طابق)\s*(\d+)'),
    "postal_code": re.compile(r'\b(\d{5})\b'),
    "ksa_short_address": KSA_SHORT_ADDRESS,
    "phone": re.compile(r'(?:\+?\d{1,3}[-\s]?)?\d{7,12}'),
}

# Known MENA cities for detection
MENA_CITIES = {
    'الرياض': 'Riyadh', 'جده': 'Jeddah', 'جدة': 'Jeddah',
    'الدمام': 'Dammam', 'مكه': 'Makkah', 'المدينه': 'Madinah',
    'دبي': 'Dubai', 'ابوظبي': 'Abu Dhabi', 'الشارقه': 'Sharjah',
    'القاهره': 'Cairo', 'الاسكندريه': 'Alexandria', 'الجيزه': 'Giza',
    'الكويت': 'Kuwait City', 'المنامه': 'Manama', 'مسقط': 'Muscat',
}


def parse_address(raw_text: str) -> dict:
    """
    Parse raw OCR text into structured address components.

    Returns:
        {
            "raw_text": "...",
            "normalized_text": "...",
            "components": {"street": "...", "city": "...", ...},
            "detected_city": {"ar": "...", "en": "..."},
            "confidence": 0.0-1.0
        }
    """
    normalized = normalize_arabic(raw_text)
    components = {}
    matched_fields = 0

    for field, pattern in PATTERNS.items():
        match = pattern.search(normalized)
        if match:
            components[field] = match.group(1).strip() if match.lastindex else match.group(0).strip()
            matched_fields += 1

    # Detect city from known list
    detected_city = None
    for ar_name, en_name in MENA_CITIES.items():
        if ar_name in normalized:
            detected_city = {"ar": ar_name, "en": en_name}
            if "city" not in components:
                components["city"] = ar_name
                matched_fields += 1
            break

    # Confidence based on how many fields we extracted
    total_possible = len(PATTERNS)
    confidence = round(min(matched_fields / max(total_possible * 0.4, 1), 1.0), 2)

    return {
        "raw_text": raw_text,
        "normalized_text": normalized,
        "components": components,
        "detected_city": detected_city,
        "confidence": confidence,
    }
