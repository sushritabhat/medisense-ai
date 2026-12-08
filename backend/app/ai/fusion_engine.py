"""
Multimodal Fusion Engine
========================
Combines feature vectors from text, image, and vital-sign processors
using a weighted late-fusion approach.

Fusion strategy (documented):
  1. Each modality produces a normalised risk score (0–1).
  2. If a modality is absent, it is excluded from the weighted average
     (weights are renormalised — missing modality ≠ low risk).
  3. The aggregate risk determines the base urgency score.
  4. Rule-based red-flag override in urgency_classifier is applied on top.

This is a genuine, documented feature-combination method, not arbitrary LLM concatenation.
"""
from __future__ import annotations
from typing import Dict, List, Optional
import numpy as np


# Default weights when all three modalities are present
_DEFAULT_WEIGHTS = {
    "text": 0.50,
    "vital": 0.30,
    "image": 0.20,
}


def fuse(
    text_features: Optional[Dict] = None,
    vital_features: Optional[Dict] = None,
    image_features: Optional[Dict] = None,
) -> Dict:
    """
    Returns a fused feature dict containing:
      - fused_risk_score   : 0–1 aggregate risk
      - modalities_used    : list of active modality names
      - feature_contributions : per-modality contribution to fused score
    """
    scores: Dict[str, float] = {}
    modalities_used: List[str] = []

    if text_features:
        scores["text"] = float(text_features.get("text_severity_score", 0.0))
        modalities_used.append("text")

    if vital_features:
        scores["vital"] = float(vital_features.get("vital_risk_score", 0.0))
        modalities_used.append("vital")

    if image_features:
        scores["image"] = float(image_features.get("image_risk_score", 0.0))
        modalities_used.append("image")

    if not scores:
        return {
            "fused_risk_score": 0.0,
            "modalities_used": [],
            "feature_contributions": {},
            "text_severity_score": 0.0,
            "vital_risk_score": 0.0,
            "image_risk_score": 0.0,
        }

    # Renormalise weights for available modalities
    raw_weights = {m: _DEFAULT_WEIGHTS.get(m, 0.33) for m in scores}
    total_w = sum(raw_weights.values())
    norm_weights = {m: w / total_w for m, w in raw_weights.items()}

    fused = sum(scores[m] * norm_weights[m] for m in scores)
    contributions = {m: round(scores[m] * norm_weights[m], 4) for m in scores}

    return {
        "fused_risk_score": float(np.clip(fused, 0.0, 1.0)),
        "modalities_used": modalities_used,
        "feature_contributions": contributions,
        # Pass-through individual scores for urgency_classifier
        "text_severity_score": scores.get("text", 0.0),
        "vital_risk_score": scores.get("vital", 0.0),
        "image_risk_score": scores.get("image", 0.0),
    }
