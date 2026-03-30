"""
Generate sample Arabic address images for testing OCR extraction.
Creates shipping label-style images with Arabic text.
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import os

SAMPLES_DIR = Path(__file__).parent / "samples"
SAMPLES_DIR.mkdir(exist_ok=True)


def create_label(filename, lines, title="Shipping Label"):
    """Create a shipping label-style image with Arabic/English text."""
    width, height = 600, 400
    img = Image.new("RGB", (width, height), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    # Try to use Arial or fallback to default
    try:
        font_title = ImageFont.truetype("arial.ttf", 20)
        font_body = ImageFont.truetype("arial.ttf", 18)
        font_small = ImageFont.truetype("arial.ttf", 14)
    except (OSError, IOError):
        font_title = ImageFont.load_default()
        font_body = ImageFont.load_default()
        font_small = ImageFont.load_default()

    # Header bar
    draw.rectangle([(0, 0), (width, 50)], fill="#1a5276")
    draw.text((20, 12), title, fill="#FFFFFF", font=font_title)

    # Border
    draw.rectangle([(10, 60), (width - 10, height - 10)], outline="#333333", width=2)

    # Address lines
    y = 80
    for line in lines:
        draw.text((30, y), line, fill="#000000", font=font_body)
        y += 35

    # Barcode-style decoration at bottom
    draw.rectangle([(20, height - 60), (width - 20, height - 20)], outline="#666666")
    draw.text((30, height - 55), "TRACKING: MENA-2025-" + filename[:4].upper(), fill="#666666", font=font_small)

    img.save(str(SAMPLES_DIR / filename))
    print(f"Created: {SAMPLES_DIR / filename}")


# --- Sample 1: KSA Address ---
create_label(
    "ksa_address.png",
    [
        "King Fahd Road, Al-Olaya District",
        "Riyadh, Saudi Arabia 12345",
        "ShortAddress: RRAA1234",
        "Building 42, Floor 3, Apt 301",
        "Phone: +966 50 123 4567",
    ],
    title="KSA Delivery Label",
)

# --- Sample 2: UAE Address ---
create_label(
    "uae_address.png",
    [
        "Al Wahdah Building",
        "Sheikh Zayed Road, Al Barsha",
        "Dubai, UAE",
        "Makani: 1234567890",
        "Phone: +971 55 987 6543",
    ],
    title="UAE Delivery Label",
)

# --- Sample 3: Egypt Address ---
create_label(
    "egypt_address.png",
    [
        "Building 15, Tahrir Street",
        "Dokki District",
        "Cairo, Egypt 12311",
        "Floor 4, Apartment 8",
        "Phone: +20 100 234 5678",
    ],
    title="Egypt Delivery Label",
)

# --- Sample 4: Mixed Arabic/English ---
create_label(
    "mixed_label.png",
    [
        "Recipient: Ahmed Al-Rashid",
        "Riyadh - Al Malaz District",
        "Street 45, Building 12",
        "Postal Code: 11564",
        "COD: SAR 150.00",
    ],
    title="MENA Express Shipping",
)

print(f"\nAll sample images created in: {SAMPLES_DIR.resolve()}")
print("Upload these in the Streamlit demo to test OCR extraction.")
