from fastapi import APIRouter, HTTPException
from app.database import Collections
from app.models import PaymentInitiateResponse, PaymentRequest, VerifyOtpRequest
from app.services.payment_service import initiate_payment, verify_otp_and_process


router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/initiate", response_model=PaymentInitiateResponse)
def initiate(payload: PaymentRequest):
    user = Collections.users.find_one({"user_id": payload.user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    try:
        data = initiate_payment(payload)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return {
        "transaction_id": data["transaction_id"],
        "status": "pending_otp",
        "message": f"OTP generated for simulation: {data['otp']}",
    }


@router.post("/verify-otp")
def verify_otp(payload: VerifyOtpRequest):
    try:
        result = verify_otp_and_process(payload.transaction_id, payload.otp)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return result
