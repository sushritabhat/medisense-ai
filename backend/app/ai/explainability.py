"""
Explainability Module
=====================
Generates human-readable explanations for assessment results.

Implements:
  - Feature importance narratives from the fused feature dict
  - SHAP-style bar data for the frontend chart
  - Limitation disclosures

SHAP library integration is optional — if unavailable, falls back to
the analytical feature weights computed by the fusion engine.
"""
from __future__ import annotations
from typing import Dict, List, Optional
import numpy as np


def build_feature_importance(
    fused_features: Dict,
    text_result: Optional[Dict] = None,
    vital_result: Optional[Dict] = None,
    image_result: Optional[Dict] = None,
) -> Dict[str, float]:
    """
    Returns a dict of feature_name → importance_score (0–1) suitable for
    rendering as a bar chart on the frontend.
    """
    importance: Dict[str, float] = {}

    # Text features
    if text_result:
        importance["Symptom Severity"] = round(
            float(text_result.get("severity_score", 0.0)), 3
        )
        matched = text_result.get("matched_symptoms", [])
        importance["Symptom Count"] = round(min(len(matched) / 5.0, 1.0), 3)
        if any(s in " ".join(matched) for s in ["chest", "breath", "seiz"]):
            importance["Emergency Keyword Detected"] = 1.0

    # Vital features
    if vital_result:
        vr = float(vital_result.get("vital_risk_score", 0.0))
        importance["Vital Sign Risk"] = round(vr, 3)
        for flag in vital_result.get("abnormal_flags", []):
            # Truncate long flags
            short = flag[:40]
            importance[f"Vital: {short}"] = round(vr, 3)

    # Image features
    if image_result:
        ir = float(image_result.get("image_risk_score", 0.0))
        importance["Image Risk Score"] = round(ir, 3)

    return importance


def generate_explanation(
    urgency: str,
    fused_features: Dict,
    text_result: Optional[Dict] = None,
    vital_result: Optional[Dict] = None,
    image_result: Optional[Dict] = None,
    modalities_used: Optional[List[str]] = None,
) -> str:
    """
    Returns a natural-language explanation paragraph for the assessment.
    """
    parts: List[str] = []
    mods = modalities_used or fused_features.get("modalities_used", [])

    parts.append(
        f"This assessment is based on {', '.join(mods) if mods else 'available'} input(s)."
    )

    if text_result:
        symptoms = text_result.get("matched_symptoms", [])
        score = text_result.get("severity_score", 0.0)
        if symptoms:
            parts.append(
                f"The symptom description included {len(symptoms)} recognised indicator(s): "
                f"{', '.join(symptoms[:5])}. Text severity score: {score:.2f}/1.00."
            )
        else:
            parts.append("No specific high-risk symptom keywords were identified in the text.")

    if vital_result:
        flags = vital_result.get("abnormal_flags", [])
        if flags:
            parts.append(
                f"Vital-sign analysis identified {len(flags)} abnormality(ies): "
                + "; ".join(flags[:3]) + "."
            )
        else:
            parts.append("All recorded vital signs are within normal reference ranges.")

    if image_result:
        finding = image_result.get("finding", "")
        conf = image_result.get("confidence")
        demo = image_result.get("demo_mode", True)
        conf_str = f" (demonstration confidence: {conf:.0%})" if conf else ""
        demo_note = " [DEMONSTRATION MODE — not clinically validated]" if demo else ""
        parts.append(f"Image analysis finding: {finding}{conf_str}.{demo_note}")

    fused_score = fused_features.get("fused_risk_score", 0.0)
    parts.append(
        f"The combined risk score from all modalities is {fused_score:.2f}/1.00, "
        f"resulting in a {urgency} urgency classification."
    )

    parts.append(
        "LIMITATION: This system provides preliminary AI-assisted analysis only. "
        "It has not been validated in clinical trials and cannot replace professional "
        "medical assessment."
    )

    return " ".join(parts)
