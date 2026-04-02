import base64
import hashlib
import hmac
import secrets
from app.config import get_settings
from cryptography.fernet import Fernet
from passlib.context import CryptContext


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
settings = get_settings()
fernet = Fernet(settings.fernet_key.encode("utf-8"))


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def encrypt_data(value: str) -> str:
    return fernet.encrypt(value.encode("utf-8")).decode("utf-8")


def decrypt_data(value: str) -> str:
    return fernet.decrypt(value.encode("utf-8")).decode("utf-8")


def mask_card_number(card_number: str) -> str:
    cleaned = "".join(ch for ch in card_number if ch.isdigit())
    if len(cleaned) < 4:
        return "XXXX"
    return f"XXXX XXXX XXXX {cleaned[-4:]}"


def generate_token(card_number: str) -> str:
    digest = hashlib.sha256(f"{card_number}:{secrets.token_hex(8)}".encode("utf-8")).digest()
    return base64.urlsafe_b64encode(digest).decode("utf-8").rstrip("=")


def generate_otp() -> str:
    return f"{secrets.randbelow(900000) + 100000}"


def secure_compare(value1: str, value2: str) -> bool:
    return hmac.compare_digest(value1, value2)
