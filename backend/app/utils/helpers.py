"""
Shared helper utilities — no bson/pymongo dependency.
"""
import uuid
from datetime import datetime, timezone
from typing import Any


def oid() -> str:
    """Generate a unique ID string (replaces MongoDB ObjectId)."""
    return uuid.uuid4().hex  # 32-char hex, unique


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def serialize_doc(doc: dict) -> dict:
    """Normalise a stored document for JSON API responses."""
    if doc is None:
        return {}
    out = {}
    for k, v in doc.items():
        if k == "_id":
            out["id"] = str(v)
        elif isinstance(v, datetime):
            out[k] = v.isoformat()
        elif isinstance(v, dict):
            out[k] = serialize_doc(v)
        elif isinstance(v, list):
            out[k] = [serialize_doc(i) if isinstance(i, dict) else i for i in v]
        else:
            out[k] = v
    return out
