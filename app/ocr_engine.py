"""
Arabic OCR Engine — Extracts text from images of shipping labels,
invoices, and handwritten notes using EasyOCR.
"""
import easyocr
from PIL import Image
import numpy as np
from pathlib import Path

# Initialize reader once (lazy-loaded)
_reader = None


def get_reader() -> easyocr.Reader:
    """Lazy-load EasyOCR reader with Arabic + English support."""
    global _reader
    if _reader is None:
        _reader = easyocr.Reader(["ar", "en"], gpu=False)
    return _reader


def extract_text(image_path: str | Path) -> list[dict]:
    """
    Extract text from an image file.

    Returns list of detections:
        [{"text": "...", "confidence": 0.95, "bbox": [[x1,y1], ...]}]
    """
    reader = get_reader()
    results = reader.readtext(str(image_path))

    detections = []
    for bbox, text, confidence in results:
        detections.append({
            "text": text.strip(),
            "confidence": round(float(confidence), 3),
            "bbox": bbox,
        })
    return detections


def extract_text_from_bytes(image_bytes: bytes) -> list[dict]:
    """Extract text from raw image bytes."""
    import io
    img = Image.open(io.BytesIO(image_bytes))
    img_array = np.array(img)
    reader = get_reader()
    results = reader.readtext(img_array)

    detections = []
    for bbox, text, confidence in results:
        detections.append({
            "text": text.strip(),
            "confidence": round(float(confidence), 3),
            "bbox": bbox,
        })
    return detections
