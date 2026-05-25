from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    APP_NAME: str = "Panza API"
    ENVIRONMENT: str = "local"
    DEBUG: bool = True
    API_V1_STR: str = "/api/v1"

    DATABASE_URL: str = "mysql+aiomysql://root:password@localhost:3306/panza"
    SQL_ECHO: bool = False
    CREATE_TABLES_ON_STARTUP: bool = False
    SEED_ON_STARTUP: bool = True

    BACKEND_CORS_ORIGINS: str = ""

    JWT_SECRET_KEY: str = "change-me-access-secret"
    JWT_REFRESH_SECRET_KEY: str = "change-me-refresh-secret"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    GROQ_API_KEY: str | None = None
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"
    GROQ_VISION_MODEL: str = "meta-llama/llama-4-scout-17b-16e-instruct"
    GROQ_TEXT_MODEL: str = "llama-3.3-70b-versatile"
    GROQ_TIMEOUT_SECONDS: int = 45

    CLOUDINARY_CLOUD_NAME: str | None = None
    CLOUDINARY_API_KEY: str | None = None
    CLOUDINARY_API_SECRET: str | None = None
    CLOUDINARY_FOLDER: str = "panza"
    MAX_IMAGE_SIZE_MB: int = 5

    NUTRITION_EXTERNAL_LOOKUP_ENABLED: bool = True
    NUTRITION_PROVIDER_TIMEOUT_SECONDS: int = 12
    USDA_FDC_ENABLED: bool = True
    USDA_FDC_API_KEY: str = "DEMO_KEY"
    USDA_FDC_BASE_URL: str = "https://api.nal.usda.gov/fdc/v1"
    OPEN_FOOD_FACTS_ENABLED: bool = True
    OPEN_FOOD_FACTS_BASE_URL: str = "https://world.openfoodfacts.org"
    OPEN_FOOD_FACTS_USER_AGENT: str = "Panza/0.1 (contact: admin@panza.app)"
    EDAMAM_ENABLED: bool = False
    EDAMAM_DAILY_LIMIT: int = 0
    EDAMAM_APP_ID: str | None = None
    EDAMAM_APP_KEY: str | None = None
    EDAMAM_BASE_URL: str = "https://api.edamam.com"

    ADMIN_SEED_EMAIL: str | None = None
    ADMIN_SEED_PASSWORD: str | None = None

    @property
    def cors_origins(self) -> list[str]:
        if not self.BACKEND_CORS_ORIGINS:
            return []
        return [
            origin.strip()
            for origin in self.BACKEND_CORS_ORIGINS.split(",")
            if origin.strip()
        ]

    @property
    def max_image_bytes(self) -> int:
        return self.MAX_IMAGE_SIZE_MB * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
