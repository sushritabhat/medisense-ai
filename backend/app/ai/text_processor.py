"""
Text Processor  — Enhanced
===========================
Processes free-text symptom descriptions.
Uses an expanded symptom KB with:
  - Multi-word and partial phrase matching
  - Common disease name recognition (acne, psoriasis, dengue, etc.)
  - Auto severity scoring (no user input needed)
  - Rich condition → disease mapping
"""
from __future__ import annotations
import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import numpy as np

# ─── Expanded Symptom / Disease Knowledge Base ───────────────────────────────
# Format: keyword_phrase → (Condition Label, severity_weight 0-1)
SYMPTOM_KB: Dict[str, Tuple[str, float]] = {

    # ── Emergency / Red flag ──────────────────────────────────────
    "chest pain": ("Cardiovascular Emergency", 1.0),
    "chest tightness": ("Cardiovascular Concern", 0.9),
    "heart attack": ("Cardiovascular Emergency", 1.0),
    "cardiac arrest": ("Cardiovascular Emergency", 1.0),
    "stroke": ("Neurological Emergency", 1.0),
    "seizure": ("Neurological Emergency", 1.0),
    "convulsion": ("Neurological Emergency", 1.0),
    "unconscious": ("Emergency — Loss of Consciousness", 1.0),
    "fainted": ("Emergency — Loss of Consciousness", 0.95),
    "can't breathe": ("Respiratory Emergency", 1.0),
    "cannot breathe": ("Respiratory Emergency", 1.0),
    "stopped breathing": ("Respiratory Emergency", 1.0),
    "severe bleeding": ("Trauma / Haemorrhage Emergency", 1.0),
    "heavy bleeding": ("Trauma / Haemorrhage Emergency", 0.95),
    "overdose": ("Toxicological Emergency", 1.0),
    "poisoning": ("Toxicological Emergency", 1.0),
    "anaphylaxis": ("Severe Allergic Reaction — Emergency", 1.0),
    "throat swelling": ("Severe Allergic Reaction — Emergency", 0.95),
    "suicidal": ("Mental Health Emergency", 1.0),

    # ── Respiratory ───────────────────────────────────────────────
    "shortness of breath": ("Respiratory Condition", 0.85),
    "difficulty breathing": ("Respiratory Condition", 0.85),
    "breathlessness": ("Respiratory Condition", 0.8),
    "wheezing": ("Asthma / Respiratory Condition", 0.75),
    "coughing blood": ("Serious Respiratory Concern", 0.9),
    "cough": ("Upper Respiratory Infection", 0.5),
    "dry cough": ("Upper Respiratory Infection / COVID-19", 0.6),
    "wet cough": ("Respiratory Infection", 0.55),
    "persistent cough": ("Chronic Respiratory Condition", 0.65),
    "runny nose": ("Upper Respiratory Infection / Rhinitis", 0.35),
    "stuffy nose": ("Upper Respiratory Infection / Sinusitis", 0.35),
    "nasal congestion": ("Sinusitis / Allergic Rhinitis", 0.4),
    "sore throat": ("Pharyngitis / Tonsillitis", 0.5),
    "strep throat": ("Streptococcal Pharyngitis", 0.65),
    "pneumonia": ("Pneumonia", 0.85),
    "asthma": ("Asthma", 0.7),
    "bronchitis": ("Bronchitis", 0.65),
    "sinusitis": ("Sinusitis", 0.5),
    "tuberculosis": ("Tuberculosis", 0.9),
    "tb": ("Tuberculosis", 0.9),
    "covid": ("COVID-19 / Viral Infection", 0.75),
    "corona": ("COVID-19 / Viral Infection", 0.75),

    # ── Cardiovascular ────────────────────────────────────────────
    "palpitations": ("Cardiac Arrhythmia Concern", 0.75),
    "racing heart": ("Tachycardia Concern", 0.7),
    "rapid heartbeat": ("Tachycardia Concern", 0.7),
    "irregular heartbeat": ("Cardiac Arrhythmia", 0.75),
    "high blood pressure": ("Hypertension", 0.65),
    "hypertension": ("Hypertension", 0.65),
    "low blood pressure": ("Hypotension", 0.6),
    "hypotension": ("Hypotension", 0.6),
    "heart failure": ("Cardiac Failure", 0.95),
    "angina": ("Angina / Coronary Artery Disease", 0.85),

    # ── Neurological ──────────────────────────────────────────────
    "severe headache": ("Serious Neurological Concern", 0.85),
    "sudden headache": ("Serious Neurological Concern — Rule out Subarachnoid Haemorrhage", 0.9),
    "headache": ("Headache / Migraine", 0.45),
    "migraine": ("Migraine", 0.65),
    "dizziness": ("Vertigo / Cardiovascular Symptom", 0.55),
    "vertigo": ("Benign Paroxysmal Positional Vertigo (BPPV)", 0.6),
    "confusion": ("Serious Neurological Concern", 0.85),
    "memory loss": ("Cognitive Concern / Dementia", 0.7),
    "numbness": ("Neurological / Vascular Concern", 0.6),
    "tingling": ("Neuropathy / Nerve Compression", 0.5),
    "fainting": ("Syncope — Requires Evaluation", 0.75),
    "blurred vision": ("Visual Disturbance — Requires Evaluation", 0.65),
    "double vision": ("Neurological / Ophthalmological Concern", 0.75),
    "slurred speech": ("Stroke / Neurological Emergency", 0.95),
    "facial drooping": ("Stroke — FAST Sign", 1.0),
    "weakness on one side": ("Stroke / TIA", 0.95),
    "meningitis": ("Meningitis", 0.95),
    "neck stiffness": ("Meningitis / Serious Infection", 0.8),

    # ── Gastrointestinal ──────────────────────────────────────────
    "abdominal pain": ("Gastrointestinal Condition", 0.6),
    "stomach pain": ("Gastrointestinal Condition", 0.55),
    "stomach ache": ("Gastrointestinal Condition", 0.5),
    "severe abdominal pain": ("Serious Abdominal Condition — Appendicitis / Obstruction", 0.9),
    "nausea": ("Nausea — Gastrointestinal / Systemic", 0.4),
    "vomiting": ("Vomiting — Gastrointestinal Concern", 0.6),
    "vomiting blood": ("Serious GI Bleeding — Emergency", 0.95),
    "diarrhea": ("Gastroenteritis / Diarrhoea", 0.55),
    "bloody stool": ("Lower GI Bleeding — Requires Evaluation", 0.85),
    "constipation": ("Constipation / Bowel Disorder", 0.35),
    "bloating": ("Bloating / IBS / Digestive Disorder", 0.3),
    "heartburn": ("Gastro-oesophageal Reflux Disease (GERD)", 0.4),
    "acid reflux": ("GERD", 0.4),
    "indigestion": ("Dyspepsia / GERD", 0.35),
    "appendicitis": ("Appendicitis", 0.9),
    "gastritis": ("Gastritis", 0.55),
    "peptic ulcer": ("Peptic Ulcer Disease", 0.65),
    "food poisoning": ("Food Poisoning / Gastroenteritis", 0.65),
    "irritable bowel": ("Irritable Bowel Syndrome (IBS)", 0.5),
    "ibs": ("Irritable Bowel Syndrome (IBS)", 0.5),
    "crohn": ("Crohn's Disease / Inflammatory Bowel Disease", 0.75),
    "colitis": ("Colitis / Inflammatory Bowel Disease", 0.75),
    "jaundice": ("Liver Disease / Hepatitis", 0.75),
    "yellow skin": ("Jaundice — Liver Concern", 0.75),
    "yellow eyes": ("Jaundice — Liver Concern", 0.75),
    "hepatitis": ("Hepatitis", 0.8),

    # ── Fever / Infection ─────────────────────────────────────────
    "high fever": ("Serious Infection / Inflammatory Condition", 0.75),
    "fever": ("Infection / Inflammatory Condition", 0.6),
    "low grade fever": ("Mild Infection / Systemic Condition", 0.45),
    "chills": ("Infection / Febrile Illness", 0.55),
    "night sweats": ("Infection / Autoimmune / Oncological Concern", 0.65),
    "fatigue": ("General / Systemic Symptom", 0.35),
    "tiredness": ("General / Systemic Symptom", 0.3),
    "weakness": ("General / Systemic Symptom", 0.5),
    "malaise": ("General / Systemic Symptom", 0.4),
    "dengue": ("Dengue Fever", 0.8),
    "malaria": ("Malaria", 0.85),
    "typhoid": ("Typhoid Fever", 0.8),
    "flu": ("Influenza", 0.6),
    "influenza": ("Influenza", 0.6),
    "viral fever": ("Viral Febrile Illness", 0.65),
    "swollen lymph nodes": ("Lymphadenopathy — Infection / Autoimmune Concern", 0.65),
    "swollen glands": ("Lymphadenopathy — Infection Concern", 0.6),

    # ── Musculoskeletal ───────────────────────────────────────────
    "joint pain": ("Arthritis / Musculoskeletal Condition", 0.5),
    "joint swelling": ("Arthritis / Inflammatory Condition", 0.6),
    "back pain": ("Back Pain / Musculoskeletal Condition", 0.45),
    "lower back pain": ("Lumbar Spine / Musculoskeletal Condition", 0.5),
    "muscle pain": ("Myalgia / Musculoskeletal Condition", 0.4),
    "muscle cramps": ("Muscle Cramps / Electrolyte Imbalance", 0.4),
    "arthritis": ("Arthritis", 0.6),
    "rheumatoid": ("Rheumatoid Arthritis", 0.65),
    "gout": ("Gout", 0.6),
    "fibromyalgia": ("Fibromyalgia", 0.65),
    "sciatica": ("Sciatica / Nerve Compression", 0.55),
    "fracture": ("Bone Fracture — Requires Imaging", 0.75),
    "sprain": ("Sprain / Soft Tissue Injury", 0.4),

    # ── Dermatological / Skin ─────────────────────────────────────
    "skin rash": ("Dermatological Condition / Rash", 0.55),
    "rash": ("Dermatological Condition / Rash", 0.5),
    "hives": ("Urticaria / Allergic Reaction", 0.6),
    "urticaria": ("Urticaria / Allergic Reaction", 0.6),
    "itching": ("Pruritus — Dermatological / Allergic", 0.4),
    "itchy skin": ("Pruritus — Dermatological / Allergic", 0.45),
    "acne": ("Acne Vulgaris", 0.3),
    "pimples": ("Acne Vulgaris", 0.3),
    "psoriasis": ("Psoriasis", 0.6),
    "eczema": ("Eczema / Atopic Dermatitis", 0.55),
    "dermatitis": ("Dermatitis", 0.55),
    "ringworm": ("Tinea / Fungal Skin Infection", 0.5),
    "fungal infection": ("Fungal Skin Infection", 0.5),
    "athlete's foot": ("Tinea Pedis / Fungal Infection", 0.4),
    "chickenpox": ("Varicella / Chickenpox", 0.65),
    "shingles": ("Herpes Zoster / Shingles", 0.7),
    "vitiligo": ("Vitiligo — Autoimmune Skin Condition", 0.4),
    "melasma": ("Melasma / Hyperpigmentation", 0.3),
    "skin lesion": ("Dermatological Lesion — Requires Evaluation", 0.65),
    "mole": ("Melanocytic Lesion — Monitor / Dermatologist Review", 0.5),
    "wart": ("Viral Wart (HPV)", 0.3),
    "abscess": ("Skin Abscess / Infection", 0.65),
    "boil": ("Furuncle / Skin Infection", 0.6),
    "swelling": ("Inflammatory / Oedema / Allergic Reaction", 0.55),
    "redness": ("Inflammation / Erythema", 0.45),
    "blisters": ("Blistering Condition — Requires Evaluation", 0.6),
    "burning skin": ("Dermatological / Neuropathic Symptom", 0.5),

    # ── Urological / Renal ────────────────────────────────────────
    "burning urination": ("Urinary Tract Infection (UTI)", 0.65),
    "painful urination": ("Urinary Tract Infection (UTI)", 0.65),
    "frequent urination": ("UTI / Diabetes / Prostate Concern", 0.55),
    "blood in urine": ("Haematuria — Requires Urgent Evaluation", 0.85),
    "kidney pain": ("Renal Colic / Kidney Stone / Pyelonephritis", 0.75),
    "kidney stone": ("Nephrolithiasis / Kidney Stone", 0.75),
    "uti": ("Urinary Tract Infection (UTI)", 0.65),
    "bladder infection": ("Cystitis / UTI", 0.65),

    # ── Endocrine / Metabolic ─────────────────────────────────────
    "diabetes": ("Diabetes Mellitus", 0.65),
    "high blood sugar": ("Hyperglycaemia / Diabetes", 0.7),
    "low blood sugar": ("Hypoglycaemia", 0.75),
    "hypoglycemia": ("Hypoglycaemia", 0.75),
    "hyperglycemia": ("Hyperglycaemia / Diabetes", 0.7),
    "thyroid": ("Thyroid Disorder", 0.6),
    "hypothyroid": ("Hypothyroidism", 0.6),
    "hyperthyroid": ("Hyperthyroidism", 0.65),
    "weight gain": ("Metabolic / Endocrine Concern", 0.3),
    "weight loss": ("Weight Loss — Systemic / Oncological Concern", 0.6),
    "unexplained weight loss": ("Weight Loss — Serious Concern", 0.75),
    "excessive thirst": ("Polydipsia — Diabetes Concern", 0.65),
    "excessive hunger": ("Polyphagia — Diabetes / Metabolic Concern", 0.5),

    # ── Reproductive / Gynaecological ────────────────────────────
    "menstrual pain": ("Dysmenorrhoea / Gynaecological Condition", 0.5),
    "irregular periods": ("Menstrual Irregularity — Hormonal Concern", 0.5),
    "heavy periods": ("Menorrhagia — Requires Evaluation", 0.65),
    "pelvic pain": ("Pelvic Condition — Requires Evaluation", 0.65),
    "vaginal discharge": ("Gynaecological Infection / Concern", 0.6),
    "breast lump": ("Breast Lump — Requires Urgent Evaluation", 0.85),

    # ── Mental Health ─────────────────────────────────────────────
    "anxiety": ("Anxiety Disorder", 0.5),
    "panic attack": ("Panic Disorder", 0.65),
    "depression": ("Depressive Disorder", 0.6),
    "insomnia": ("Insomnia / Sleep Disorder", 0.4),
    "sleep problem": ("Sleep Disorder", 0.4),
    "stress": ("Stress / Mental Health Concern", 0.4),
    "mood swings": ("Mood Disorder — Requires Evaluation", 0.5),
    "bipolar": ("Bipolar Disorder", 0.7),
    "schizophrenia": ("Schizophrenia / Psychotic Disorder", 0.75),
    "ptsd": ("Post-Traumatic Stress Disorder (PTSD)", 0.65),
    "ocd": ("Obsessive-Compulsive Disorder (OCD)", 0.55),
    "eating disorder": ("Eating Disorder", 0.65),
    "anorexia": ("Anorexia Nervosa", 0.75),
    "bulimia": ("Bulimia Nervosa", 0.65),

    # ── Ophthalmological ─────────────────────────────────────────
    "eye pain": ("Ophthalmological Condition — Requires Evaluation", 0.6),
    "red eye": ("Conjunctivitis / Eye Infection", 0.5),
    "conjunctivitis": ("Conjunctivitis / Pink Eye", 0.5),
    "vision loss": ("Visual Impairment — Urgent Evaluation Needed", 0.85),
    "cataract": ("Cataract", 0.5),
    "glaucoma": ("Glaucoma — Requires Ophthalmologist", 0.75),

    # ── ENT ───────────────────────────────────────────────────────
    "ear pain": ("Otitis / Ear Infection", 0.55),
    "hearing loss": ("Hearing Impairment — Requires ENT Evaluation", 0.65),
    "tinnitus": ("Tinnitus", 0.5),
    "nosebleed": ("Epistaxis — Usually Minor", 0.4),
    "loss of smell": ("Anosmia — Viral / Neurological Concern", 0.55),
    "loss of taste": ("Dysgeusia — Viral / Neurological Concern", 0.5),

    # ── Oncological flags ─────────────────────────────────────────
    "lump": ("Lump / Mass — Requires Urgent Evaluation", 0.8),
    "tumor": ("Tumour / Mass — Requires Evaluation", 0.85),
    "cancer": ("Oncological Concern — Requires Evaluation", 0.9),
    "swollen lymph": ("Lymphadenopathy — Oncological / Infection Concern", 0.75),
}


def _normalise(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_symptoms(text: str) -> List[str]:
    """Return list of matched symptom keywords present in text (longest match first)."""
    norm = _normalise(text)
    # Sort by length descending so multi-word phrases matched before single words
    found = []
    seen_positions = set()
    for kw in sorted(SYMPTOM_KB.keys(), key=len, reverse=True):
        idx = norm.find(kw)
        if idx != -1:
            # Avoid duplicate overlapping matches
            positions = set(range(idx, idx + len(kw)))
            if not positions.intersection(seen_positions):
                found.append(kw)
                seen_positions.update(positions)
    return found


def auto_compute_severity(text: str) -> int:
    """
    Auto-compute severity 1–10 from symptom text.
    Returns integer — no user input.
    """
    norm = _normalise(text)
    matched_weights = []
    for kw, (_, weight) in SYMPTOM_KB.items():
        if kw in norm:
            matched_weights.append(weight)

    if not matched_weights:
        # Look for severity language
        if any(w in norm for w in ["severe", "extreme", "unbearable", "worst", "terrible", "excruciating"]):
            return 8
        if any(w in norm for w in ["moderate", "significant", "bad"]):
            return 5
        return 3  # mild / unspecified

    max_w = max(matched_weights)
    # Map 0.0–1.0 weight → 1–10 severity
    raw = max_w * 10
    # Modifier words
    if any(w in norm for w in ["severe", "extreme", "unbearable", "worst", "excruciating"]):
        raw = min(raw + 2, 10)
    elif any(w in norm for w in ["mild", "slight", "little", "minor"]):
        raw = max(raw - 2, 1)
    return max(1, min(10, round(raw)))


def compute_severity_score(text: str) -> float:
    """Return 0–1 severity score (auto-computed, no user input)."""
    sev = auto_compute_severity(text)
    return (sev - 1) / 9.0


def get_possible_conditions(symptoms: List[str]) -> List[str]:
    """Return unique condition categories for matched symptoms (top 5)."""
    seen = set()
    conditions = []
    # Sort by severity weight so most serious conditions listed first
    symptoms_sorted = sorted(
        symptoms,
        key=lambda s: SYMPTOM_KB.get(s, ("", 0.0))[1],
        reverse=True
    )
    for s in symptoms_sorted:
        cat, _ = SYMPTOM_KB.get(s, ("General Health Symptom", 0.3))
        if cat not in seen:
            seen.add(cat)
            conditions.append(cat)
        if len(conditions) >= 5:
            break
    return conditions or ["General Health Symptom — Consult a Doctor"]


def build_feature_vector(text: str) -> Dict[str, float]:
    """Return feature dict for fusion engine (auto-severity)."""
    symptoms = extract_symptoms(text)
    score = compute_severity_score(text)
    return {
        "text_severity_score": score,
        "symptom_count": min(len(symptoms) / 5.0, 1.0),
        "matched_emergency": float(any(SYMPTOM_KB.get(s, (None, 0))[1] >= 0.9
                                       for s in symptoms)),
    }


_ML_MODEL_CACHE: Optional[Dict] = None


def _load_ml_model() -> Optional[Dict]:
    global _ML_MODEL_CACHE
    if _ML_MODEL_CACHE is not None:
        return _ML_MODEL_CACHE
    model_path = Path(__file__).resolve().parent / "models" / "symptom_model.json"
    if not model_path.exists():
        return None
    data = json.loads(model_path.read_text(encoding="utf-8"))
    data["_idf"] = np.array(data["idf"], dtype=np.float64)
    data["_coef"] = np.array(data["coef"], dtype=np.float64)
    data["_intercept"] = np.array(data["intercept"], dtype=np.float64)
    _ML_MODEL_CACHE = data
    return _ML_MODEL_CACHE


def predict_ml_conditions(text: str, top_k: int = 3, min_prob: float = 0.15) -> List[Tuple[str, float]]:
    """Run pure-NumPy TF-IDF (1-2 ngram) + LogisticRegression inference."""
    model = _load_ml_model()
    if not model or not text.strip():
        return []

    tokens = re.findall(r"(?u)\b\w\w+\b", text.lower())
    if not tokens:
        return []

    ngrams = list(tokens) + [f"{tokens[i]} {tokens[i + 1]}" for i in range(len(tokens) - 1)]
    vocab = model["vocab"]
    counts: Dict[int, int] = {}
    for ng in ngrams:
        idx = vocab.get(ng)
        if idx is not None:
            counts[idx] = counts.get(idx, 0) + 1

    if not counts:
        return []

    vec = np.zeros(len(model["_idf"]), dtype=np.float64)
    for idx, tf in counts.items():
        vec[idx] = (1.0 + np.log(tf)) * model["_idf"][idx]

    norm = np.linalg.norm(vec)
    if norm > 0:
        vec /= norm

    logits = model["_coef"] @ vec + model["_intercept"]
    logits -= np.max(logits)
    probs = np.exp(logits)
    probs /= np.sum(probs)

    top_indices = np.argsort(probs)[::-1][:top_k]
    return [
        (model["classes"][i], round(float(probs[i]), 3))
        for i in top_indices
        if probs[i] >= min_prob
    ]


def process_symptoms(text: str, severity_input: int | None = None) -> Dict:
    """Main entry point. Combines trained TF-IDF ML model + KB matches. severity_input is ignored."""
    symptoms = extract_symptoms(text)
    kb_conditions = get_possible_conditions(symptoms)
    ml_preds = predict_ml_conditions(text)

    # Merge ML predictions (top confidence first) with KB conditions, deduplicating
    merged: List[str] = []
    seen = set()
    for cond, _prob in ml_preds:
        if cond not in seen:
            seen.add(cond)
            merged.append(cond)
    for cond in kb_conditions:
        if cond.startswith("General Health Symptom") and merged:
            continue
        if cond not in seen:
            seen.add(cond)
            merged.append(cond)
        if len(merged) >= 5:
            break

    score = compute_severity_score(text)
    auto_sev = auto_compute_severity(text)
    features = build_feature_vector(text)
    return {
        "matched_symptoms": symptoms,
        "possible_conditions": merged or kb_conditions,
        "ml_predictions": ml_preds,
        "severity_score": score,
        "auto_severity": auto_sev,
        "features": features,
    }
