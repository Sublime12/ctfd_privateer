import secrets

from pydantic_settings import BaseSettings


# https://fastapi.tiangolo.com/advanced/settings/#create-the-settings-object
class Settings(BaseSettings):
    app_name: str = "Privateer"
    redis_url: str = "redis://redis:6379/0"
    secret_key: str = secrets.token_urlsafe(32)
    session_cookie_name: str = "sid"
    session_ttl_seconds: int = 60 * 60 * 24 * 7
    secure_cookies: bool = True
    cookie_domain: str | None = None
    cookie_samesite: str = "lax"


settings = Settings()
