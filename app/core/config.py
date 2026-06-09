from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings, loaded from environment / .env file."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # ── Environment ───────────────────────────────────────────────
    ENVIRONMENT: str = "local"
    PROJECT_NAME: str = "CRM API"
    API_V1_PREFIX: str = "/api/v1"

    # ── Database ──────────────────────────────────────────────────
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:54324/crm"

    # ── Redis ─────────────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/0"

    # ── Auth / JWT ────────────────────────────────────────────────
    JWT_SECRET: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 day

    # ── First superadmin (used by scripts/seed.py) ────────────────
    SUPERADMIN_EMAIL: str = "superadmin@crm.local"
    SUPERADMIN_PASSWORD: str = "changeme123"

    # ── CORS ──────────────────────────────────────────────────────
    # Comma-separated string in the env; exposed as a list via `cors_origins`.
    CORS_ORIGINS: str = "http://localhost:3000"

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def is_local(self) -> bool:
        return self.ENVIRONMENT.lower() in {"local", "dev", "development", "test"}


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
