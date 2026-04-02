from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class PaymentRequest(BaseModel):
    user_id: str
    card_number: str = Field(min_length=13, max_length=19)
    cvv: str = Field(min_length=3, max_length=4)
    expiry_month: int = Field(ge=1, le=12)
    expiry_year: int = Field(ge=2026, le=2100)
    amount: float = Field(gt=0)


class PaymentInitiateResponse(BaseModel):
    transaction_id: str
    status: str
    message: str


class VerifyOtpRequest(BaseModel):
    transaction_id: str
    otp: str = Field(min_length=6, max_length=6)


class TransactionResponse(BaseModel):
    transaction_id: str
    user_id: str
    amount: float
    status: str
    card_masked: str
    timestamp: datetime
