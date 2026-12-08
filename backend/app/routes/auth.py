"""Auth routes — register, login, /me, update profile."""
from fastapi import APIRouter, HTTPException, status, Depends
from app.database import get_database
from app.schemas import UserRegister, UserLogin, TokenResponse, UserUpdate, DISCLAIMER
from app.utils.auth import hash_password, verify_password, create_access_token, get_current_user
from app.utils.helpers import serialize_doc, now_utc, oid
router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(payload: UserRegister):
    db = get_database()
    if await db.users.find_one({"email": payload.email}):
        raise HTTPException(status_code=409, detail="Email already registered")

    user_id = oid()
    user_doc = {
        "_id": user_id,
        "name": payload.name,
        "email": payload.email,
        "password_hash": hash_password(payload.password),
        "age": payload.age,
        "gender": None,
        "language": "en",
        "medical_conditions": [],
        "allergies": [],
        "created_at": now_utc(),
        "updated_at": now_utc(),
    }
    await db.users.insert_one(user_doc)
    token = create_access_token({"sub": user_id})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "name": payload.name,
            "email": payload.email,
            "language": "en",
        },
    }


@router.post("/login")
async def login(payload: UserLogin):
    db = get_database()
    user = await db.users.find_one({"email": payload.email})
    if not user or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    user_id = str(user["_id"])
    token = create_access_token({"sub": user_id})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "name": user["name"],
            "email": user["email"],
            "language": user.get("language", "en"),
            "age": user.get("age"),
        },
    }


@router.get("/me")
async def get_me(current_user_id: str = Depends(get_current_user)):
    db = get_database()
    user = await db.users.find_one({"_id": current_user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    doc = serialize_doc(user)
    doc.pop("password_hash", None)
    return doc


@router.put("/profile")
async def update_profile(
    payload: UserUpdate,
    current_user_id: str = Depends(get_current_user),
):
    db = get_database()
    update_data = {k: v for k, v in payload.model_dump().items() if v is not None}
    update_data["updated_at"] = now_utc()
    await db.users.update_one(
        {"_id": current_user_id},
        {"$set": update_data},
    )
    return {"message": "Profile updated"}


@router.delete("/account")
async def delete_account(current_user_id: str = Depends(get_current_user)):
    db = get_database()
    await db.users.delete_one({"_id": current_user_id})
    await db.assessments.delete_many({"user_id": current_user_id})
    await db.vitals.delete_many({"user_id": current_user_id})
    return {"message": "Account and all data deleted"}
