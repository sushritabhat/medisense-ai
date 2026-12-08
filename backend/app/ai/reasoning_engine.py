"""
Reasoning Engine
================
Orchestrates the full multimodal assessment pipeline and produces the
final structured assessment result.

Pipeline:
  1. Process each available modality independently
  2. Fuse features (weighted late-fusion)
  3. Classify urgency (rule-based red-flag + score)
  4. Generate recommendations
  5. Build explainability data
  6. Return structured result
"""
from __future__ import annotations
from typing import Dict, List, Optional

from app.ai.text_processor import process_symptoms
from app.ai.vital_processor import process_vitals
from app.ai.image_processor import process_image
from app.ai.fusion_engine import fuse
from app.ai.urgency_classifier import classify_urgency, Urgency
from app.ai.recommendation_engine import generate_recommendations
from app.ai.explainability import build_feature_importance, generate_explanation
from app.schemas import DISCLAIMER


def run_assessment(
    symptoms_text: Optional[str] = None,
    severity_input: Optional[int] = None,
    vitals: Optional[Dict] = None,
    image_bytes: Optional[bytes] = None,
    image_type: Optional[str] = None,
) -> Dict:
    """
    Main pipeline entry point.

    Parameters
    ----------
    symptoms_text   : free-text symptom description (optional)
    severity_input  : user-rated severity 1–10 (optional)
    vitals          : dict with keys temperature, heart_rate, systolic_bp,
                      diastolic_bp, spo2 (all optional)
    image_bytes     : raw image file bytes (optional)
    image_type      : 'skin' | 'xray' | 'prescription' (required if image_bytes given)

    Returns
    -------
    Full assessment dict with urgency, findings, explanation, recommendations, etc.
    """
    text_result = None
    vital_result = None
    image_result = None

    # ── Step 1: Process each modality ──────────────────────────────────────
    if symptoms_text and symptoms_text.strip():
        text_result = process_symptoms(symptoms_text, severity_input)

    if vitals and any(v is not None for v in vitals.values()):
        vital_result = process_vitals(**vitals)

    if image_bytes and image_type:
        image_result = process_image(image_bytes, image_type)

    # ── Step 2: Fuse features ──────────────────────────────────────────────
    fused = fuse(
        text_features=text_result["features"] if text_result else None,
        vital_features=vital_result["features"] if vital_result else None,
        image_features=image_result.get("features") if image_result else None,
    )

    # ── Step 3: Classify urgency ───────────────────────────────────────────
    urgency: Urgency = classify_urgency(
        symptom_text=symptoms_text or "",
        vitals=vitals or {},
        fused_features=fused,
    )

    # ── Step 4: Generate recommendations ──────────────────────────────────
    conditions = list((text_result or {}).get("possible_conditions", []))
    if image_result and image_result.get("finding"):
        img_finding = image_result["finding"]
        if "no obvious" not in img_finding.lower() and "normal" not in img_finding.lower():
            conditions.append(img_finding)
    recs = generate_recommendations(urgency.value, conditions)

    # ── Step 5: Explainability ─────────────────────────────────────────────
    importance = build_feature_importance(fused, text_result, vital_result, image_result)
    explanation = generate_explanation(
        urgency.value, fused, text_result, vital_result, image_result,
        fused.get("modalities_used", []),
    )

    # ── Step 6: Compose findings summary ──────────────────────────────────
    findings_parts: List[str] = []
    if text_result and text_result.get("possible_conditions"):
        findings_parts.append(
            "Possible conditions: " + ", ".join(text_result["possible_conditions"])
        )
    if vital_result and vital_result.get("abnormal_flags"):
        findings_parts.append(
            "Vital abnormalities: " + "; ".join(vital_result["abnormal_flags"])
        )
    if image_result and image_result.get("finding"):
        findings_parts.append("Image finding: " + image_result["finding"])

    findings = ". ".join(findings_parts) if findings_parts else "No specific findings identified."

    # Auto-severity from text (not user input)
    auto_sev = (text_result or {}).get("auto_severity", None)

    return {
        "urgency": urgency.value,
        "modalities_used": fused.get("modalities_used", []),
        "findings": findings,
        "possible_conditions": (text_result or {}).get("possible_conditions", []),
        "auto_severity": auto_sev,
        "explanation": explanation,
        "recommendations": recs["recommendations"],
        "precautions": recs.get("precautions", []),
        "lifestyle_tips": recs.get("lifestyle_tips", []),
        "when_to_seek_care": recs["when_to_seek_care"],
        "feature_importance": importance,
        "fused_risk_score": fused.get("fused_risk_score", 0.0),
        "text_result": text_result,
        "vital_result": vital_result,
        "image_result": image_result,
        "disclaimer": DISCLAIMER,
    }
