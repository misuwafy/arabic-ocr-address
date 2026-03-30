"""
Streamlit Demo UI — Arabic OCR + Address Extraction.
Upload images or type Arabic addresses to extract structured components.
"""
import streamlit as st
import json
from pathlib import Path

st.set_page_config(
    page_title="Arabic OCR Address Extractor | مستخرج العناوين",
    page_icon="🔍",
    layout="wide",
)

st.markdown("""
<style>
    .rtl { direction: rtl; text-align: right; font-family: 'Noto Sans Arabic', sans-serif; }
    .component-card { background: #1e1e2e; padding: 12px 16px; border-radius: 8px;
        margin: 4px 0; border-left: 3px solid #4CAF50; }
    .confidence-high { color: #4CAF50; }
    .confidence-med { color: #FFC107; }
    .confidence-low { color: #F44336; }
</style>
""", unsafe_allow_html=True)

st.title("🔍 Arabic OCR Address Extractor | مستخرج العناوين العربي")
st.caption("Extract structured addresses from images or Arabic text — supports KSA, UAE, and Egypt formats")

tab1, tab2 = st.tabs(["📷 Image OCR", "✏️ Text Parser"])

# --- Tab 1: Image OCR ---
with tab1:
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("Upload Image")
        uploaded = st.file_uploader(
            "Upload a shipping label, invoice, or address image",
            type=["png", "jpg", "jpeg", "webp"],
        )

        if uploaded:
            st.image(uploaded, caption="Uploaded Image", use_container_width=True)

    with col2:
        if uploaded:
            st.subheader("Extraction Results")
            with st.spinner("Running OCR + Address Extraction..."):
                from app.ocr_engine import extract_text_from_bytes
                from app.address_parser import parse_address
                from app.arabic_normalizer import is_address_text

                image_bytes = uploaded.getvalue()
                detections = extract_text_from_bytes(image_bytes)

                full_text = " ".join(d["text"] for d in detections)

                # Show raw OCR detections
                with st.expander("📝 Raw OCR Detections", expanded=False):
                    for d in detections:
                        conf_class = "confidence-high" if d["confidence"] > 0.8 else "confidence-med" if d["confidence"] > 0.5 else "confidence-low"
                        st.markdown(f'`{d["text"]}` — <span class="{conf_class}">{d["confidence"]:.0%}</span>', unsafe_allow_html=True)

                # Show full extracted text
                st.markdown("**Full Extracted Text:**")
                st.markdown(f'<div class="rtl" style="background:#1e1e2e;padding:12px;border-radius:8px;">{full_text}</div>', unsafe_allow_html=True)

                # Parse addresses
                address_lines = [d["text"] for d in detections if is_address_text(d["text"])]
                if address_lines:
                    combined = " ، ".join(address_lines)
                    parsed = parse_address(combined)
                elif full_text.strip():
                    parsed = parse_address(full_text)
                else:
                    parsed = None

                if parsed and parsed["components"]:
                    st.markdown("---")
                    st.subheader("📍 Structured Address")

                    # Display components
                    labels = {
                        "street": "🛣️ Street / شارع",
                        "district": "🏘️ District / حي",
                        "city": "🏙️ City / مدينة",
                        "building": "🏢 Building / بناية",
                        "apartment": "🚪 Apartment / شقة",
                        "floor": "📶 Floor / طابق",
                        "postal_code": "📮 Postal Code",
                        "ksa_short_address": "📌 KSA ShortAddress",
                        "phone": "📞 Phone",
                    }
                    for key, value in parsed["components"].items():
                        label = labels.get(key, key)
                        st.markdown(f'<div class="component-card"><b>{label}:</b> <span class="rtl">{value}</span></div>', unsafe_allow_html=True)

                    if parsed["detected_city"]:
                        st.success(f"🌍 Detected City: {parsed['detected_city']['en']} ({parsed['detected_city']['ar']})")

                    # Confidence
                    conf = parsed["confidence"]
                    color = "green" if conf > 0.6 else "orange" if conf > 0.3 else "red"
                    st.metric("Extraction Confidence", f"{conf:.0%}")

                    # JSON output
                    with st.expander("📋 JSON Output"):
                        st.json(parsed)
                else:
                    st.warning("No address components detected in this image.")
        else:
            st.info("👈 Upload an image to start extracting addresses")

# --- Tab 2: Text Parser ---
with tab2:
    st.subheader("Parse Arabic Address Text")
    sample_addresses = {
        "KSA Address": "شارع الملك فهد، حي العليا، مدينة الرياض 12345 RRAA1234",
        "UAE Address": "بناية الوحدة، شارع الشيخ زايد، منطقة البرشاء، دبي",
        "Egypt Address": "عمارة 15، شارع التحرير، حي الدقي، مدينة القاهرة 12311",
        "Custom": "",
    }

    selected = st.selectbox("Choose a sample or type your own:", list(sample_addresses.keys()))
    default_text = sample_addresses[selected]

    text_input = st.text_area(
        "Arabic address text:",
        value=default_text,
        height=100,
        placeholder="اكتب العنوان هنا...",
    )

    if st.button("🔍 Parse Address", type="primary") and text_input.strip():
        from app.address_parser import parse_address
        from app.arabic_normalizer import normalize_arabic

        result = parse_address(text_input)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Normalized Text:**")
            st.markdown(f'<div class="rtl" style="background:#1e1e2e;padding:12px;border-radius:8px;">{result["normalized_text"]}</div>', unsafe_allow_html=True)

        with col2:
            st.metric("Confidence", f"{result['confidence']:.0%}")
            if result["detected_city"]:
                st.success(f"🌍 {result['detected_city']['en']} ({result['detected_city']['ar']})")

        if result["components"]:
            st.markdown("---")
            labels = {
                "street": "🛣️ Street / شارع", "district": "🏘️ District / حي",
                "city": "🏙️ City / مدينة", "building": "🏢 Building / بناية",
                "apartment": "🚪 Apartment / شقة", "floor": "📶 Floor / طابق",
                "postal_code": "📮 Postal Code", "ksa_short_address": "📌 KSA ShortAddress",
                "phone": "📞 Phone",
            }
            cols = st.columns(3)
            for idx, (key, value) in enumerate(result["components"].items()):
                label = labels.get(key, key)
                with cols[idx % 3]:
                    st.markdown(f'<div class="component-card"><b>{label}:</b><br><span class="rtl">{value}</span></div>', unsafe_allow_html=True)

        with st.expander("📋 JSON Output"):
            st.json(result)
