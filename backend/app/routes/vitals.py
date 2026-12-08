"""Vital signs routes."""
from fastapi import APIRouter, Depends, HTTPException
from app.database import get_database
from app.schemas import VitalSignsInput, VitalSignsResponse, UrgencyLevel, DISCLAIMER
from app.utils.auth import get_current_user
from app.utils.helpers import oid, now_utc, serialize_doc
from app.ai.vital_processor import process_vitals
from app.ai.urgency_classifier import classify_urgency
from app.ai.recommendation_engine import generate_recommendations
from datetime import datetime, timezone

router = APIRouter(prefix="/api/vitals", tags=["Vital Signs"])


@router.post("", response_model=VitalSignsResponse)
async def record_vitals(
    payload: VitalSignsInput,
    current_user_id: str = Depends(get_current_user),
):
    vitals_dict = {
        "temperature": payload.temperature,
        "heart_rate": payload.heart_rate,
        "systolic_bp": payload.systolic_bp,
        "diastolic_bp": payload.diastolic_bp,
        "spo2": payload.spo2,
    }
    if not any(v is not None for v in vitals_dict.values()):
        raise HTTPException(status_code=400, detail="At least one vital sign must be provided")

    result = process_vitals(**vitals_dict)
    urgency = classify_urgency(vitals=vitals_dict, fused_features=result["features"])
    recs = generate_recommendations(urgency.value)

    recorded_at = payload.recorded_at or now_utc()
    vital_id = oid()
    db = get_database()
    await db.vitals.insert_one({
        "_id": vital_id,
        "user_id": current_user_id,
        "temperature": payload.temperature,
        "heart_rate": payload.heart_rate,
        "systolic_bp": payload.systolic_bp,
        "diastolic_bp": payload.diastolic_bp,
        "spo2": payload.spo2,
        "urgency": urgency.value,
        "abnormal_flags": result["abnormal_flags"],
        "interpretation": result["interpretation"],
        "notes": payload.notes,
        "recorded_at": recorded_at,
        "created_at": now_utc(),
    })

    return VitalSignsResponse(
        vital_id=vital_id,
        interpretation=result["interpretation"],
        urgency=UrgencyLevel(urgency.value),
        abnormal_flags=result["abnormal_flags"],
        recommendations=recs["recommendations"],
        recorded_at=recorded_at,
    )


@router.get("/history")
async def get_vital_history(
    limit: int = 20,
    current_user_id: str = Depends(get_current_user),
):
    db = get_database()
    cursor = db.vitals.find(
        {"user_id": current_user_id},
        sort=[("recorded_at", -1)],
    ).limit(limit)
    records = []
    async for doc in cursor:
        records.append(serialize_doc(doc))
    return {"vitals": records}
