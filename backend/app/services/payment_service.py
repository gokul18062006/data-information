from datetime import datetime, timedelta, timezone
import random
from typing import Dict
from uuid import uuid4
from app.config import get_settings
from app.database import Collections
from app.models import PaymentRequest
from app.security import encrypt_data, generate_otp, generate_token, mask_card_number, secure_compare


settings = get_settings()

# In-memory OTP store for simulation: production should use Redis or a secure queue.
otp_store: Dict[str, Dict[str, str | datetime]] = {}


def log_event(action: str, status: str, details: dict) -> None:
    Collections.logs.insert_one(
        {
            "action": action,
            "status": status,
            "details": details,
            "time": datetime.now(timezone.utc),
        }
    )


def mock_bank_approval(amount: float) -> bool:
    if amount > settings.fraud_limit:
        return False
    return random.random() > 0.1


def initiate_payment(payload: PaymentRequest) -> dict:
    transaction_id = str(uuid4())
    masked_card = mask_card_number(payload.card_number)
    encrypted_card = encrypt_data(payload.card_number)
    token = generate_token(payload.card_number)

    Collections.tokens.insert_one(
        {
            "token": token,
            "user_id": payload.user_id,
            "card_last4": masked_card[-4:],
            "encrypted_card": encrypted_card,
            "created_at": datetime.now(timezone.utc),
        }
    )

    Collections.transactions.insert_one(
        {
            "transaction_id": transaction_id,
            "user_id": payload.user_id,
            "amount": payload.amount,
            "status": "pending_otp",
            "card_masked": masked_card,
            "timestamp": datetime.now(timezone.utc),
        }
    )

    otp = generate_otp()
    otp_store[transaction_id] = {
        "otp": otp,
        "expires_at": datetime.now(timezone.utc) + timedelta(seconds=settings.otp_ttl_seconds),
    }

    log_event(
        action="payment_initiated",
        status="pending_otp",
        details={"transaction_id": transaction_id, "user_id": payload.user_id, "amount": payload.amount},
    )

    # For this academic simulation we return OTP in API response.
    return {"transaction_id": transaction_id, "masked_card": masked_card, "otp": otp}


def verify_otp_and_process(transaction_id: str, otp: str) -> dict:
    otp_data = otp_store.get(transaction_id)
    if not otp_data:
        raise ValueError("OTP session not found")

    now = datetime.now(timezone.utc)
    if now > otp_data["expires_at"]:
        del otp_store[transaction_id]
        raise ValueError("OTP expired")

    if not secure_compare(otp, str(otp_data["otp"])):
        raise ValueError("Invalid OTP")

    tx = Collections.transactions.find_one({"transaction_id": transaction_id})
    if not tx:
        raise ValueError("Transaction not found")

    approved = mock_bank_approval(float(tx["amount"]))
    final_status = "success" if approved else "failed"

    Collections.transactions.update_one(
        {"transaction_id": transaction_id},
        {"$set": {"status": final_status, "processed_at": now}},
    )

    log_event(
        action="payment_processed",
        status=final_status,
        details={"transaction_id": transaction_id, "amount": tx["amount"]},
    )

    del otp_store[transaction_id]
    return {"transaction_id": transaction_id, "status": final_status}
