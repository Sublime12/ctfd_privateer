import secrets

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


# https://fastapi.tiangolo.com/advanced/settings/#create-the-settings-object
class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_ignore_empty=True,
        case_sensitive=False,
    )
    app_name: str = "Privateer"
    redis_url: str = "redis://redis:6379/0"
    postgres_url: str = ""
    secret_key: str = Field(default_factory=lambda: secrets.token_urlsafe(32))
    session_cookie_name: str = "sid"
    session_ttl_seconds: int = 60 * 60 * 24 * 7
    secure_cookies: bool = True
    cookie_domain: str | None = None
    cookie_samesite: str = "lax"


settings = Settings()
