"""
Assessment routes — symptoms, image, vitals, multimodal.
"""
import os
import uuid
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
import aiofiles

from app.database import get_database
from app.schemas import (
    SymptomRequest, SymptomResponse,
    VitalSignsInput, VitalSignsResponse,
    ImageAnalysisResponse, MultimodalRequest, MultimodalResponse,
    UrgencyLevel, ImageType, AssessmentType, DISCLAIMER,
)
from app.utils.auth import get_current_user
from app.utils.helpers import oid, now_utc, serialize_doc
from app.ai.reasoning_engine import run_assessment
from app.config import get_settings
router = APIRouter(prefix="/api/assessment", tags=["Assessment"])
settings = get_settings()

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}


# ─── Symptom Analysis ─────────────────────────────────────────────────────────

@router.post("/symptoms", response_model=SymptomResponse)
async def analyse_symptoms(
    payload: SymptomRequest,
    current_user_id: str = Depends(get_current_user),
):
    result = run_assessment(
        symptoms_text=payload.symptoms,
        severity_input=payload.severity,
    )
    assessment_id = oid()
    db = get_database()
    await db.assessments.insert_one({
        "_id": assessment_id,
        "user_id": current_user_id,
        "assessment_type": AssessmentType.SYMPTOM.value,
        "urgency": result["urgency"],
        "summary": f"Symptoms: {payload.symptoms[:100]}",
        "findings": result["findings"],
        "recommendations": result["recommendations"],
        "precautions": result.get("precautions", []),
        "lifestyle_tips": result.get("lifestyle_tips", []),
        "when_to_seek_care": result["when_to_seek_care"],
        "explanation": result["explanation"],
        "feature_importance": result["feature_importance"],
        "possible_conditions": result["possible_conditions"],
        "created_at": now_utc(),
    })
    return SymptomResponse(
        assessment_id=assessment_id,
        urgency=UrgencyLevel(result["urgency"]),
        possible_conditions=result["possible_conditions"],
        explanation=result["explanation"],
        recommendations=result["recommendations"],
        precautions=result.get("precautions", []),
        lifestyle_tips=result.get("lifestyle_tips", []),
        when_to_seek_care=result["when_to_seek_care"],
        disclaimer=DISCLAIMER,
        feature_importance=result["feature_importance"],
    )


# ─── Image Analysis ───────────────────────────────────────────────────────────

@router.post("/image", response_model=ImageAnalysisResponse)
async def analyse_image(
    image_type: str = Form(...),
    file: UploadFile = File(...),
    current_user_id: str = Depends(get_current_user),
):
    # Validate image type parameter
    try:
        img_type_enum = ImageType(image_type.lower())
    except ValueError:
        raise HTTPException(status_code=400, detail="image_type must be skin, xray, or prescription")

    # Validate file content type
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="Only JPG, PNG, and WebP images are accepted")

    # Validate file size
    image_bytes = await file.read()
    if len(image_bytes) > settings.max_file_bytes:
        raise HTTPException(status_code=413, detail=f"File too large (max {settings.MAX_FILE_SIZE_MB}MB)")

    # Save file
    upload_path = Path(settings.UPLOAD_DIR)
    upload_path.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4()}_{file.filename}"
    file_path = upload_path / filename
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(image_bytes)

    # Run analysis
    result = run_assessment(image_bytes=image_bytes, image_type=img_type_enum.value)
    img_res = result.get("image_result", {})

    assessment_id = oid()
    db = get_database()
    await db.assessments.insert_one({
        "_id": assessment_id,
        "user_id": current_user_id,
        "assessment_type": AssessmentType.IMAGE.value,
        "urgency": result["urgency"],
        "image_type": img_type_enum.value,
        "image_path": str(file_path),
        "summary": f"Image analysis ({img_type_enum.value}): {img_res.get('finding', '')}",
        "findings": result["findings"],
        "recommendations": result["recommendations"],
        "precautions": result.get("precautions", []),
        "lifestyle_tips": result.get("lifestyle_tips", []),
        "demo_mode": img_res.get("demo_mode", True),
        "created_at": now_utc(),
    })

    return ImageAnalysisResponse(
        assessment_id=assessment_id,
        image_type=img_type_enum,
        findings=img_res.get("finding", "Analysis complete"),
        confidence=img_res.get("confidence"),
        urgency=UrgencyLevel(result["urgency"]),
        recommendations=result["recommendations"],
        precautions=result.get("precautions", []),
        lifestyle_tips=result.get("lifestyle_tips", []),
        demo_mode=img_res.get("demo_mode", True),
        disclaimer=DISCLAIMER,
    )


# ─── Multimodal Assessment ────────────────────────────────────────────────────

@router.post("/multimodal", response_model=MultimodalResponse)
async def multimodal_assessment(
    symptoms: Optional[str] = Form(None),
    severity: Optional[int] = Form(None),
    temperature: Optional[float] = Form(None),
    heart_rate: Optional[int] = Form(None),
    systolic_bp: Optional[int] = Form(None),
    diastolic_bp: Optional[int] = Form(None),
    spo2: Optional[float] = Form(None),
    image_type: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    current_user_id: str = Depends(get_current_user),
):
    image_bytes = None
    img_type_str = None

    if file and file.filename:
        if file.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(status_code=400, detail="Unsupported image format")
        image_bytes = await file.read()
        if len(image_bytes) > settings.max_file_bytes:
            raise HTTPException(status_code=413, detail="File too large")
        img_type_str = image_type or "skin"

        # Save file
        upload_path = Path(settings.UPLOAD_DIR)
        upload_path.mkdir(parents=True, exist_ok=True)
        filename = f"{uuid.uuid4()}_{file.filename}"
        async with aiofiles.open(upload_path / filename, "wb") as f:
            await f.write(image_bytes)

    vitals = {
        "temperature": temperature,
        "heart_rate": heart_rate,
        "systolic_bp": systolic_bp,
        "diastolic_bp": diastolic_bp,
        "spo2": spo2,
    }
    has_vitals = any(v is not None for v in vitals.values())

    result = run_assessment(
        symptoms_text=symptoms,
        severity_input=severity,
        vitals=vitals if has_vitals else None,
        image_bytes=image_bytes,
        image_type=img_type_str,
    )

    assessment_id = oid()
    db = get_database()
    await db.assessments.insert_one({
        "_id": assessment_id,
        "user_id": current_user_id,
        "assessment_type": AssessmentType.MULTIMODAL.value,
        "urgency": result["urgency"],
        "summary": (symptoms or "Multimodal assessment")[:100],
        "findings": result["findings"],
        "recommendations": result["recommendations"],
        "precautions": result.get("precautions", []),
        "lifestyle_tips": result.get("lifestyle_tips", []),
        "when_to_seek_care": result["when_to_seek_care"],
        "explanation": result["explanation"],
        "modalities_used": result["modalities_used"],
        "feature_importance": result["feature_importance"],
        "created_at": now_utc(),
    })

    return MultimodalResponse(
        assessment_id=assessment_id,
        urgency=UrgencyLevel(result["urgency"]),
        modalities_used=result["modalities_used"],
        findings=result["findings"],
        explanation=result["explanation"],
        recommendations=result["recommendations"],
        precautions=result.get("precautions", []),
        lifestyle_tips=result.get("lifestyle_tips", []),
        when_to_seek_care=result["when_to_seek_care"],
        feature_contributions=result.get("feature_importance"),
        disclaimer=DISCLAIMER,
    )
