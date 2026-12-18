from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "IntoCareer"
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = "intocareer-dev-secret-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    DATABASE_URL: str = "sqlite:///./intocareer.db"
    REDIS_URL: str = "redis://localhost:6379/0"
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    FRONTEND_URL: str = "http://localhost:3000"
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SENTRY_DSN: str = ""

    model_config = ConfigDict(env_file=".env", extra="ignore")

    def validate_production_secrets(self) -> None:
        if self.ENVIRONMENT.lower() == "production" and (
            self.SECRET_KEY == "intocareer-dev-secret-change-in-production"
            or len(self.SECRET_KEY) < 32
        ):
            raise RuntimeError(
                "SECRET_KEY must be set to a strong (>=32 char) secret in production"
            )


settings = Settings()
