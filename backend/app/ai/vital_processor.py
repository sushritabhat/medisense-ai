"""
Vital Signs Processor
=====================
Encodes vital-sign readings into a structured feature vector and
produces a rule-based interpretation with clinical context.

Clinical reference ranges used:
  Temperature  : Normal 36.1–37.2 °C
  Heart Rate   : Normal 60–100 bpm
  Systolic BP  : Normal <120 mmHg
  Diastolic BP : Normal <80 mmHg
  SpO2         : Normal ≥95%
"""
from __future__ import annotations
from typing import Dict, List, Optional, Tuple
import numpy as np


VitalReading = Optional[float | int]


def _flag_temperature(t: float) -> Tuple[str, str]:
    if t >= 40.0:
        return "critical", f"High fever ({t:.1f}°C) — potential emergency"
    if t >= 38.5:
        return "abnormal", f"Elevated temperature ({t:.1f}°C) — fever"
    if t >= 37.3:
        return "borderline", f"Slightly elevated temperature ({t:.1f}°C)"
    if t <= 35.0:
        return "critical", f"Hypothermia risk ({t:.1f}°C)"
    if t <= 36.0:
        return "borderline", f"Slightly low temperature ({t:.1f}°C)"
    return "normal", f"Normal temperature ({t:.1f}°C)"


def _flag_heart_rate(hr: int) -> Tuple[str, str]:
    if hr >= 150 or hr <= 40:
        return "critical", f"Critically abnormal heart rate ({hr} bpm)"
    if hr >= 100:
        return "abnormal", f"Tachycardia — elevated heart rate ({hr} bpm)"
    if hr <= 55:
        return "borderline", f"Bradycardia — low heart rate ({hr} bpm)"
    return "normal", f"Normal heart rate ({hr} bpm)"


def _flag_bp(sys: int, dia: int) -> Tuple[str, str]:
    if sys >= 180 or dia >= 120:
        return "critical", f"Hypertensive crisis ({sys}/{dia} mmHg)"
    if sys >= 140 or dia >= 90:
        return "abnormal", f"Hypertension Stage 2 ({sys}/{dia} mmHg)"
    if sys >= 130 or dia >= 80:
        return "borderline", f"Elevated blood pressure ({sys}/{dia} mmHg)"
    if sys <= 90 or dia <= 60:
        return "critical", f"Hypotension — low blood pressure ({sys}/{dia} mmHg)"
    if sys <= 100:
        return "borderline", f"Low-normal blood pressure ({sys}/{dia} mmHg)"
    return "normal", f"Normal blood pressure ({sys}/{dia} mmHg)"


def _flag_spo2(spo2: float) -> Tuple[str, str]:
    if spo2 < 90:
        return "critical", f"Critically low SpO2 ({spo2:.1f}%) — seek care immediately"
    if spo2 < 95:
        return "abnormal", f"Low SpO2 ({spo2:.1f}%) — reduced oxygen saturation"
    return "normal", f"Normal SpO2 ({spo2:.1f}%)"


def _risk_score_from_flag(flag: str) -> float:
    return {"critical": 1.0, "abnormal": 0.65, "borderline": 0.35, "normal": 0.0}.get(flag, 0.0)


def process_vitals(
    temperature: VitalReading = None,
    heart_rate: VitalReading = None,
    systolic_bp: VitalReading = None,
    diastolic_bp: VitalReading = None,
    spo2: VitalReading = None,
) -> Dict:
    """
    Returns:
      interpretation  — per-vital result dicts
      abnormal_flags  — list of human-readable anomaly messages
      vital_risk_score — 0–1 aggregate risk for fusion
      features        — dict for fusion engine
    """
    interpretation: Dict[str, Dict] = {}
    scores: List[float] = []
    abnormal_flags: List[str] = []

    if temperature is not None:
        flag, msg = _flag_temperature(float(temperature))
        interpretation["temperature"] = {"value": temperature, "unit": "°C",
                                          "status": flag, "message": msg}
        s = _risk_score_from_flag(flag)
        scores.append(s)
        if flag != "normal":
            abnormal_flags.append(msg)

    if heart_rate is not None:
        flag, msg = _flag_heart_rate(int(heart_rate))
        interpretation["heart_rate"] = {"value": heart_rate, "unit": "bpm",
                                         "status": flag, "message": msg}
        s = _risk_score_from_flag(flag)
        scores.append(s)
        if flag != "normal":
            abnormal_flags.append(msg)

    if systolic_bp is not None and diastolic_bp is not None:
        flag, msg = _flag_bp(int(systolic_bp), int(diastolic_bp))
        interpretation["blood_pressure"] = {
            "value": f"{systolic_bp}/{diastolic_bp}",
            "unit": "mmHg", "status": flag, "message": msg,
        }
        s = _risk_score_from_flag(flag)
        scores.append(s)
        if flag != "normal":
            abnormal_flags.append(msg)

    if spo2 is not None:
        flag, msg = _flag_spo2(float(spo2))
        interpretation["spo2"] = {"value": spo2, "unit": "%",
                                   "status": flag, "message": msg}
        s = _risk_score_from_flag(flag)
        scores.append(s)
        if flag != "normal":
            abnormal_flags.append(msg)

    vital_risk_score = float(np.max(scores)) if scores else 0.0  # worst vital dominates
    features = {
        "vital_risk_score": vital_risk_score,
        "vitals_provided": min(len(scores) / 4.0, 1.0),
    }

    return {
        "interpretation": interpretation,
        "abnormal_flags": abnormal_flags,
        "vital_risk_score": vital_risk_score,
        "features": features,
    }
