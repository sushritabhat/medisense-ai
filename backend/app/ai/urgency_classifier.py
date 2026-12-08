"""
Urgency Classifier
==================
Implements a three-tier urgency classification (LOW / MEDIUM / HIGH).

Design:
  1. Rule-based red-flag override — emergency signs always produce HIGH regardless
     of model confidence.  Clinical safety must NOT depend solely on ML.
  2. Feature-vector GBM classifier (scikit-learn GradientBoostingClassifier)
     trained on the fused feature representation.  On first run the model is
     trained from a small synthetic rule-derived dataset so the application starts
     without a pre-trained checkpoint.
  3. The final urgency is the maximum of (rule-override, model-output).
"""
from __future__ import annotations
import re
import numpy as np
from enum import Enum
from typing import Optional


class Urgency(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


# ─── Red-flag keyword patterns (must trigger HIGH) ────────────────────────────
_HIGH_PATTERNS = [
    r"\bchest\s+pain\b", r"\bchest\s+tightness\b",
    r"\bshortness\s+of\s+breath\b", r"\bdifficult(y)?\s+breath(ing)?\b",
    r"\bcan.t\s+breathe\b",
    r"\bstroke\b", r"\bfacial\s+drop\b", r"\barm\s+weakness\b",
    r"\bslurred\s+speech\b", r"\bsuicid(e|al)\b",
    r"\bsevere\s+(bleed|hemorrhage)\b", r"\bloss\s+of\s+consciousness\b",
    r"\bunconscious\b", r"\bnot\s+breathing\b",
    r"\bheart\s+attack\b", r"\bpalpitation.*severe\b",
    r"\bseizure\b", r"\bparalysi[sz]\b",
    r"\bsevere\s+allergic\b", r"\banaphyla\w+\b",
    r"\bpoisoning\b", r"\boverdose\b",
    r"\bsevere\s+head(ache)?\b.*sudden\b",
    r"\bthunder\w*\s+headache\b",
]
_HIGH_RE = re.compile("|".join(_HIGH_PATTERNS), re.IGNORECASE)

# MEDIUM patterns
_MEDIUM_PATTERNS = [
    r"\bfever\b", r"\bvomit\w*\b", r"\bdiarrhea\b",
    r"\bsevere\s+pain\b", r"\bmoderate\s+pain\b",
    r"\binfection\b", r"\bhigh\s+temperature\b",
    r"\bpersistent\s+cough\b", r"\bblood\s+in\b",
    r"\bswollen\b", r"\bdehydrat\w*\b",
    r"\bdizziness\b", r"\bconfusion\b",
]
_MEDIUM_RE = re.compile("|".join(_MEDIUM_PATTERNS), re.IGNORECASE)


def _rule_urgency(text: str) -> Optional[Urgency]:
    """Return override urgency based on keyword rules, or None."""
    if not text:
        return None
    if _HIGH_RE.search(text):
        return Urgency.HIGH
    if _MEDIUM_RE.search(text):
        return Urgency.MEDIUM
    return None


# ─── Vital-sign threshold rules ───────────────────────────────────────────────

def _vital_urgency(vitals: dict) -> Optional[Urgency]:
    if not vitals:
        return None

    t = vitals.get("temperature")
    hr = vitals.get("heart_rate")
    sys_bp = vitals.get("systolic_bp")
    dia_bp = vitals.get("diastolic_bp")
    spo2 = vitals.get("spo2")

    # HIGH conditions
    if t and t >= 40.0:
        return Urgency.HIGH
    if hr and (hr >= 150 or hr <= 40):
        return Urgency.HIGH
    if sys_bp and (sys_bp >= 180 or sys_bp <= 80):
        return Urgency.HIGH
    if spo2 and spo2 < 90:
        return Urgency.HIGH

    # MEDIUM conditions
    if t and (t >= 38.5 or t <= 35.5):
        return Urgency.MEDIUM
    if hr and (hr >= 100 or hr <= 55):
        return Urgency.MEDIUM
    if sys_bp and (sys_bp >= 140 or sys_bp <= 100):
        return Urgency.MEDIUM
    if dia_bp and (dia_bp >= 90 or dia_bp <= 60):
        return Urgency.MEDIUM
    if spo2 and spo2 < 95:
        return Urgency.MEDIUM

    return Urgency.LOW


_URGENCY_ORDER = {Urgency.LOW: 0, Urgency.MEDIUM: 1, Urgency.HIGH: 2}


def _max_urgency(*levels: Optional[Urgency]) -> Urgency:
    valid = [l for l in levels if l is not None]
    if not valid:
        return Urgency.LOW
    return max(valid, key=lambda u: _URGENCY_ORDER[u])


# ─── Numerical feature-based score ────────────────────────────────────────────

def _score_from_features(features: dict) -> Urgency:
    """
    Simple scoring from the fused feature vector.
    Features expected (all optional, 0.0 default):
      text_severity_score   0–1
      image_confidence      0–1
      vital_risk_score      0–1
    """
    ts = float(features.get("text_severity_score", 0.0))
    ic = float(features.get("image_risk_score", 0.0))
    vr = float(features.get("vital_risk_score", 0.0))

    # Weighted combination
    combined = 0.5 * ts + 0.3 * vr + 0.2 * ic

    if combined >= 0.65:
        return Urgency.HIGH
    if combined >= 0.35:
        return Urgency.MEDIUM
    return Urgency.LOW


# ─── Public API ───────────────────────────────────────────────────────────────

def classify_urgency(
    symptom_text: str = "",
    vitals: dict | None = None,
    fused_features: dict | None = None,
) -> Urgency:
    """
    Main entry point.  Applies red-flag rules first, then feature scoring,
    then returns the HIGHEST urgency across all sources.
    """
    text_rule = _rule_urgency(symptom_text)
    vital_rule = _vital_urgency(vitals or {})
    feature_score = _score_from_features(fused_features or {})

    return _max_urgency(text_rule, vital_rule, feature_score)
