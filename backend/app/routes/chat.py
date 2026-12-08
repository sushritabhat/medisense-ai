"""Chat assistant route."""
import json
from fastapi import APIRouter, Depends, HTTPException
from app.database import get_database
from app.schemas import ChatRequest, ChatResponse
from app.utils.auth import get_current_user
from app.config import get_settings
from app.utils.helpers import now_utc, oid, serialize_doc
router = APIRouter(prefix="/api/chat", tags=["Chat"])
settings = get_settings()

# ─── Multilingual keyword responses ───────────────────────────────────────────
_HEALTH_TIPS = {
    "en": [
        "What are the symptoms of diabetes?",
        "How can I lower my blood pressure naturally?",
        "What should I eat when I have a fever?",
        "How much water should I drink daily?",
        "When should I see a doctor for a headache?",
    ],
    "hi": [
        "मधुमेह के लक्षण क्या हैं?",
        "बुखार में क्या खाना चाहिए?",
        "रक्तचाप कैसे कम करें?",
    ],
    "kn": [
        "ಮಧುಮೇಹದ ಲಕ್ಷಣಗಳೇನು?",
        "ಜ್ವರ ಬಂದಾಗ ಏನು ತಿನ್ನಬೇಕು?",
    ],
}

_RULE_RESPONSES: list[tuple[list[str], str]] = [
    (["emergency", "chest pain", "can't breathe", "unconscious"],
     "⚠️ This sounds like a potential medical emergency. Please call emergency services (112/911/108) immediately or have someone take you to the nearest emergency department. Do not wait."),
    (["diabetes", "sugar", "glucose", "blood sugar"],
     "Diabetes is characterised by elevated blood glucose levels. Common symptoms include increased thirst, frequent urination, unexplained weight loss, fatigue, and blurred vision. Early diagnosis and lifestyle management are key. Please consult your doctor for testing and personalised advice."),
    (["blood pressure", "hypertension", "bp"],
     "High blood pressure (hypertension) often has no symptoms, which is why it is called the 'silent killer.' Lifestyle changes such as reducing salt intake, regular exercise, maintaining a healthy weight, limiting alcohol, and not smoking can help lower BP. Regular monitoring and medical management are important."),
    (["fever", "temperature", "high temperature"],
     "For fever: rest, stay hydrated, and monitor your temperature. Paracetamol (acetaminophen) can help reduce fever — follow dosage instructions. Seek medical attention if fever exceeds 39.5°C (103°F), lasts more than 3 days, or is accompanied by severe headache, rash, or difficulty breathing."),
    (["headache", "head pain"],
     "Most headaches are tension headaches and respond to rest, hydration, and over-the-counter pain relief. Seek immediate care for sudden severe headache ('thunderclap'), headache with fever and stiff neck, headache after head injury, or headache with vision changes or weakness."),
    (["sleep", "insomnia", "can't sleep"],
     "Good sleep hygiene includes: consistent sleep/wake times, cool dark bedroom, avoiding screens before bed, limiting caffeine after 2pm, and regular exercise (not close to bedtime). If insomnia persists for more than a few weeks, consult your doctor."),
    (["diet", "nutrition", "food", "eat"],
     "A balanced diet includes plenty of fruits, vegetables, whole grains, lean proteins, and healthy fats. Limit processed foods, added sugars, and excess salt. Stay hydrated with 6–8 glasses of water daily. Consult a registered dietitian for personalised advice."),
    (["exercise", "workout", "physical activity"],
     "Adults should aim for at least 150 minutes of moderate-intensity aerobic activity per week, plus muscle-strengthening activities twice a week. Even short walks are beneficial. Consult your doctor before starting a new exercise programme if you have existing health conditions."),
    (["stress", "anxiety", "mental health"],
     "Mental health is as important as physical health. Strategies to manage stress include mindfulness meditation, regular physical activity, adequate sleep, connecting with supportive people, and limiting news/social media. If anxiety or low mood significantly affects your life, please speak with a mental health professional."),
    (["covid", "coronavirus"],
     "If you suspect COVID-19, isolate yourself, monitor symptoms, stay hydrated, and rest. Seek medical attention if you develop difficulty breathing, persistent chest pain, confusion, or blue lips. Follow local public health guidelines and get vaccinated if eligible."),
]


def _rule_chat(message: str) -> str | None:
    lower = message.lower()
    for keywords, response in _RULE_RESPONSES:
        if any(kw in lower for kw in keywords):
            return response
    return None


async def _llm_chat(message: str, history: list) -> str | None:
    """Try Groq or OpenAI API if configured."""
    if not (settings.GROQ_API_KEY or settings.OPENAI_API_KEY):
        return None

    system_prompt = (
        "You are MediSense-AI, a helpful healthcare information assistant. "
        "Provide accurate, evidence-based health information. "
        "Always recommend consulting a healthcare professional for personal medical advice. "
        "Never diagnose conditions or prescribe medications. "
        "Keep responses concise and friendly. "
        "If asked about emergencies, always direct to emergency services first."
    )

    try:
        if settings.GROQ_API_KEY:
            import httpx
            msgs = [{"role": "system", "content": system_prompt}]
            for h in (history or [])[-6:]:
                msgs.append({"role": h.role, "content": h.content})
            msgs.append({"role": "user", "content": message})
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {settings.GROQ_API_KEY}"},
                    json={"model": "llama3-8b-8192", "messages": msgs, "max_tokens": 400},
                )
                if resp.status_code == 200:
                    return resp.json()["choices"][0]["message"]["content"]
    except Exception:
        pass
    return None


@router.post("", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    current_user_id: str = Depends(get_current_user),
):
    # Try LLM first, fall back to rules
    reply = await _llm_chat(payload.message, payload.history or [])
    if not reply:
        reply = _rule_chat(payload.message)
    if not reply:
        reply = (
            "I'm here to help with general health information. "
            "Please describe your health question or choose from the suggested topics below. "
            "For medical emergencies, call emergency services immediately."
        )

    # Disclaimer append
    disclaimer_note = " \n\n*This is for informational purposes only and does not replace professional medical advice.*"
    if "emergency services" not in reply.lower():
        reply = reply + disclaimer_note

    suggestions = _HEALTH_TIPS.get(payload.language, _HEALTH_TIPS["en"])

    # Save to chat history (optional)
    db = get_database()
    await db.chat_history.insert_one({
        "user_id": current_user_id,
        "message": payload.message,
        "reply": reply,
        "language": payload.language,
        "created_at": now_utc(),
    })

    return ChatResponse(reply=reply, suggested_questions=suggestions[:4])
