"""
FastAPI application — Arabic OCR + Address Extraction API.
Accepts images and returns structured Arabic address data.
"""
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from app.ocr_engine import extract_text_from_bytes
from app.address_parser import parse_address
from app.arabic_normalizer import normalize_arabic, is_address_text

app = FastAPI(
    title="Arabic OCR Address Extractor",
    description="Extract structured addresses from Arabic shipping labels and documents",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class TextInput(BaseModel):
    text: str


class AddressResponse(BaseModel):
    raw_text: str
    normalized_text: str
    components: dict
    detected_city: dict | None
    confidence: float


class OCRResponse(BaseModel):
    detections: list[dict]
    full_text: str
    addresses: list[AddressResponse]


@app.get("/health")
async def health():
    return {"status": "ok", "service": "arabic-ocr-address"}


@app.post("/extract", response_model=OCRResponse)
async def extract_from_image(file: UploadFile = File(...)):
    """Extract text and addresses from an uploaded image."""
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(400, "File must be an image (PNG, JPG, etc.)")

    image_bytes = await file.read()
    detections = extract_text_from_bytes(image_bytes)

    full_text = " ".join(d["text"] for d in detections)

    # Find and parse address segments
    addresses = []
    address_lines = [d["text"] for d in detections if is_address_text(d["text"])]

    if address_lines:
        combined = " ، ".join(address_lines)
        parsed = parse_address(combined)
        addresses.append(parsed)
    elif full_text.strip():
        # Try parsing the full text as an address
        parsed = parse_address(full_text)
        if parsed["components"]:
            addresses.append(parsed)

    return OCRResponse(
        detections=detections,
        full_text=full_text,
        addresses=[AddressResponse(**a) for a in addresses],
    )


@app.post("/parse-text", response_model=AddressResponse)
async def parse_text_address(input: TextInput):
    """Parse a raw Arabic text string into structured address components."""
    if not input.text.strip():
        raise HTTPException(400, "Text cannot be empty")
    result = parse_address(input.text)
    return AddressResponse(**result)


@app.post("/normalize")
async def normalize_text(input: TextInput):
    """Normalize Arabic text (remove diacritics, standardize letters)."""
    return {
        "original": input.text,
        "normalized": normalize_arabic(input.text),
    }
