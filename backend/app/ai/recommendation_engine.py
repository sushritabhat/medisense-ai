"""
Recommendation + Precaution Engine
====================================
Generates urgency-stratified recommendations AND detailed precaution measures
based on detected conditions.
"""
from __future__ import annotations
from typing import Dict, List


_LOW_RECS = [
    "Monitor your symptoms and note any changes in intensity or new symptoms.",
    "Stay well hydrated — drink at least 8–10 glasses of water daily.",
    "Get adequate rest and avoid overexertion.",
    "Maintain a nutritious diet rich in fruits, vegetables, and whole grains.",
    "If symptoms persist beyond 3–5 days, schedule a routine GP appointment.",
    "Keep a symptom diary to share with your healthcare provider if needed.",
]

_MEDIUM_RECS = [
    "Schedule an appointment with your healthcare provider within the next 24–48 hours.",
    "Monitor your symptoms closely for any worsening signs.",
    "Rest adequately and avoid strenuous activities until evaluated.",
    "Stay well hydrated, especially if you have fever, nausea, or vomiting.",
    "If symptoms worsen significantly, seek urgent care immediately.",
    "Do not self-medicate with prescription drugs without professional advice.",
    "Take over-the-counter symptom relief only as directed on the packaging.",
]

_HIGH_RECS = [
    "⚠️ Seek IMMEDIATE medical attention — go to the nearest Emergency Department NOW.",
    "Call emergency services (112 / 911 / 108) if you cannot travel safely.",
    "Do not drive yourself — call an ambulance or have someone take you.",
    "Stay calm, rest in a comfortable position, and have someone stay with you.",
    "Do not eat or drink anything until evaluated by medical staff.",
    "Bring a list of any current medications to the emergency department.",
]

_WHEN_LOW = (
    "Seek professional medical advice if symptoms worsen, persist beyond 7 days, "
    "or new concerning symptoms appear."
)
_WHEN_MEDIUM = (
    "Seek professional medical care within 24–48 hours. Go to urgent care or the "
    "emergency department immediately if you develop chest pain, difficulty breathing, "
    "loss of consciousness, or rapid worsening of symptoms."
)
_WHEN_HIGH = (
    "Seek IMMEDIATE emergency medical care. Call emergency services or go to the "
    "nearest Emergency Department NOW. Do not wait."
)


# ─── Condition-specific precautions ──────────────────────────────────────────
# Keyed by partial condition string match
CONDITION_PRECAUTIONS: Dict[str, Dict[str, List[str]]] = {

    "cardiovascular": {
        "precautions": [
            "Avoid caffeine, alcohol, and strenuous physical activity immediately.",
            "If prescribed, take nitroglycerin as directed — do not delay.",
            "Chew an aspirin (325 mg) ONLY if directed to by emergency services.",
            "Loosen any tight clothing around your chest and neck.",
            "Do not lie flat — stay in a semi-upright position if comfortable.",
        ],
        "lifestyle": [
            "Long-term: reduce salt intake to less than 5g per day.",
            "Exercise regularly — 30 min brisk walking 5 days a week.",
            "Stop smoking — it is the single biggest cardiac risk factor.",
            "Maintain a heart-healthy diet (Mediterranean diet recommended).",
            "Monitor blood pressure regularly at home.",
        ]
    },

    "respiratory": {
        "precautions": [
            "Sit upright — do not lie flat as this worsens breathlessness.",
            "Use prescribed inhalers or nebulisers as directed.",
            "Breathe through pursed lips to slow breathing if anxious.",
            "Move to fresh air if in a smoky or dusty environment.",
            "Avoid known allergens and irritants (dust, smoke, pollen).",
        ],
        "lifestyle": [
            "Do not smoke — seek cessation support if needed.",
            "Vaccinate against influenza and pneumococcus annually.",
            "Keep your living environment clean and dust-free.",
            "Exercise to improve lung capacity (swimming, walking).",
        ]
    },

    "dermatological": {
        "precautions": [
            "Do NOT scratch — scratching breaks the skin barrier and risks infection.",
            "Keep the affected area clean and gently pat dry.",
            "Apply a cold compress to reduce itching and inflammation.",
            "Avoid harsh soaps, perfumed products, and synthetic fabrics on the area.",
            "Do not pop blisters or squeeze lesions — this spreads infection.",
            "Cover open lesions loosely with a clean non-stick dressing.",
            "Consult a dermatologist promptly for any rapidly changing or bleeding lesion.",
        ],
        "lifestyle": [
            "Use SPF 30+ sunscreen daily on exposed skin.",
            "Wear loose, breathable, cotton clothing.",
            "Stay hydrated — good skin hydration supports barrier function.",
            "Avoid known allergens and irritants (nickel, latex, certain cosmetics).",
            "Monitor moles using the ABCDE rule: Asymmetry, Border, Colour, Diameter, Evolution.",
        ]
    },

    "melanoma": {
        "precautions": [
            "🚨 This finding requires urgent dermatologist evaluation — do not delay.",
            "Do NOT attempt to remove or treat the lesion yourself.",
            "Photograph the lesion with a ruler for reference and monitoring.",
            "Avoid sun exposure on the area — cover with clothing.",
            "Book an urgent dermatology appointment or visit a skin cancer clinic.",
        ],
        "lifestyle": [
            "Apply broad-spectrum SPF 50+ sunscreen every 2 hours outdoors.",
            "Avoid tanning beds completely — they significantly increase melanoma risk.",
            "Wear wide-brimmed hats and UV-protective clothing.",
            "Perform monthly self-skin checks in good lighting.",
            "Annual full-body skin checks by a dermatologist are recommended.",
        ]
    },

    "neurological": {
        "precautions": [
            "Rest in a quiet, dark room if you have a severe headache.",
            "Do not drive or operate machinery if dizzy or confused.",
            "Avoid bright screens, loud noises, and alcohol.",
            "If headache is sudden/severe ('thunderclap'), seek emergency care immediately.",
            "Note the time of onset of any new neurological symptoms.",
        ],
        "lifestyle": [
            "Stay well hydrated — dehydration is a common headache trigger.",
            "Maintain regular sleep patterns — both too much and too little worsen migraines.",
            "Identify and avoid personal migraine triggers (certain foods, stress, etc.).",
            "Practice stress management: meditation, yoga, breathing exercises.",
        ]
    },

    "gastrointestinal": {
        "precautions": [
            "Avoid solid food temporarily — start with clear fluids (water, broth, electrolytes).",
            "Take small frequent sips if vomiting to prevent dehydration.",
            "Avoid dairy, spicy, fatty, and high-fibre foods until symptoms settle.",
            "BRAT diet recommended: Bananas, Rice, Applesauce, Toast.",
            "Seek care immediately for severe abdominal pain, blood in stool, or inability to keep fluids down.",
        ],
        "lifestyle": [
            "Eat smaller, more frequent meals rather than large meals.",
            "Avoid alcohol, NSAIDs, and spicy foods to protect the gastric lining.",
            "Maintain good hand hygiene before meals and after the toilet.",
            "Stay well hydrated throughout the day.",
        ]
    },

    "infection": {
        "precautions": [
            "Rest at home and avoid contact with others to prevent spread.",
            "Cover coughs and sneezes with a tissue or your elbow.",
            "Wash hands frequently with soap and water for at least 20 seconds.",
            "Stay well hydrated to support immune function.",
            "If prescribed antibiotics, complete the full course even if you feel better.",
            "Do not share personal items (towels, utensils) with others.",
        ],
        "lifestyle": [
            "Vaccinate against preventable infections (influenza, hepatitis, etc.).",
            "Support immunity: adequate sleep, nutrition, exercise, and stress management.",
            "Avoid overcrowded areas during outbreak seasons.",
        ]
    },

    "diabetes": {
        "precautions": [
            "Monitor blood glucose levels as directed by your healthcare provider.",
            "If hypoglycaemic (low blood sugar): consume 15g fast-acting carbohydrate (glucose gel, juice, or regular soda).",
            "Carry glucose tablets or snacks at all times if on insulin.",
            "Do not skip meals — irregular meal timing destabilises blood sugar.",
            "Check feet daily for cuts, sores, or changes in skin.",
        ],
        "lifestyle": [
            "Follow a low-glycaemic, balanced diet — consult a dietitian.",
            "Exercise regularly — 30 minutes of moderate activity 5 days a week.",
            "Monitor HbA1c (glycated haemoglobin) every 3 months.",
            "Avoid smoking — it dramatically increases diabetic complications.",
            "Have annual eye, kidney, and foot checks.",
        ]
    },

    "musculoskeletal": {
        "precautions": [
            "Rest the affected area — avoid activities that worsen the pain.",
            "Apply ice for the first 48 hours (20 min on, 20 min off) to reduce swelling.",
            "After 48 hours, switch to warm compress to relax muscles.",
            "Elevate the affected limb if swollen.",
            "Use OTC pain relief (paracetamol, ibuprofen) as directed.",
            "Seek care if you cannot weight-bear, or suspect a fracture.",
        ],
        "lifestyle": [
            "Maintain a healthy weight to reduce joint stress.",
            "Exercise regularly — strengthen muscles around affected joints.",
            "Avoid repetitive strain — use ergonomic equipment at work.",
            "Calcium and Vitamin D are essential for bone health.",
            "Physiotherapy may be beneficial for chronic joint or back conditions.",
        ]
    },

    "mental health": {
        "precautions": [
            "Reach out to someone you trust — do not isolate yourself.",
            "If in crisis or having thoughts of self-harm: call a crisis line immediately.",
            "India: iCall 9152987821 | Vandrevala Foundation 1860-2662-345 | Sumaitri 011-23389090",
            "Avoid alcohol and recreational drugs — they worsen mental health symptoms.",
            "Stick to a daily routine — regular sleep and meal times help stabilise mood.",
        ],
        "lifestyle": [
            "Seek professional help: a psychologist, psychiatrist, or counsellor.",
            "Physical activity has proven antidepressant effects — walk daily.",
            "Practice mindfulness, meditation, or breathing exercises.",
            "Maintain social connections — isolation worsens mental health.",
            "If prescribed medication, do not stop abruptly without medical guidance.",
        ]
    },

    "urinary": {
        "precautions": [
            "Drink plenty of water (2–3 litres/day) to flush the urinary tract.",
            "Urinate frequently — do not 'hold it' as this allows bacteria to multiply.",
            "Avoid caffeine, alcohol, and spicy foods which irritate the bladder.",
            "Complete the full antibiotic course if prescribed for UTI.",
            "Seek immediate care for kidney pain, high fever, or blood in urine.",
        ],
        "lifestyle": [
            "Women: wipe front to back after using the toilet.",
            "Urinate after sexual activity to reduce UTI risk.",
            "Wear breathable cotton underwear — avoid tight synthetic clothing.",
            "Cranberry products may help prevent recurrent UTIs (evidence limited).",
        ]
    },

    "renal": {
        "precautions": [
            "Drink large amounts of water to help pass kidney stones (unless advised otherwise).",
            "Pain relief: paracetamol or prescribed NSAIDs as directed.",
            "Strain urine through a fine mesh to catch stones for analysis.",
            "Seek emergency care for fever with kidney pain — may indicate infection.",
        ],
        "lifestyle": [
            "Drink at least 2.5–3 litres of water daily to prevent stone formation.",
            "Reduce salt and animal protein intake.",
            "Avoid excessive oxalate-rich foods (spinach, nuts, chocolate) if prone to stones.",
        ]
    },
}


def _get_precautions_for_conditions(conditions: List[str]) -> Dict[str, List[str]]:
    """Match conditions to precaution blocks."""
    all_precautions: List[str] = []
    all_lifestyle: List[str] = []

    condition_text = " ".join(conditions).lower()

    # Map keywords to precaution blocks
    keyword_map = {
        "cardiovascular": ["cardiovascular", "cardiac", "heart", "angina", "arrhythmia",
                           "hypertension", "hypotension", "coronary"],
        "respiratory": ["respiratory", "asthma", "bronchitis", "pneumonia", "copd",
                        "breathing", "cough", "wheez", "tuberculosis"],
        "melanoma": ["melanoma", "basal cell", "carcinoma", "actinic"],
        "dermatological": ["dermatolog", "skin", "rash", "eczema", "psoriasis", "acne",
                           "fungal", "tinea", "urticaria", "hives", "blistering", "lesion",
                           "nevus", "mole", "rosacea", "dermatitis"],
        "neurological": ["neurolog", "headache", "migraine", "stroke", "seizure",
                         "dizziness", "vertigo", "numbness", "vision", "memory"],
        "gastrointestinal": ["gastrointestinal", "abdominal", "stomach", "nausea", "vomiting",
                             "diarrhea", "gastritis", "ulcer", "ibs", "bowel", "liver",
                             "hepatitis", "jaundice"],
        "infection": ["infection", "fever", "dengue", "malaria", "typhoid", "influenza",
                      "viral", "bacterial", "covid", "streptococcal"],
        "diabetes": ["diabetes", "glucose", "hyperglycaemia", "hypoglycaemia", "insulin"],
        "musculoskeletal": ["musculoskeletal", "joint", "arthritis", "back pain", "muscle",
                            "fracture", "sprain", "sciatica", "fibromyalgia", "gout"],
        "mental health": ["mental health", "anxiety", "depression", "panic", "bipolar",
                          "ptsd", "ocd", "insomnia", "stress", "mood"],
        "urinary": ["urinary", "uti", "cystitis", "bladder", "urination"],
        "renal": ["renal", "kidney"],
    }

    matched_keys = set()
    for key, keywords in keyword_map.items():
        if any(kw in condition_text for kw in keywords):
            matched_keys.add(key)

    # Collect from matched blocks (avoid duplicates)
    seen_p = set()
    seen_l = set()
    for key in matched_keys:
        block = CONDITION_PRECAUTIONS.get(key, {})
        for p in block.get("precautions", []):
            if p not in seen_p:
                seen_p.add(p)
                all_precautions.append(p)
        for l in block.get("lifestyle", []):
            if l not in seen_l:
                seen_l.add(l)
                all_lifestyle.append(l)

    if not all_precautions:
        all_precautions = [
            "Rest and avoid strenuous activities until evaluated.",
            "Stay well hydrated — drink adequate water throughout the day.",
            "Take only OTC medications as labelled — do not self-prescribe.",
            "Consult your doctor or pharmacist for specific guidance.",
        ]
    if not all_lifestyle:
        all_lifestyle = [
            "Maintain a balanced diet and regular sleep schedule.",
            "Exercise moderately as tolerated.",
            "Avoid alcohol and smoking.",
            "Schedule a check-up with your healthcare provider.",
        ]

    return {"precautions": all_precautions[:6], "lifestyle_tips": all_lifestyle[:5]}


def generate_recommendations(urgency: str, conditions: List[str] | None = None) -> Dict:
    urgency = urgency.upper()

    if urgency == "HIGH":
        base = _HIGH_RECS.copy()
        when = _WHEN_HIGH
    elif urgency == "MEDIUM":
        base = _MEDIUM_RECS.copy()
        when = _WHEN_MEDIUM
    else:
        base = _LOW_RECS.copy()
        when = _WHEN_LOW

    # Get condition-specific precautions
    precaution_data = _get_precautions_for_conditions(conditions or [])

    return {
        "recommendations": base,
        "when_to_seek_care": when,
        "precautions": precaution_data["precautions"],
        "lifestyle_tips": precaution_data["lifestyle_tips"],
    }
