"""History and dashboard routes."""
from fastapi import APIRouter, Depends, HTTPException, Query
from app.database import get_database
from app.utils.auth import get_current_user
from app.utils.helpers import serialize_doc, now_utc
from app.schemas import DashboardResponse, AssessmentSummary, UrgencyLevel, AssessmentType
from typing import List

router = APIRouter(tags=["History & Dashboard"])


@router.get("/api/history")
async def get_history(
    limit: int = Query(20, le=100),
    skip: int = 0,
    current_user_id: str = Depends(get_current_user),
):
    db = get_database()
    cursor = db.assessments.find(
        {"user_id": current_user_id},
        sort=[("created_at", -1)],
    ).skip(skip).limit(limit)
    records = []
    async for doc in cursor:
        records.append(serialize_doc(doc))
    total = await db.assessments.count_documents({"user_id": current_user_id})
    return {"assessments": records, "total": total}


@router.get("/api/history/{assessment_id}")
async def get_assessment(
    assessment_id: str,
    current_user_id: str = Depends(get_current_user),
):
    db = get_database()
    doc = await db.assessments.find_one({"_id": assessment_id, "user_id": current_user_id})
    if not doc:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return serialize_doc(doc)


@router.delete("/api/history/{assessment_id}")
async def delete_assessment(
    assessment_id: str,
    current_user_id: str = Depends(get_current_user),
):
    db = get_database()
    result = await db.assessments.delete_one({"_id": assessment_id, "user_id": current_user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return {"message": "Assessment deleted"}


@router.get("/api/dashboard")
async def get_dashboard(current_user_id: str = Depends(get_current_user)):
    db = get_database()

    total = await db.assessments.count_documents({"user_id": current_user_id})

    # Recent assessments
    recent_docs = []
    async for doc in db.assessments.find(
        {"user_id": current_user_id},
        sort=[("created_at", -1)],
    ).limit(5):
        recent_docs.append(serialize_doc(doc))

    latest_urgency = recent_docs[0].get("urgency") if recent_docs else None

    # Vital trends (last 10 readings)
    vital_trends = []
    async for doc in db.vitals.find(
        {"user_id": current_user_id},
        sort=[("recorded_at", -1)],
    ).limit(10):
        vital_trends.append(serialize_doc(doc))

    vital_trends.reverse()  # chronological order for chart

    tips = [
        "Stay hydrated — drink at least 8 glasses of water daily.",
        "Aim for 7–9 hours of quality sleep each night.",
        "Walk at least 30 minutes daily to support cardiovascular health.",
        "Eat a balanced diet rich in fruits, vegetables, and whole grains.",
        "Schedule regular health check-ups with your doctor.",
        "Manage stress through mindfulness, yoga, or breathing exercises.",
        "Avoid smoking and limit alcohol consumption.",
    ]

    return {
        "total_assessments": total,
        "recent_assessments": recent_docs,
        "latest_urgency": latest_urgency,
        "vital_trends": vital_trends,
        "tips": tips[:4],
    }
