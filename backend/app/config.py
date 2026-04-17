from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    qkonnect_api_key: str = "change-me"
    qkonnect_ctc_url: str = "https://qkonnect.io/api/ctc-makecall-global.php"

    database_url: str = "sqlite:///./qkonnect.db"
    jwt_secret: str = "dev-only-change-me"
    jwt_algorithm: str = "HS256"
    jwt_ttl_minutes: int = 720

    bootstrap_admin_name: str = "Admin"
    bootstrap_admin_pin: str = "1234"

    webhook_shared_token: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
