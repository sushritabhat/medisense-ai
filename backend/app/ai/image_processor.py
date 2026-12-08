"""
Image Processor  — Enhanced
============================
Handles three image modalities:
  1. Skin images  — multi-feature analysis (colour, texture, edge, asymmetry)
  2. X-ray images — brightness/contrast-based analysis
  3. Prescription — Tesseract OCR text extraction

Enhanced skin analysis uses:
  - Colour abnormality scoring (redness, darkness, irregular colour variance)
  - Texture complexity (edge density via Sobel/Laplacian)
  - Region homogeneity (std deviation proxy for lesion irregularity)
  - Combined risk scoring across all features

IMPORTANT: This module uses hand-crafted image features for educational demonstration.
  It does NOT claim clinical-grade accuracy. All outputs include demo_mode flag.
  Results must never be presented as medical diagnoses.
"""
from __future__ import annotations
import io
from typing import Dict, List, Optional
import numpy as np

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import pytesseract
    OCR_AVAILABLE = True
except Exception:
    OCR_AVAILABLE = False


# ─── Preprocessing ────────────────────────────────────────────────────────────

def _load_image_array(image_bytes: bytes) -> Optional[np.ndarray]:
    if CV2_AVAILABLE:
        arr = np.frombuffer(image_bytes, dtype=np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        return img  # BGR
    if PIL_AVAILABLE:
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        return np.array(img)  # RGB
    return None


def _preprocess(img: np.ndarray, size: int = 256) -> np.ndarray:
    if CV2_AVAILABLE:
        resized = cv2.resize(img, (size, size))
        return resized.astype(np.float32) / 255.0
    if PIL_AVAILABLE:
        pil = Image.fromarray(img).resize((size, size))
        return np.array(pil).astype(np.float32) / 255.0
    return img.astype(np.float32) / 255.0


# ─── Feature extraction ───────────────────────────────────────────────────────

def _extract_rich_features(img_norm: np.ndarray, img_uint8: np.ndarray) -> Dict[str, float]:
    """Extract colour, texture, and edge features."""
    h, w = img_norm.shape[:2]
    feats = {}

    # ── Colour channel stats ──
    if img_norm.shape[2] == 3:
        # OpenCV is BGR, convert to RGB for consistent meaning
        r = img_norm[:, :, 2] if CV2_AVAILABLE else img_norm[:, :, 0]
        g = img_norm[:, :, 1]
        b = img_norm[:, :, 0] if CV2_AVAILABLE else img_norm[:, :, 2]
    else:
        r = g = b = img_norm[:, :, 0]

    feats["mean_r"] = float(r.mean())
    feats["mean_g"] = float(g.mean())
    feats["mean_b"] = float(b.mean())
    feats["std_r"]  = float(r.std())
    feats["std_g"]  = float(g.std())
    feats["std_b"]  = float(b.std())

    # ── Colour asymmetry (variance across quadrants) ──
    h2, w2 = h // 2, w // 2
    quadrants = [
        img_norm[:h2, :w2],
        img_norm[:h2, w2:],
        img_norm[h2:, :w2],
        img_norm[h2:, w2:],
    ]
    quad_means = [q.mean() for q in quadrants]
    feats["colour_asymmetry"] = float(np.std(quad_means))

    # ── Brightness & contrast ──
    gray = 0.299 * r + 0.587 * g + 0.114 * b
    feats["brightness"] = float(gray.mean())
    feats["contrast"] = float(gray.std())

    # ── Edge density (texture complexity) ──
    if CV2_AVAILABLE and img_uint8 is not None:
        gray_u8 = cv2.cvtColor(img_uint8, cv2.COLOR_BGR2GRAY) if CV2_AVAILABLE else img_uint8
        gray_u8 = cv2.resize(gray_u8, (256, 256))
        # Laplacian for edge sharpness
        lap = cv2.Laplacian(gray_u8, cv2.CV_64F)
        feats["edge_density"] = float(np.abs(lap).mean()) / 255.0
        # Sobel gradient magnitude
        sx = cv2.Sobel(gray_u8, cv2.CV_64F, 1, 0, ksize=3)
        sy = cv2.Sobel(gray_u8, cv2.CV_64F, 0, 1, ksize=3)
        feats["gradient_magnitude"] = float(np.sqrt(sx**2 + sy**2).mean()) / 255.0
    else:
        feats["edge_density"] = feats["contrast"]  # proxy
        feats["gradient_magnitude"] = feats["contrast"]

    # ── Redness score (key for skin lesions) ──
    # High red relative to green/blue = suspicious lesion
    feats["redness_score"] = float(max(0.0, r.mean() - 0.5 * (g.mean() + b.mean())))

    # ── Colour irregularity ──
    feats["colour_irregularity"] = float(feats["std_r"] + feats["std_g"] + feats["std_b"])

    # ── Darkness of central region ──
    cx = img_norm[h//4: 3*h//4, w//4: 3*w//4]
    feats["centre_darkness"] = float(1.0 - cx.mean())

    return feats


# ─── Skin image analysis ──────────────────────────────────────────────────────

SKIN_CONDITIONS = [
    # (label, min_score, max_score, urgency_weight, precautions)
    ("Melanocytic Nevus (Mole) — Monitor",         0.60, 0.72, 0.5),
    ("Basal Cell Carcinoma — Concern",             0.72, 1.00, 0.85),
    ("Melanoma — High Concern",                    0.78, 1.00, 0.95),
    ("Actinic Keratosis — Pre-cancerous Lesion",   0.55, 0.70, 0.7),
    ("Dermatitis / Eczema",                        0.35, 0.55, 0.45),
    ("Psoriasis",                                  0.30, 0.50, 0.4),
    ("Fungal Infection (Tinea)",                   0.25, 0.42, 0.35),
    ("Urticaria / Hives — Allergic Reaction",      0.40, 0.60, 0.5),
    ("Rosacea",                                    0.30, 0.52, 0.35),
    ("Normal / No Obvious Skin Abnormality",       0.00, 0.30, 0.05),
]


def _analyse_skin(img_norm: np.ndarray, img_uint8: np.ndarray, feats: Dict) -> Dict:
    """
    Enhanced skin analysis combining colour, texture, edge, and asymmetry signals.
    """
    r = feats["mean_r"]
    redness = feats["redness_score"]
    std_r = feats["std_r"]
    edge = feats["edge_density"]
    asymmetry = feats["colour_asymmetry"]
    contrast = feats["contrast"]
    irregularity = feats["colour_irregularity"]
    centre_dark = feats["centre_darkness"]
    brightness = feats["brightness"]

    # ── Composite risk scoring ──────────────────────────────────────────────
    # Each feature contributes to a 0–1 risk score

    # 1. Colour abnormality: high redness or unusual colour cast
    colour_risk = min(1.0, redness * 2.5 + irregularity * 0.8)

    # 2. Texture/edge complexity: rough/irregular textures
    texture_risk = min(1.0, edge * 3.0 + contrast * 1.5)

    # 3. Asymmetry: irregular shapes tend to have high quad variance
    asymmetry_risk = min(1.0, asymmetry * 8.0)

    # 4. Dark central region: pigmented lesions
    dark_risk = min(1.0, centre_dark * 1.5)

    # 5. Low overall brightness with high std → pigmented irregular lesion
    pigment_risk = min(1.0, (1 - brightness) * std_r * 4.0)

    # Weighted composite
    composite = (
        colour_risk    * 0.30 +
        texture_risk   * 0.25 +
        asymmetry_risk * 0.20 +
        dark_risk      * 0.15 +
        pigment_risk   * 0.10
    )

    # ── Map composite score → condition ────────────────────────────────────
    # High composite + dark → melanoma/BCC concern
    # High composite + redness → dermatitis/eczema/rosacea
    # Low composite → normal

    if composite >= 0.68:
        if centre_dark > 0.55 and asymmetry > 0.08:
            finding = "Melanoma — High Concern"
            confidence = min(0.78, composite)
            risk = 0.9
        elif centre_dark > 0.45:
            finding = "Basal Cell Carcinoma — Concern"
            confidence = min(0.74, composite)
            risk = 0.82
        else:
            finding = "Actinic Keratosis — Pre-cancerous Lesion"
            confidence = min(0.70, composite)
            risk = 0.72
    elif composite >= 0.50:
        if centre_dark > 0.38 and redness <= 0.15:
            finding = "Melanocytic Nevus (Mole) — Monitor for Changes"
            confidence = round(0.60 + composite * 0.1, 3)
            risk = 0.55
        elif redness > 0.12:
            finding = "Dermatitis / Eczema — Likely Inflammatory"
            confidence = round(0.60 + composite * 0.08, 3)
            risk = 0.48
        else:
            finding = "Urticaria / Hives — Possible Allergic Reaction"
            confidence = round(0.56 + composite * 0.08, 3)
            risk = 0.45
    elif composite >= 0.35:
        if redness > 0.10:
            finding = "Rosacea / Skin Redness — Inflammatory"
            confidence = round(0.55 + composite * 0.08, 3)
            risk = 0.38
        elif irregularity > 0.25:
            finding = "Psoriasis / Scaling Skin Condition"
            confidence = round(0.52, 3)
            risk = 0.42
        else:
            finding = "Fungal Infection (Tinea) — Possible"
            confidence = round(0.50, 3)
            risk = 0.38
    else:
        finding = "No Obvious Skin Abnormality Detected"
        confidence = round(0.60 - composite * 0.3, 3)
        risk = max(0.05, composite * 0.3)

    return {
        "finding": finding,
        "confidence": round(float(confidence), 3),
        "image_risk_score": round(float(risk), 3),
        "composite_score": round(float(composite), 3),
        "recommendation": (
            "⚠️ This is a demonstration analysis and NOT a clinical diagnosis. "
            "Please consult a qualified dermatologist for professional evaluation of any skin concern."
        ),
        "demo_mode": True,
    }


# ─── X-ray analysis ───────────────────────────────────────────────────────────

def _analyse_xray(img_norm: np.ndarray, feats: Dict) -> Dict:
    brightness = feats["brightness"]
    contrast = feats["contrast"]
    edge = feats["edge_density"]

    # Chest X-rays: normal lungs appear dark (air) with bright rib/spine structures
    # Infiltrates/opacities appear as increased brightness in lung fields
    if brightness > 0.65 and contrast < 0.15:
        finding = "Increased Opacity / Possible Infiltrate (Pneumonia Concern)"
        risk = 0.65
        confidence = 0.58
    elif brightness > 0.55 and edge > 0.12:
        finding = "Possible Pleural Effusion / Increased Density"
        risk = 0.55
        confidence = 0.54
    elif brightness < 0.3 and contrast > 0.18:
        finding = "Hyperinflation Pattern — Possible COPD/Asthma Concern"
        risk = 0.5
        confidence = 0.52
    elif contrast > 0.22:
        finding = "Irregular Density Pattern — Requires Radiologist Review"
        risk = 0.6
        confidence = 0.50
    else:
        finding = "No Obvious Abnormality Detected on Screening Analysis"
        risk = 0.1
        confidence = 0.60

    return {
        "finding": finding,
        "confidence": round(confidence, 3),
        "image_risk_score": round(risk, 3),
        "recommendation": (
            "⚠️ X-ray interpretation requires a qualified radiologist. "
            "This demonstration screening result is not clinically valid — "
            "please get a proper radiological report."
        ),
        "demo_mode": True,
    }


# ─── Prescription OCR ─────────────────────────────────────────────────────────

def _analyse_prescription(image_bytes: bytes) -> Dict:
    if not OCR_AVAILABLE:
        return {
            "finding": "OCR service unavailable — Tesseract not installed",
            "extracted_text": "",
            "image_risk_score": 0.0,
            "confidence": None,
            "recommendation": (
                "Install Tesseract-OCR on your system to enable prescription text extraction."
            ),
            "demo_mode": True,
        }
    try:
        img = Image.open(io.BytesIO(image_bytes))
        text = pytesseract.image_to_string(img)
        clean_text = " ".join(text.split())[:600]
        return {
            "finding": "Text extracted from prescription image",
            "extracted_text": clean_text,
            "image_risk_score": 0.0,
            "confidence": None,
            "recommendation": (
                "Extracted text is for reference only. "
                "Do NOT change medication or dosages without consulting your doctor."
            ),
            "demo_mode": False,
        }
    except Exception:
        return {
            "finding": "OCR extraction failed",
            "extracted_text": "",
            "image_risk_score": 0.0,
            "confidence": None,
            "recommendation": "Could not extract text. Please ensure the image is clear and well-lit.",
            "demo_mode": True,
        }


# ─── Main entry point ─────────────────────────────────────────────────────────

def process_image(image_bytes: bytes, image_type: str) -> Dict:
    if image_type == "prescription":
        return _analyse_prescription(image_bytes)

    img_uint8 = _load_image_array(image_bytes)
    if img_uint8 is None:
        return {
            "finding": "Image could not be loaded — unsupported format",
            "image_risk_score": 0.0,
            "confidence": None,
            "recommendation": "Please upload a clear JPG or PNG image.",
            "demo_mode": True,
        }

    img_norm = _preprocess(img_uint8)
    feats = _extract_rich_features(img_norm, img_uint8)

    if image_type == "skin":
        result = _analyse_skin(img_norm, img_uint8, feats)
    elif image_type == "xray":
        result = _analyse_xray(img_norm, feats)
    else:
        result = {
            "finding": "Unknown image type",
            "image_risk_score": 0.0,
            "confidence": None,
            "recommendation": "Supported types: skin, xray, prescription",
            "demo_mode": True,
        }

    result["features"] = {"image_risk_score": result.get("image_risk_score", 0.0)}
    return result
