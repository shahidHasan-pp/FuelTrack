from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = Field(default="postgresql+asyncpg://fueltrack:password@localhost/fueltrack", alias="DATABASE_URL")
    google_maps_api_key: str = Field(default="", alias="GOOGLE_MAPS_API_KEY")
    jwt_secret: str = Field(default="change_me", alias="JWT_SECRET")
    jwt_expire_minutes: int = Field(default=60, alias="JWT_EXPIRE_MINUTES")
    refresh_token_expire_days: int = Field(default=30, alias="REFRESH_TOKEN_EXPIRE_DAYS")
    upload_dir: str = Field(default="/app/uploads", alias="UPLOAD_DIR")
    max_photo_size_mb: int = Field(default=10, alias="MAX_PHOTO_SIZE_MB")
    hmac_secret: str = Field(default="change_me_hmac", alias="HMAC_SECRET")
    twilio_account_sid: str | None = Field(default=None, alias="TWILIO_ACCOUNT_SID")
    twilio_auth_token: str | None = Field(default=None, alias="TWILIO_AUTH_TOKEN")
    twilio_from_number: str | None = Field(default=None, alias="TWILIO_FROM_NUMBER")
    environment: str = Field(default="development", alias="ENVIRONMENT")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
