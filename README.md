# 🔍 Arabic OCR + Address Extraction API

FastAPI + Streamlit app that extracts Arabic text from images (shipping labels, invoices, handwritten notes) and parses structured address components for MENA logistics.

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green)
![EasyOCR](https://img.shields.io/badge/EasyOCR-Arabic+English-orange)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Features

- **Arabic OCR** — EasyOCR with Arabic + English dual-language support
- **Address Parsing** — Extracts street, district, city, building, apartment, floor, postal code
- **KSA ShortAddress** — Detects and validates Saudi ShortAddress format (4 letters + 4 digits)
- **Arabic Normalization** — Handles diacritics, hamza variants, tatweel, teh marbuta
- **MENA City Detection** — Recognizes 15+ major cities across KSA, UAE, and Egypt
- **Confidence Scoring** — Returns extraction confidence per address
- **Dual Interface** — FastAPI REST endpoints + Streamlit demo UI
- **Text Parser** — Parse raw Arabic text without OCR (direct input)

## Architecture

```
Image Upload → EasyOCR (Arabic + English)
    → Raw Text Detections (with bounding boxes + confidence)
    → Address Line Detection (keyword matching)
    → Arabic Normalization (diacritics, hamza, tatweel, teh marbuta)
    → Regex-based Address Parsing
    → Structured JSON Output (street, district, city, postal code, etc.)
```

## Tech Stack

| Component | Technology |
|-----------|-----------|
| OCR | EasyOCR (Arabic + English dual-language) |
| API | FastAPI + Uvicorn |
| Demo UI | Streamlit |
| NLP | Custom Arabic normalizer + regex-based NER |
| Image Processing | Pillow |

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Streamlit demo

```bash
streamlit run app/demo.py
```

### 3. Or run the FastAPI server

```bash
uvicorn app.main:app --reload --port 8000
```

### 4. Generate sample images (optional)

```bash
python generate_sample_images.py
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/extract` | Upload image → OCR + address extraction |
| `POST` | `/parse-text` | Parse raw Arabic text → structured address |
| `POST` | `/normalize` | Normalize Arabic text |
| `GET` | `/health` | Health check |

## Example Usage

```bash
# Extract from image
curl -X POST http://localhost:8000/extract -F "file=@shipping_label.png"

# Parse text directly
curl -X POST http://localhost:8000/parse-text \
  -H "Content-Type: application/json" \
  -d '{"text": "شارع الملك فهد، حي العليا، مدينة الرياض 12345"}'
```

## Response Example

```json
{
  "raw_text": "شارع الملك فهد، حي العليا، مدينة الرياض 12345 RRAA1234",
  "normalized_text": "شارع الملك فهد، حي العليا، مدينه الرياض 12345 RRAA1234",
  "components": {
    "street": "الملك فهد",
    "district": "العليا",
    "city": "الرياض",
    "postal_code": "12345",
    "ksa_short_address": "RRAA1234"
  },
  "detected_city": { "ar": "الرياض", "en": "Riyadh" },
  "confidence": 0.75
}
```

## Arabic Normalization

| Normalization | Example |
|--------------|---------|
| Remove diacritics | مُحَمَّد → محمد |
| Normalize Alef variants | أ إ آ ٱ → ا |
| Normalize Teh Marbuta | مدينة → مدينه |
| Remove Tatweel | مـحـمـد → محمد |

## Supported Address Formats

| Country | Format | Example |
|---------|--------|---------|
| KSA | ShortAddress | `RRAA1234` |
| KSA | Postal Code | `12345` |
| UAE | Makani Number | `1234567890` |
| Egypt | Postal Code | `12311` |
| All | Street + District + City | شارع الملك فهد، حي العليا، الرياض |

## Project Structure

```
arabic-ocr-address/
├── app/
│   ├── main.py              # FastAPI REST endpoints
│   ├── demo.py              # Streamlit demo UI
│   ├── ocr_engine.py        # EasyOCR wrapper (Arabic + English)
│   ├── address_parser.py    # Regex-based address component extraction
│   ├── arabic_normalizer.py # Arabic text normalization
│   └── __init__.py
├── generate_sample_images.py # Generate test shipping label images
├── requirements.txt
└── README.md
```

## License

MIT
