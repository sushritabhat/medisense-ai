"""
Pydantic schemas for request/response validation.
"""
from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


# ─── Enums ────────────────────────────────────────────────────────────────────

class UrgencyLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class AssessmentType(str, Enum):
    SYMPTOM = "symptom"
    IMAGE = "image"
    VITAL = "vital"
    MULTIMODAL = "multimodal"


class ImageType(str, Enum):
    SKIN = "skin"
    XRAY = "xray"
    PRESCRIPTION = "prescription"


# ─── Auth Schemas ──────────────────────────────────────────────────────────────

class UserRegister(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8)
    age: Optional[int] = Field(None, ge=1, le=120)

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]


class UserProfile(BaseModel):
    id: str
    name: str
    email: str
    age: Optional[int] = None
    gender: Optional[str] = None
    language: str = "en"
    created_at: datetime


class UserUpdate(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = Field(None, ge=1, le=120)
    gender: Optional[str] = None
    language: Optional[str] = None
    medical_conditions: Optional[List[str]] = None
    allergies: Optional[List[str]] = None


# ─── Symptom Schemas ───────────────────────────────────────────────────────────

class SymptomRequest(BaseModel):
    symptoms: str = Field(..., min_length=5, max_length=2000,
                          description="Free-text symptom description")
    duration: Optional[str] = None          # e.g. "3 days"
    severity: Optional[int] = Field(None, ge=1, le=10)
    age: Optional[int] = Field(None, ge=1, le=120)
    additional_context: Optional[str] = None


class SymptomResponse(BaseModel):
    assessment_id: str
    urgency: UrgencyLevel
    possible_conditions: List[str]
    explanation: str
    recommendations: List[str]
    precautions: List[str] = []
    lifestyle_tips: List[str] = []
    when_to_seek_care: str
    disclaimer: str
    feature_importance: Optional[Dict[str, float]] = None


# ─── Vital Signs Schemas ───────────────────────────────────────────────────────

class VitalSignsInput(BaseModel):
    temperature: Optional[float] = Field(None, ge=30.0, le=45.0,
                                         description="Body temperature in °C")
    heart_rate: Optional[int] = Field(None, ge=20, le=300,
                                      description="Heart rate in bpm")
    systolic_bp: Optional[int] = Field(None, ge=50, le=300,
                                       description="Systolic blood pressure mmHg")
    diastolic_bp: Optional[int] = Field(None, ge=20, le=200,
                                        description="Diastolic blood pressure mmHg")
    spo2: Optional[float] = Field(None, ge=50.0, le=100.0,
                                  description="Oxygen saturation %")
    recorded_at: Optional[datetime] = None
    notes: Optional[str] = None

    @field_validator("temperature")
    @classmethod
    def temp_in_valid_human_range(cls, v):
        if v is not None and (v < 34.0 or v > 42.0):
            raise ValueError("Temperature seems outside plausible human range (34–42 °C)")
        return v


class VitalSignsResponse(BaseModel):
    vital_id: str
    interpretation: Dict[str, Any]
    urgency: UrgencyLevel
    abnormal_flags: List[str]
    recommendations: List[str]
    recorded_at: datetime


# ─── Image Analysis Schemas ────────────────────────────────────────────────────

class ImageAnalysisResponse(BaseModel):
    assessment_id: str
    image_type: ImageType
    findings: str
    confidence: Optional[float] = None
    urgency: UrgencyLevel
    recommendations: List[str]
    precautions: List[str] = []
    lifestyle_tips: List[str] = []
    demo_mode: bool
    disclaimer: str


# ─── Multimodal Assessment Schemas ────────────────────────────────────────────

class MultimodalRequest(BaseModel):
    symptoms: Optional[str] = None
    vital_id: Optional[str] = None           # reference to saved vitals
    image_id: Optional[str] = None           # reference to uploaded image
    image_type: Optional[ImageType] = None


class MultimodalResponse(BaseModel):
    assessment_id: str
    urgency: UrgencyLevel
    modalities_used: List[str]
    findings: str
    explanation: str
    recommendations: List[str]
    precautions: List[str] = []
    lifestyle_tips: List[str] = []
    when_to_seek_care: str
    feature_contributions: Optional[Dict[str, float]] = None
    disclaimer: str


# ─── Chat Schemas ──────────────────────────────────────────────────────────────

class ChatMessage(BaseModel):
    role: str                                # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    language: str = "en"
    history: Optional[List[ChatMessage]] = None


class ChatResponse(BaseModel):
    reply: str
    suggested_questions: Optional[List[str]] = None


# ─── History Schemas ───────────────────────────────────────────────────────────

class AssessmentSummary(BaseModel):
    id: str
    assessment_type: AssessmentType
    urgency: UrgencyLevel
    summary: str
    created_at: datetime


class DashboardResponse(BaseModel):
    total_assessments: int
    recent_assessments: List[AssessmentSummary]
    latest_urgency: Optional[UrgencyLevel]
    vital_trends: Optional[List[Dict[str, Any]]]
    tips: List[str]


DISCLAIMER = (
    "MediSense-AI provides preliminary AI-assisted health information for educational "
    "and informational purposes only. It is not a medical diagnosis and does not replace "
    "a qualified healthcare professional. Seek professional medical advice for health "
    "concerns. For emergencies, contact local emergency services immediately."
)
