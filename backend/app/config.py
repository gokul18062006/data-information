from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    mongodb_uri: str = Field(alias="MONGODB_URI")
    mongodb_db: str = Field(default="secure_payment_gateway", alias="MONGODB_DB")
    fernet_key: str = Field(alias="FERNET_KEY")
    otp_ttl_seconds: int = Field(default=300, alias="OTP_TTL_SECONDS")
    fraud_limit: float = Field(default=100000, alias="FRAUD_LIMIT")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
