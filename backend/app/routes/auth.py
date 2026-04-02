from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, HTTPException
from app.database import Collections
from app.models import LoginRequest, RegisterRequest
from app.security import hash_password, verify_password


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register")
def register_user(payload: RegisterRequest):
    existing = Collections.users.find_one({"email": payload.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user_id = str(uuid4())
    Collections.users.insert_one(
        {
            "user_id": user_id,
            "name": payload.name,
            "email": payload.email,
            "password": hash_password(payload.password),
            "created_at": datetime.now(timezone.utc),
        }
    )

    return {"user_id": user_id, "message": "User registered"}


@router.post("/login")
def login(payload: LoginRequest):
    user = Collections.users.find_one({"email": payload.email})
    if not user or not verify_password(payload.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return {"user_id": user["user_id"], "message": "Login successful"}
