from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    environment: str = "development"
    database_url: str = "postgresql+psycopg://equicate:equicate@localhost:5433/equicate"
    session_cookie_secure: bool = False
    session_cookie_name: str = "equicate_session"
    csrf_cookie_name: str = "equicate_csrf"
    session_hours: int = 12
    consent_notice_version: str = "parent-notice-v1"
    app_base_url: str = "http://localhost:5173"
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    smtp_from: str = "accounts@equicate.example"

    @model_validator(mode="after")
    def require_secure_session_cookie_in_production(self) -> "Settings":
        if self.environment == "production" and not self.session_cookie_secure:
            raise ValueError("SESSION_COOKIE_SECURE must be true in production.")
        return self


settings = Settings()
